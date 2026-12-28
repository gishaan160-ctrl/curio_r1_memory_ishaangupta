"""Track 1. Separate prior retrieval from chronological local evidence.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class Belief:
    """One remembered fact, with where it came from (provenance)."""
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)


import re
from collections import defaultdict
from copy import deepcopy

MOVE = "MOVE_TO_ADJACENT_LOCATION"


ALIASES = {"hoover": "vacuum", "refrigerator": "fridge", "mug": "cup"}


def cues(s):
    labels = set(s.get("visible", []))
    labels.update(d["label"] for d in s.get("detections", []))
    glimpses = s.get("glimpses") or (s.get("last_outcome") or {}).get("glimpses", {})
    for items in glimpses.values():
        labels.update(items)
    return {ALIASES.get(x.lower(), x.lower()) for x in labels}


def words(s):
    return set(re.findall(r"\w+", s.get("mission", "").lower()))


def overlap(a, b):
    return len(a & b) / max(1, len(a | b))


class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []
        self.beliefs = []
        self.doors = defaultdict(list)
        self.threshold = 0.35
        self.weights = (0.35, 0.45, 0.20)

    def retrieve(self, situation, k=3):
        ranked = []
        wr, wo, wm = self.weights
        for exp in self.prior:
            old = exp["situation"]
            room = old.get("location_type")
            same = bool(room and room == situation.get("location_type"))
            objects = overlap(cues(situation), cues(old))
            mission = overlap(words(situation), words(old))
            score = round(wr * same + wo * objects + wm * mission, 12)
            # Generic lessons may apply anywhere if their mission matches exactly.
            if room == "any" and words(old) and words(old) == words(situation):
                score = max(score, 0.6)
            # Room alone is weak when both the mission and visible cues disagree.
            if same and cues(situation) and words(situation) and objects == 0 and mission == 0:
                score = 0.15
            if score >= self.threshold:
                ranked.append((exp, round(score, 4)))
        ranked.sort(key=lambda pair: (-pair[1], pair[0]["id"]))
        return ranked[:max(0, k)]

    def add_event(self, event):
        event = deepcopy(event)
        self.events.append(event)
        self._update_beliefs(event)

    def _update_beliefs(self, event):
        room, step = event["location_id"], event["step"]
        source = f"step:{step}"
        for obj in event.get("observed", []):
            self.beliefs.append(Belief(f"Saw {obj['label']} in {room}", room,
                                       source, step, obj.get("confidence", 1.0)))
        action, outcome = event["action"], event["outcome"]
        if action["action"] != MOVE:
            return
        if outcome["status"] == "success" and event.get("arrived_at") not in (room, None):
            state = "open"
        elif outcome["status"] == "failed" and outcome.get("reason") in ("door_locked", "no_doorway"):
            state = outcome["reason"]
        else:
            return
        direction = action["direction"]
        history = self.doors[room, direction]
        if history and history[-1]["state"] != state:
            for record in reversed(history):
                if record["state"] != history[-1]["state"]:
                    break
                record["belief"].status = "contradicted"
        belief = Belief(f"{room} {direction}: {state}", room, source, step, 1.0)
        self.beliefs.append(belief)
        history.append(dict(state=state, belief=belief, event=event))

    def get_start_information(self):
        if not self.events:
            return {"start": None, "route": []}
        start = self.events[0]["location_id"]
        route = [start]
        for e in self.events:
            dest = e.get("arrived_at")
            if (e["action"]["action"] == MOVE and e["outcome"]["status"] == "success"
                    and dest and dest != e["location_id"]):
                route.append(dest)
        return {"start": start, "route": route}

    def visited(self):
        return list(dict.fromkeys(self.get_start_information()["route"]))

    def last_seen_at(self, location_id):
        return next((deepcopy(e) for e in reversed(self.events)
                     if e["location_id"] == location_id), None)

    def failed_actions(self):
        return deepcopy([e for e in self.events if e["outcome"]["status"] == "failed"])

    def get_context(self, current_observation):
        room = current_observation.get("location_id")
        prior = self.retrieve(current_observation)
        current, conflicts = [], []
        latest = self.last_seen_at(room)
        if latest:
            current.append({"last_observation": latest})
        for (location, direction), history in self.doors.items():
            if room != location:
                continue
            last = history[-1]
            current.append({"location": room, "direction": direction,
                            "current": last["state"], "source": last["belief"].source,
                            "history": [asdict(h["belief"]) for h in history]})
            for exp, score in prior:
                act = exp["action"]
                if (act["action"] == MOVE and act.get("direction") == direction
                        and exp["outcome"] == "success" and last["state"] != "open"):
                    conflicts.append({"prior_id": exp["id"], "suggestion": act,
                                      "failure": deepcopy(last["event"])})
        exits = {x if isinstance(x, str) else x["direction"]
                 for x in current_observation.get("exits", [])}
        for event in self.events:
            if event["location_id"] == room:
                exits.update(event["outcome"].get("glimpses", {}))
        unknowns = [{"location": room, "direction": d, "status": "unknown"}
                    for d in sorted(exits) if (room, d) not in self.doors]
        return {"prior": prior, "current_run": current,
                "conflicts": conflicts, "unknowns": unknowns}

    def consolidate(self, min_support=3):
        # Group failures by action and the requested object relationship.
        groups = defaultdict(list)
        for exp in self.prior:
            key = " ".join(exp["situation"]["mission"].lower().split(",")[0].split())
            groups[key, exp["action"]["action"]].append(exp)
        lessons = []
        for (goal, action), examples in groups.items():
            support = [e["id"] for e in examples if e["outcome"] == "failure"]
            counter = [e["id"] for e in examples if e["outcome"] == "success"]
                        if len(support) < min_support or len(support) <= len(counter):
                continue
            lessons.append(Belief(
                f"For '{goal}', {action} has failed repeatedly. Check the target and restrictions first.",
                None, "prior:" + ",".join(support), max(e["last_seen"] for e in examples),
                len(support) / len(examples), status="inferred", kind="inferred",
                persistence="persistent", supporting=support, counterexamples=counter))
        self.beliefs = [b for b in self.beliefs if b.persistence != "persistent"] + lessons
        return lessons

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]

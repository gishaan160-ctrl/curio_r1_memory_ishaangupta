"""Run from any directory. Each check names the expected behaviour."""
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "starter"))
from memory import Memory, load_events, MOVE


def new(threshold):
    m = Memory(ROOT / "prior_experiences.json")
    m.threshold = threshold
    return m


def north(m):
    rows = m.get_context({"location_id": "L1"})["current_run"]
    return next(row for row in rows if row.get("direction") == "N")


def evaluate(threshold):
    m = new(threshold)
    supplied, custom = {}, {}
    queries = json.loads((ROOT / "test_situations.json").read_text())
    # Expected top matches are manual relevance judgements.
    for query, expected in zip(queries, ["exp_003","exp_022","exp_001","exp_008",None,"exp_001"]):
        hits = m.retrieve(query["situation"])
        supplied[query["id"]] = (hits[0][0]["id"] if hits else None) == expected
    for e in load_events(ROOT / "current_run_example.jsonl"):
        m.add_event(e)
    supplied["route"] = m.get_start_information()["route"] == "L0 L1 L3 L5 L4 L7 L4".split()
    supplied["failure step"] = [e["step"] for e in m.failed_actions()] == [4]
    ctx = m.get_context(dict(queries[2]["situation"], location_id="L1"))
    supplied["conflict"] = any(c["prior_id"] == "exp_001" and c["failure"]["step"] == 4 for c in ctx["conflicts"])
    supplied["last sighting"] = m.last_seen_at("L5")["step"] == 9
    lesson = m.consolidate()[0]
    supplied["counterexample"] = lesson.counterexamples == ["exp_003"] and lesson.confidence == .75
    d = new(threshold)
    for e in load_events(ROOT / "current_run_door_changes.jsonl"):
        d.add_event(e)
    n = north(d)
    supplied["door history"] = n["current"] == "door_locked" and [b["observed_at"] for b in n["history"]] == [2,6,9]
    x = new(threshold)
    custom["empty route"] = x.get_start_information() == {"start":None,"route":[]}
    custom["unseen room"] = x.last_seen_at("L8") is None
    custom["empty query"] = not x.retrieve({})
    custom["mission alone cannot identify garden"] = not x.retrieve(dict(location_type="garden",visible=["tree"],mission="find cup"))
    custom["return without room"] = [e["id"] for e, _ in x.retrieve(dict(mission="return to start"), 1)] == ["exp_016"]
    custom["synonym for vacuum"] = [e["id"] for e, _ in x.retrieve(dict(visible=["hoover"]), 1)] == ["exp_018"]
    custom["zero limit"] = not x.retrieve(queries[0]["situation"],0)
    custom["irrelevant hallway"] = not x.retrieve(dict(location_type="hallway",visible=["violin"],mission="tune violin"))
    custom["untried exit"] = len(x.get_context(dict(location_id="L1",exits=["E",{"direction":"N"}]))["unknowns"]) == 2
    for step in range(1,5):
        ok = step % 2 == 0
        event = dict(step=step, location_id="L1", action=dict(action=MOVE,direction="N"),
                     outcome={"status":"success"} if ok else {"status":"failed","reason":"door_locked"},
                     arrived_at="L2" if ok else "L1")
        x.add_event(event)
        if step == 2:
            x.add_event(dict(event, step=2.5,location_id="L2", action=dict(action=MOVE,direction="S"),arrived_at="L1"))
    event["action"]["direction"]="W"
    custom["caller mutation"] = x.events[-1]["action"]["direction"]=="N"
    custom["three changes"] = north(x)["current"]=="open" and len(north(x)["history"])==4
    custom["resolved conflict"] = not x.get_context(dict(queries[2]["situation"],location_id="L1"))["conflicts"]
    custom["two failed moves"] = len(x.failed_actions())==2
    custom["no duplicate lesson"] = m.consolidate()==[b for b in m.beliefs if b.persistence=="persistent"]
    return supplied, custom


if __name__ == "__main__":
    for threshold in [.35,0]:
        for name, checks in zip(["supplied","custom"],evaluate(threshold)):
            print(threshold, name, sum(checks.values()), "/",len(checks), "failed:",[k for k,v in checks.items() if not v])

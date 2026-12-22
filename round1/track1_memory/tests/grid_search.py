"""Run python3 tests/grid_search.py from the Memory folder."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "starter"))
from memory import Memory

# Author-labelled examples. Each row gives room, labels, goal and acceptable
# top IDs. An empty tuple means retrieval should abstain.
DEV = [
    ("dining_room","cup dining_table plate","find cup next to saucer",(3,)),
    ("hallway","fridge counter","avoid kitchen",(22,2)),
    ("study","desk","find hidden cup",(8,)),
    ("living_room","sofa remote","find cup",(20,21)),
    ("hallway","doorway plant sign","find cup",(1,)),
    ("dining_room","shelf cup","find cup next to saucer",(13,)),
    ("","shoe_rack","explore entrance",(15,)),
    ("","desk lamp","find cup",(8,)),
    ("kitchen","counter cup","find cup",(4,)),
    ("","counter fridge stove","avoid kitchen",(22,)),
    ("storage","box suitcase","find cup",(5,)),
    ("garden","hose","find cup",()),
    ("balcony","chair","find cup next to saucer",()),
    ("corridor","sign","find printer",(11,)),
    ("garage","bicycle","return to start",(16,)),
    ("","coffee_table","find cup",()),
]
HOLDOUT = [
    ("","saucer mug","inspect the mug",(19,)),
    ("hallway","sign arrow","do not enter kitchen",(12,)),
    ("","vacuum broom","find cup",(18,)),
    ("kitchen","saucer cup","find cup next to saucer, avoid kitchen",(14,)),
    ("living_room","cup sofa","find cup next to saucer",(6,)),
    ("entrance","shoe_rack mat","look around",(15,)),
    ("hallway","stove refrigerator","avoid kitchen",(22,2)),
    ("workshop","hammer","find cup",()),
    ("","skates","find printer",()),
    ("","lamp desk notebook","inspect desk",(8,)),
]
BASE = (35,45,20)


def evaluate(memory, weights, cases, show=False):
    memory.weights = tuple(w / 100 for w in weights)
    correct = 0
    for room, labels, goal, expected in cases:
        query = dict(location_type=room, visible=labels.split(), mission=goal)
        hits = memory.retrieve(query, k=1)
        actual = int(hits[0][0]["id"].split("_")[1]) if hits else None
        ok = actual in expected if expected else actual is None
        correct += ok
        if show and not ok:
            print("  Miss:", query, "expected", expected or None, "got", actual)
    return correct


def main():
    memory = Memory(ROOT / "prior_experiences.json")
    scores = {}
    for room in range(0,101,5):
        for objects in range(0,101-room,5):
            mission = 100 - room - objects
            weights = (room,objects,mission)
            scores[weights] = evaluate(memory, weights, DEV)
    assert len(scores) == 231
    best = max(scores.values())
    tied = [w for w in scores if scores[w] == best]
    # Predefined tie-break: smallest squared distance to baseline, then tuple order.
    chosen = min(tied, key=lambda w: (sum((a-b)**2 for a,b in zip(w,BASE)),w))
    with (ROOT / "tests/grid_results.csv").open("w",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["room_pct","objects_pct","mission_pct","dev_correct","dev_total"])
        for w in sorted(scores,key=lambda w:-scores[w]):
            writer.writerow([*w,scores[w],len(DEV)])
    print(len(scores),"combinations,",len(tied),"tied for first on development cases")
    for label,w in [("Baseline",BASE),("Selected",chosen)]:
        print(label,w,"development",scores[w],"/",len(DEV))
        print("Holdout",evaluate(memory,w,HOLDOUT,True),"/",len(HOLDOUT))


if __name__ == "__main__":
    main()

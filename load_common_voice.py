"""Week one data loading sketch for Common Voice Turkish.

Download a small validated slice from Mozilla Data Collective first,
then point DATA_DIR at the extracted folder. Logs clip counts,
duration, and speaker overlap, and writes a fixed held out test set.
"""
import csv
import collections
import pathlib
import random

DATA_DIR = pathlib.Path("cv-corpus-tr")
TEST_SIZE = 500
SEED = 42

def load_split(name):
    path = DATA_DIR / f"{name}.tsv"
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def main():
    validated = load_split("validated")
    invalidated = load_split("invalidated")
    print("validated clips", len(validated))
    print("invalidated clips", len(invalidated))
    speakers = collections.Counter(r["client_id"] for r in validated)
    print("validated speakers", len(speakers))
    overlap = {r["client_id"] for r in validated} & {r["client_id"] for r in invalidated}
    print("speaker overlap", len(overlap))
    rng = random.Random(SEED)
    test = rng.sample(validated, TEST_SIZE)
    with open("held_out_test.tsv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=test[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(test)
    print("held out test clips", len(test))

if __name__ == "__main__":
    main()

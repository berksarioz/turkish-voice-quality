"""Common Voice Turkish loader (v2).

Usage: python load_common_voice.py [DATA_DIR]

DATA_DIR is taken from sys.argv[1] when given and otherwise defaults to
cv-corpus-tr, the extracted Common Voice Turkish folder. Logs clip counts,
speakers, speaker overlap, and duration when a duration column exists.

Writes train.tsv and held_out_test.tsv. The held-out test set is a fixed
sample of 500 validated clips (seed 42), and those clips are excluded from
train.tsv so held-out clips do not leak into training.
"""
import csv
import pathlib
import random
import sys

DATA_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("cv-corpus-tr")
TEST_SIZE = 500
SEED = 42
DURATION_COLUMNS = ("duration", "duration_seconds", "clip_duration", "length", "duration_ms")


def load_split(name):
    path = DATA_DIR / f"{name}.tsv"
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader), reader.fieldnames or []


def write_split(name, rows, fieldnames):
    with open(name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def speakers(rows):
    return {row["client_id"] for row in rows if row.get("client_id")}


def duration_hours(rows, fieldnames):
    column = next((name for name in DURATION_COLUMNS if name in fieldnames), None)
    if column is None:
        return None, None
    total = 0.0
    for row in rows:
        try:
            total += float(row.get(column) or 0)
        except ValueError:
            pass
    seconds = total / 1000 if column == "duration_ms" else total
    return column, seconds / 3600


def main():
    validated, validated_fields = load_split("validated")
    invalidated, invalidated_fields = load_split("invalidated")
    print("validated clips", len(validated))
    print("invalidated clips", len(invalidated))

    validated_speakers = speakers(validated)
    invalidated_speakers = speakers(invalidated)
    print("validated speakers", len(validated_speakers))
    print("invalidated speakers", len(invalidated_speakers))
    print("speaker overlap", len(validated_speakers & invalidated_speakers))

    rng = random.Random(SEED)
    test_indices = rng.sample(range(len(validated)), min(TEST_SIZE, len(validated)))
    test_index_set = set(test_indices)
    test = [validated[i] for i in test_indices]
    train = [row for i, row in enumerate(validated) if i not in test_index_set]
    assert len(train) + len(test) == len(validated)

    write_split("train.tsv", train, validated_fields)
    write_split("held_out_test.tsv", test, validated_fields)
    print("train clips", len(train))
    print("held out test clips", len(test))

    train_speakers = speakers(train)
    test_speakers = speakers(test)
    print("train speakers", len(train_speakers))
    print("test speakers", len(test_speakers))
    print("train/test speaker overlap", len(train_speakers & test_speakers))

    column, _ = duration_hours(validated, validated_fields)
    if column is None:
        print("duration: no duration column in validated.tsv, so duration is not reported")
    else:
        for label, rows, fields in (
            ("validated", validated, validated_fields),
            ("invalidated", invalidated, invalidated_fields),
            ("train", train, validated_fields),
            ("held out test", test, validated_fields),
        ):
            column, hours = duration_hours(rows, fields)
            if column is None:
                print(f"{label} duration: no duration column, so duration is not reported")
            else:
                print(f"{label} duration hours ({column})", round(hours, 2))


if __name__ == "__main__":
    main()

"""Rebuild both corpus WERs from the released recording-level counts."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def load(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    corpus = defaultdict(set)
    for row in json.loads((DATA / "corpus.json").read_text()):
        corpus[row["dataset"]].add(row["id"])
    totals = defaultdict(Counter)
    seen = defaultdict(set)
    for row in load("recording-scores.csv"):
        key = row["dataset"], row["model"]
        if row["id"] in seen[key]:
            raise ValueError(f"Duplicate recording {row['id']} for {key}")
        seen[key].add(row["id"])
        totals[key].update({k: int(row[k]) for k in (
            "substitutions", "deletions", "insertions", "reference_words",
            "diagnostic_errors", "diagnostic_reference_words")})

    summaries = load("accuracy.csv")
    expected = {(row["dataset"], row["model"]) for row in summaries}
    if set(totals) != expected or len(expected) != len(summaries):
        raise ValueError("Summary and recording-level groups differ")

    for row in sorted(summaries, key=lambda r: (r["dataset"], float(r["wer"]))):
        dataset, model = key = row["dataset"], row["model"]
        if seen[key] != corpus[dataset] or len(seen[key]) != int(row["samples"]):
            raise ValueError(f"Incomplete recording set for {key}")
        counts = totals[key]
        errors = sum(counts[k] for k in ("substitutions", "deletions", "insertions"))
        primary = errors / counts["reference_words"]
        diagnostic = counts["diagnostic_errors"] / counts["diagnostic_reference_words"]
        if not (math.isclose(primary, float(row["wer"])) and
                math.isclose(diagnostic, float(row["diagnostic_wer"]))):
            raise ValueError(f"WER differs from the archived summary for {key}")
        print(f"{dataset:16} {model:23} {len(seen[key]):3} {primary:9.2%} {diagnostic:11.2%}")


if __name__ == "__main__":
    print(f"{'Dataset':16} {'System':23} {'N':>3} {'Primary':>9} {'Diagnostic':>11}")
    main()

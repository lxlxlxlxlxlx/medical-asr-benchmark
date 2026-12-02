"""Score a system on a frozen Med-Dictate or Core IM recording set."""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from rapidfuzz.distance import Levenshtein
from whisper_normalizer import EnglishTextNormalizer
from diagnostic_rules import COMMAND, DISCOURSE, FORMATS, MINIMAL_FILLER

DATA = Path(__file__).resolve().parent / "data"
ENGLISH = EnglishTextNormalizer()
TYPOGRAPHY = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", **dict.fromkeys("()[]<>", " ")})


def normalize(text, dataset, diagnostic=False):
    if dataset == "core-im-podcast":
        text = unicodedata.normalize("NFKC", text).translate(TYPOGRAPHY)
    elif diagnostic:
        text = re.sub(r"[<>\[\]()]", " ", text)
    text = ENGLISH(text)
    if diagnostic:
        if dataset == "med-dictate":
            text = " ".join(COMMAND.sub(" ", text).split())
        text = re.sub(r"\b(?:[a-z] ){1,}[a-z]\b", lambda m: m[0].replace(" ", ""), text)
        for pattern, replacement in FORMATS:
            text = re.sub(pattern, replacement, text)
        text = DISCOURSE.sub(" ", MINIMAL_FILLER.sub(" ", text))
    return " ".join(text.split())


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def evaluate(dataset, rows):
    corpus = {r["id"]: r for r in json.loads((DATA / "corpus.json").read_text())
              if r["dataset"] == dataset}
    seen = set()
    totals = Counter()
    for row in rows:
        key = row["id"]
        if key not in corpus or key in seen:
            raise ValueError(f"Unknown or duplicate recording: {key}")
        seen.add(key)
        for field, diagnostic in [("primary", False), ("diagnostic", True)]:
            reference = normalize(row["reference"], dataset, diagnostic)
            if digest(reference) != corpus[key][field + "_reference_sha256"]:
                raise ValueError(f"{key}: reference differs under {field} normalization")
            hypothesis = normalize(row["hypothesis"], dataset, diagnostic)
            words = reference.split()
            totals[field + "_errors"] += Levenshtein.distance(words, hypothesis.split())
            totals[field + "_words"] += len(words)
    if seen != corpus.keys():
        raise ValueError(f"Missing {len(corpus) - len(seen)} recordings")
    return {"recordings": len(seen), **totals,
            "primary_wer": totals["primary_errors"] / totals["primary_words"],
            "diagnostic_wer": totals["diagnostic_errors"] / totals["diagnostic_words"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=["med-dictate", "core-im-podcast"])
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    with args.jsonl.open(encoding="utf-8") as stream:
        result = evaluate(args.dataset, (json.loads(line) for line in stream if line.strip()))
    print(json.dumps(result, indent=2))

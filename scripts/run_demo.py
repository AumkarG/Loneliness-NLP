#!/usr/bin/env python3
"""
Simple, self-contained demo that shows a minimal end-to-end flow using the example dataset.

What it does:
- Reads `data/example_posts.json`
- Splits posts into chunk files under `data/chunks/` (configurable chunk size)
- Extracts simple keyword frequencies per chunk and writes `outputs/demo_keywords.json`
- Flags posts that contain simple loneliness signals and writes `outputs/demo_loneliness.json`

This demo uses only the Python standard library so it runs without installing the NLP dependencies.
"""
from pathlib import Path
import json
import re
from collections import Counter, defaultdict


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXAMPLE = DATA / "example_posts.json"
CHUNKS_DIR = DATA / "chunks"
OUTPUTS = ROOT / "outputs"


STOPWORDS = {
    "the",
    "and",
    "is",
    "a",
    "an",
    "to",
    "i",
    "in",
    "of",
    "for",
    "with",
    "on",
    "that",
    "this",
    "it",
}

LONELINESS_KEYWORDS = {"lonely", "alone", "isolated", "isolation", "loneliness"}


def read_posts(path: Path):
    with path.open("r", encoding="utf8") as f:
        return json.load(f)


def chunk_posts(posts, size=2):
    for i in range(0, len(posts), size):
        yield posts[i : i + size]


def tokenize(text: str):
    tokens = re.findall(r"\w+", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def extract_keywords_from_chunk(chunk):
    counter = Counter()
    for p in chunk:
        text = (p.get("title", "") or "") + " " + (p.get("body", "") or "")
        counter.update(tokenize(text))
    return counter.most_common(10)


def detect_loneliness(post):
    text = ((post.get("title", "") or "") + " " + (post.get("body", "") or "")).lower()
    found = [k for k in LONELINESS_KEYWORDS if k in text]
    return bool(found), found


def main():
    posts = read_posts(EXAMPLE)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)

    demo_keywords = {}
    demo_loneliness = {}

    for idx, chunk in enumerate(chunk_posts(posts, size=2), start=1):
        chunk_file = CHUNKS_DIR / f"chunk_{idx}.json"
        with chunk_file.open("w", encoding="utf8") as f:
            json.dump(chunk, f, ensure_ascii=False, indent=2)

        kws = extract_keywords_from_chunk(chunk)
        demo_keywords[f"chunk_{idx}"] = kws

        # per-post loneliness flags
        for p in chunk:
            flagged, found = detect_loneliness(p)
            demo_loneliness[p.get("id")] = {"flagged": flagged, "keywords": found}

    with (OUTPUTS / "demo_keywords.json").open("w", encoding="utf8") as f:
        json.dump(demo_keywords, f, ensure_ascii=False, indent=2)

    with (OUTPUTS / "demo_loneliness.json").open("w", encoding="utf8") as f:
        json.dump(demo_loneliness, f, ensure_ascii=False, indent=2)

    print("Demo complete.")
    print(f"Chunks written to: {CHUNKS_DIR}")
    print(f"Keywords -> {OUTPUTS / 'demo_keywords.json'}")
    print(f"Loneliness flags -> {OUTPUTS / 'demo_loneliness.json'}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""BERTopic wrapper script

Usage examples:

# create and activate a venv (recommended)
# python3 -m venv .venv
# source .venv/bin/activate
# pip install -r requirements.txt

# Run with a sample dataset shipped in the script
python3 bertopic_model.py

# Run on a text file (one document per line)
python3 bertopic_model.py --input /path/to/docs.txt

# Run on CSV with a text column
python3 bertopic_model.py --input /path/to/data.csv --text-column text

This script will:
- load documents from a file or use a small sample
- compute embeddings with SentenceTransformers
- fit BERTopic and print topic summary
- save the fitted model to disk (optional)
"""

import argparse
import json
import os
import sys
from typing import List, Optional

import pandas as pd
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer


SAMPLE_DOCS = [
    "I love reading about machine learning and data science.",
    "The quick brown fox jumped over the lazy dog.",
    "I dislike spam emails and scam calls.",
    "Deep learning models need a lot of data to train properly.",
    "I enjoy long walks on the beach and relaxing with a cup of coffee.",
    "The movie was fantastic and the acting superb.",
    "I am worried about the economic consequences of the policy.",
    "My cat loves to sleep on my laptop while I work.",
]


def load_documents(path: Optional[str], text_column: Optional[str] = None) -> List[str]:
    """Load documents from a file path. Supports .txt, .csv, .jsonl, .json (list), or None.

    - .txt : one document per line
    - .csv : specify --text-column (default: first column if not provided)
    - .jsonl: one JSON per line. Tries to read string field from `text_column` or the first string field.
    - .json: a JSON list of strings or list of objects with `text_column`.
    """
    if not path:
        return SAMPLE_DOCS

    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")

    ext = os.path.splitext(path)[1].lower()

    if ext == '.txt':
        with open(path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]

    if ext == '.csv':
        df = pd.read_csv(path)
        if text_column is None:
            # pick the first text-like column
            # prefer columns named 'text' or similar
            for cand in ['text', 'content', 'body']:
                if cand in df.columns:
                    text_column = cand
                    break
            if text_column is None:
                text_column = df.columns[0]
        return df[text_column].astype(str).fillna('').tolist()

    if ext in ('.jsonl', '.ndjson'):
        docs = []
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                if isinstance(obj, str):
                    docs.append(obj)
                elif text_column and text_column in obj:
                    docs.append(str(obj[text_column]))
                else:
                    # pick the first string field available
                    for v in obj.values():
                        if isinstance(v, str):
                            docs.append(v)
                            break
        return docs

    if ext == '.json':
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, list):
            if all(isinstance(x, str) for x in data):
                return data
            if text_column:
                return [str(item.get(text_column, '')) for item in data]
            # try to extract first string field per record
            docs = []
            for item in data:
                if isinstance(item, str):
                    docs.append(item)
                elif isinstance(item, dict):
                    for v in item.values():
                        if isinstance(v, str):
                            docs.append(v)
                            break
            return docs

    raise ValueError(f"Unsupported file extension: {ext}")


def preprocess(docs: List[str]) -> List[str]:
    # minimal preprocessing: strip and collapse spaces
    return [" ".join(d.split()).strip() for d in docs if d and d.strip()]


def fit_bertopic(docs: List[str], embedding_model_name: str = 'all-MiniLM-L6-v2', n_topics: Optional[int] = None):
    """Fit BERTopic on the provided documents and return the model and topics.

    If n_topics is provided, it will be used as `nr_topics` via BERTopic.
    """
    print(f"Computing embeddings with {embedding_model_name} for {len(docs)} documents...")
    embedder = SentenceTransformer(embedding_model_name)
    embeddings = embedder.encode(docs, show_progress_bar=True)

    print("Fitting BERTopic model...")
    if n_topics is None:
        topic_model = BERTopic(verbose=True)
    else:
        topic_model = BERTopic(nr_topics=n_topics, verbose=True)

    topics, probs = topic_model.fit_transform(docs, embeddings)
    return topic_model, topics, probs


def print_topic_summary(topic_model: BERTopic, top_n: int = 10):
    info = topic_model.get_topic_info()
    print("\nTopic Info (first 20 rows):")
    print(info.head(20).to_string(index=False))

    print("\nTop words for first 10 topics:")
    for topic_id in info['Topic'].tolist()[:10]:
        if topic_id == -1:
            continue
        print(f"-- Topic {topic_id} --")
        print(topic_model.get_topic(topic_id))


def save_model(topic_model: BERTopic, path: str):
    print(f"Saving model to {path}")
    topic_model.save(path)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description='Run BERTopic on a set of documents')
    p.add_argument('--input', '-i', help='Path to input file (.txt, .csv, .json, .jsonl). If omitted, a small sample is used')
    p.add_argument('--text-column', '-c', help='Text column name for CSV/JSONL/JSON files')
    p.add_argument('--output-model', '-o', help='Path to save the BERTopic model', default='bertopic_model')
    p.add_argument('--embedding-model', '-e', help='SentenceTransformers model name', default='all-MiniLM-L6-v2')
    p.add_argument('--nr-topics', type=int, help='Force number of topics (nr_topics)', default=None)
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    docs = load_documents(args.input, args.text_column)
    docs = preprocess(docs)
    if not docs:
        print("No documents to process. Exiting.")
        sys.exit(1)

    topic_model, topics, probs = fit_bertopic(docs, args.embedding_model, args.nr_topics)
    print_topic_summary(topic_model)
    save_model(topic_model, args.output_model)


if __name__ == '__main__':
    main()

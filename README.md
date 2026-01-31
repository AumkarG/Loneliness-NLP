# Loneliness-NLP

A small toolkit of scripts for generating and analysing Reddit-style posts and conversations about loneliness, intended to support experiments with LLMs and downstream NLP pipelines.

This repository contains data-creation helpers, keyword generation, topic modelling and loneliness-detection utilities used to create synthetic Reddit conversation content and to analyse real subreddit data.

## What this repo contains

- `code/remove_stopwords.py` — utility to remove stopwords from text.
- `code/data_creation/json_chunking.py` — split large JSON data into chunks for processing or publishing.
- `code/keyword_generation/` — scripts to create keyword sets and generate related synonyms/antonyms:
  - `generate_keyword_set.py`
  - `llm_synonyms.py`
  - `synonym_antonyms.py`
  - `outputs/similarity_list.txt`, `outputs/similarity_list1.txt` (example outputs)
- `code/loneliness_detection/` — analysis scripts and models to detect loneliness-related content from subreddit posts:
  - `keyword_subreddit_analysis.py`
  - `loneliness_detection.py`
  - `subreddit_analysis.py`
  - `subreddit_count.py`
- `code/optimized_spark_execution/lonely_spark.py` — example optimized pipeline using Spark (for larger datasets).
- `code/topic_modelling/` — topic modelling helpers and visualization generators:
  - `bertopic_model.py`
  - `bifurcate_topics.py`
  - `create_word_clouds.py`
  - `topic_modelling.py`

## Purpose

Primary use cases:
- Generate keyword sets and related synonyms to seed LLM-driven generation of simulated Reddit posts about loneliness.
- Chunk and prepare JSON datasets for ingestion by LLMs or downstream NLP pipelines.
- Run simple detection and analysis scripts to identify loneliness-related signals in subreddit posts.
- Run topic modelling and visualization over Reddit text.

## Quickstart

Prerequisites:
- Python 3.8+ (venv recommended)
- Typical NLP libraries may be required depending on which scripts you run. Common packages used across these scripts include: `pandas`, `nltk`, `scikit-learn`, `gensim`, `bertopic`, `spacy` and `pyspark` (for Spark-related code).

Recommended minimal setup (zsh):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
# Install packages as needed before running each script. Example:
pip install pandas nltk scikit-learn gensim bertopic spacy
```

Note: There is no top-level `requirements.txt` in this repository. If you want, I can add one listing exact dependencies used by the scripts.

## Example usage

1) Generate a keyword set (creates/updates files under `code/keyword_generation`):

```bash
python code/keyword_generation/generate_keyword_set.py
```

2) Create LLM-based synonyms or antonyms (may require API keys if using external LLMs):

```bash
python code/keyword_generation/llm_synonyms.py
python code/keyword_generation/synonym_antonyms.py
```

3) Chunk a large JSON dataset for processing:

```bash
python code/data_creation/json_chunking.py
```

4) Run loneliness detection scripts (example):

```bash
python code/loneliness_detection/loneliness_detection.py
python code/loneliness_detection/keyword_subreddit_analysis.py
```

5) Run the Spark-optimized pipeline (requires PySpark):

```bash
# Ensure pyspark is installed and configured
python code/optimized_spark_execution/lonely_spark.py
```

## Assumptions & notes

- Some scripts may expect data in specific folder locations or certain column names when reading CSV/JSON. Inspect individual scripts for exact I/O conventions.
- If any script calls an external LLM or API, make sure to set the corresponding API key as an environment variable or configure it in the script.
- If you want, I can create a `requirements.txt` or a minimal example dataset and an automated example that walks through the whole pipeline.

## Next steps (suggested)

1. Add a `requirements.txt` or `pyproject.toml` with exact pinned dependencies.
2. Add a small example dataset (or a script that creates synthetic examples) and a one-command demo that runs end-to-end.
3. Add docstrings and inline comments to scripts that assume specific input formats so others can reuse them easily.

Updates included in this commit:

- Added `LICENCE` (MIT) at the repository root.
- Added a `requirements.txt` listing common NLP packages referenced by the scripts.
- Added `data/example_posts.json` — a tiny example dataset.
- Added `scripts/run_demo.py` — a self-contained demo that chunks the example data, extracts simple keywords and flags posts that contain loneliness signals. It uses only the standard library so you can run it right away.

To run the demo (no extra packages required):

```bash
python scripts/run_demo.py
```

The demo will create `data/chunks/` and `outputs/` and write small JSON artifacts showing chunk contents, extracted keywords and simple loneliness flags.


## License

Specify your preferred license. If you don't have one yet, consider adding an `MIT` or `Apache-2.0` license file.

---

If you'd like, I can: add a `requirements.txt`, create a compact demo dataset and a one-command `make demo` or `scripts/run_demo.py` to show an end-to-end example. Tell me which you prefer and I will implement it next.

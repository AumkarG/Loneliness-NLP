from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
import json
from umap import UMAP
from hdbscan import HDBSCAN
from collections import Counter


# 1. Prepare your Reddit posts (a list of strings)
file_path = '/home/agadekar8/loneliness_taxonomy/outputs/refined_keywrds_ngram.json'

# Load records and build documents while keeping original records for later saving
records = []
documents = []
for line in open(file_path, 'r', encoding='utf-8'):
    record = json.loads(line)
    records.append(record)
    text = record.get("selftext", "") or ""
    if text in ("[deleted]", "[removed]"):
        text = ""
    title = record.get("title", "") or ""
    combined = (text + " " + title).strip()
    documents.append(combined)

# Filter out empty or very short documents which often become outliers (-1)
valid_idx = [i for i, d in enumerate(documents) if d and len(d.split()) >= 3]
filtered_records = [records[i] for i in valid_idx]
filtered_documents = [documents[i] for i in valid_idx]
print(len(filtered_documents), "documents loaded (filtered empty/short).")


# 2. Initialize embedding, UMAP and HDBSCAN + BERTopic
# Use a lightweight sentence-transformer for speed; change if you need better embeddings
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# UMAP: tune n_neighbors and min_dist. A larger n_neighbors (15-50) usually reduces fragmentation.
umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.1, metric='cosine', random_state=42)

# HDBSCAN controls clustering; min_cluster_size determines what becomes noise (-1).
# Lower this to allow smaller clusters, and min_samples controls conservativeness (0 or 1 is permissive).
# Ensure prediction_data=True so HDBSCAN exposes data needed for
# all_points_membership_vectors (used by BERTopic to calculate probabilities).
hdbscan_model = HDBSCAN(min_cluster_size=20,
                        min_samples=1,
                        metric='euclidean',
                        cluster_selection_method='eom',
                        prediction_data=True)

topic_model = BERTopic(embedding_model=embedding_model,
                       umap_model=umap_model,
                       hdbscan_model=hdbscan_model,
                       language="english",
                       calculate_probabilities=True,
                       verbose=True,
                       min_topic_size=20)

topics, probs = topic_model.fit_transform(filtered_documents)

# Diagnostics: how many documents got each topic, and proportion labeled -1 (outliers)
counts = Counter(topics)
total = len(topics)
print("\nTopic assignment counts (topic_id: count):")
for topic_id, cnt in counts.most_common():
    pct = cnt / total * 100
    print(f"  {topic_id}: {cnt} ({pct:.1f}%)")

outlier_count = counts.get(-1, 0)
print(f"\nOutliers (-1): {outlier_count}/{total} ({outlier_count/total*100:.1f}%)")


# 3. Get the discovered topics (top words per topic)
topic_info = topic_model.get_topic_info()
print("\nTop topics summary:")
print(topic_info.head(20))

# 5. Save topic assignments for each document
import csv
import os
out_dir = '/home/agadekar8/loneliness_taxonomy/outputs'
os.makedirs(out_dir, exist_ok=True)
csv_path = os.path.join(out_dir, 'topic_assignments.csv')
jsonl_path = os.path.join(out_dir, 'topic_assignments.jsonl')

# Compute top probability per document (if probabilities were calculated)
top_probs = [None] * len(topics)
if probs is not None:
    try:
        # probs can be an iterable of iterables or a numpy array
        for i, p in enumerate(probs):
            try:
                top_probs[i] = float(max(p))
            except Exception:
                top_probs[i] = None
    except Exception:
        # fallback: leave as None
        top_probs = [None] * len(topics)

print(f"\nSaving topic assignments to {csv_path} and {jsonl_path} ...")
with open(csv_path, 'w', newline='', encoding='utf-8') as cf:
    writer = csv.DictWriter(cf, fieldnames=['index', 'topic', 'top_probability', 'title', 'selftext', 'combined'])
    writer.writeheader()
    for i, (rec, doc, topic, prob) in enumerate(zip(filtered_records, filtered_documents, topics, top_probs)):
        writer.writerow({
            'index': i,
            'topic': int(topic),
            'top_probability': (None if prob is None else round(prob, 6)),
            'title': rec.get('title', ''),
            'selftext': rec.get('selftext', ''),
            'combined': doc
        })

with open(jsonl_path, 'w', encoding='utf-8') as jf:
    for rec, doc, topic, prob in zip(filtered_records, filtered_documents, topics, top_probs):
        out = dict(rec) if isinstance(rec, dict) else {'record': rec}
        out['combined'] = doc
        out['topic'] = int(topic)
        out['top_probability'] = (None if prob is None else round(prob, 6))
        jf.write(json.dumps(out, ensure_ascii=False) + '\n')

print('Saved assignments.')

# 6. Save topic summary and per-topic details
topic_summary_csv = os.path.join(out_dir, 'topic_summary.csv')
topic_summary_json = os.path.join(out_dir, 'topic_summary.json')
topic_details_txt = os.path.join(out_dir, 'topic_details.txt')

# topic_info is a pandas DataFrame; save CSV and JSON
try:
    topic_info.to_csv(topic_summary_csv, index=False)
    topic_info.to_json(topic_summary_json, orient='records', force_ascii=False)
    print(f"Saved topic summary to {topic_summary_csv} and {topic_summary_json}")
except Exception as e:
    print(f"Could not save topic summary DataFrame: {e}")

# Save a readable text file with top words and representative documents for each topic
try:
    with open(topic_details_txt, 'w', encoding='utf-8') as td:
        for tid in topic_info['Topic'].tolist():
            td.write(f"Topic {tid}\n")
            if tid == -1:
                td.write("  (outliers / noise)\n\n")
                continue
            words = topic_model.get_topic(tid)
            td.write("  Top words: \n")
            td.write("    " + ", ".join([w for w, _ in words[:20]]) + "\n")
            # show up to 3 representative documents
            docs = topic_model.get_representative_docs(tid)
            td.write("  Representative docs:\n")
            for d in docs[:3]:
                td.write("    - " + d.replace('\n', ' ')[:400] + "\n")
            td.write("\n")
    print(f"Saved topic details to {topic_details_txt}")
except Exception as e:
    print(f"Could not save topic details text file: {e}")

# 7. Visualize the topics (highly recommended)
try:
    viz = topic_model.visualize_topics()
    # In some environments this returns a plotly figure; attempt to show/save if needed.
except Exception as e:
    print(f"Could not visualize topics interactively: {e}")

try:
    # correct method name is visualize_barchart (singular)
    barchart = topic_model.visualize_barchart()
except Exception as e:
    print(f"Could not create barchart visualization: {e}")
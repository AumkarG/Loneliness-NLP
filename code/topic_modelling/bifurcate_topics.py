import json
from collections import defaultdict, Counter


topics_filename = "/home/agadekar8/loneliness_taxonomy/outputs/topic_assignments.jsonl"

topics = dict()

with open(topics_filename, 'r', encoding='utf-8') as tf:
    records = [json.loads(line) for line in tf]  
    for r in records:
        r['subreddit'] = r.get('subreddit', 'unknown')
        r['topic'] = int(r.get('topic', -1))
        if r['topic'] not in topics:
            topics[r['topic']] = []

        topics[r['topic']].append(r)

print(f"Loaded {len(records)} records from {topics_filename}")

for topic_id, recs in topics.items():
    with open(f"/home/agadekar8/loneliness_taxonomy/outputs/topics/topic_{topic_id}_subreddit_count.json", 'w', encoding='utf-8') as scfile:
        json.dump(recs, scfile, indent=2)
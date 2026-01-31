import json
from collections import defaultdict, Counter


subreddit_count_filename = "/home/agadekar8/loneliness_taxonomy/data/2019_01.json"



subreddits = { }
count = 0
for line in open(subreddit_count_filename, 'r', encoding='utf-8'):
    if count ==1000000:
        break
    count+=1

    record = json.loads(line)
    subreddit = record.get("subreddit", "unknown")
    subreddits[subreddit] = subreddits.get(subreddit, 0) + 1

with open("1mil_subreddit_count.json", 'w', encoding='utf-8') as scfile:
    json.dump(subreddits, scfile, indent=2)



import json
from collections import defaultdict, Counter
input_filename = "/home/agadekar8/loneliness_taxonomy/outputs/refined_keywrds_ngram.json"
subreddit_count_filename = "/home/agadekar8/loneliness_taxonomy/code/1mil_subreddit_count.json"

import csv

subreddit_count = {}
keyword_dict = []
count = 0
for line in open(input_filename, 'r', encoding='utf-8'):
    count+=1
    if count%10000 == 0:
        print(f"Processed {count} lines")
    record = json.loads(line)
    subreddit = record.get("subreddit", "unknown")
    keywords = record.get("found_keywords", [])
    if keywords:   
        for i in keywords:
            keyword_dict.append(i) 
        
    subreddit_count[subreddit] = subreddit_count.get(subreddit, 0) + 1
for subreddit, count in subreddit_count.items():
    if count > 10:
    #    print(f"{subreddit}: {count}")
        pass

sorted_subreddit_count = dict(sorted(subreddit_count.items(), key=lambda item: item[1], reverse=True)[:100])

with open(subreddit_count_filename, 'r', encoding='utf-8') as file:
    total_count = json.load(file)

percentage_threshold = 0.15
count_threshold = 20
ct = 0  
perc_dict = {}
for subreddit in subreddit_count:
    if subreddit in total_count:
        if total_count[subreddit] > count_threshold and subreddit_count[subreddit]/total_count[subreddit] > 0.15:
            perc_dict[subreddit] = (subreddit_count[subreddit]/total_count[subreddit], subreddit_count[subreddit], total_count[subreddit])
            ct+=1
          #  print(f"{key}: {subreddit_count[subreddit]} out of {total_count[subreddit]}")
    else:
        print(f"{key}: {subreddit_count[subreddit]} out of 0")

print("total unique subreddits in this sample:", len(total_count))
print("total unique subreddits in this filtered set:", len(subreddit_count))
print("Number of subreddits with high volume of lonely posts:", ct) 

print("Top 100 subreddits by percentage of lonely posts:")
sorted_perc_dict = dict(sorted(perc_dict.items(), key=lambda item: item[1][0], reverse=True)[:100])
for key, value in sorted_perc_dict.items():
    # Print in tabular (CSV) format: subreddit, percentage, count, total
    print(f"{key}\t{value[0]:.4f}\t{value[1]}\t{value[2]}")

z='''
with open("top_100_subreddits_all_keywords.csv", "w", newline='', encoding='utf-8') as csvfile:
    writer = csv.writer(csvfile, delimiter=',')
    writer.writerow(["subreddit", "percentage", "count", "total"])
    for key, value in sorted_perc_dict.items():
        writer.writerow([key, f"{value[0]:.4f}", value[1], value[2]])'''
#print(Counter(keyword_dict))
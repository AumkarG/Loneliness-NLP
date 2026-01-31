import json
import time

input_filename = "/home/agadekar8/loneliness_taxonomy/input_data/2019_01.json"
keys_to_keep = {"subreddit", "subreddit_id", "author", "selftext", "url", "title"}

start_time = time.time()
batch_size = 100000
file_count = 1
count = 0
outfile = None

num_lines = int(input("Enter the number of lines to chunk : "))

with open(input_filename, 'r', encoding='utf-8') as infile:
    for i, line in enumerate(infile):
        if i>num_lines:
            break
        if i % batch_size == 0:
            if outfile:
                outfile.close()
            output_filename = f"/home/agadekar8/loneliness_taxonomy/input_data/data_chunks/filtered_{file_count}.json"
            outfile = open(output_filename, 'w', encoding='utf-8')
            file_count += 1
        record = json.loads(line)
        filtered_record = {k: record.get(k, None) for k in keys_to_keep}
        json_line = json.dumps(filtered_record)
        outfile.write(json_line + "\n")
        count += 1

if outfile:
    outfile.close()

end_time = time.time()
print(f"Processing completed in {end_time - start_time:.2f} seconds")
print(f"Total records processed: {count}")
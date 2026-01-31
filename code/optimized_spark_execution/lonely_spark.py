from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, array, lit
from pyspark.sql.functions import array_contains
from functools import reduce

# Set up the Spark session
spark = SparkSession.builder.appName("KeywordFilter").getOrCreate()

input_filename = "/home/agadekar8/2019_01.json"
output_filename = "horrible_ngram.json"
keys_to_keep = ["subreddit", "subreddit_id", "author", "selftext", "url", "title"]
keywords = [
    "lone", "alone", "loner", "lonely", "lonesome", "lonelier", "loneliest",
    "loneliness", "isolated", "depressed", "sad", "angry", "afraid", "fear",
    "seclusion", "solitude", "sleepless", "closeness", "oneself", "pray",
    "unease", "self-hatred", "boredom", "emptiness", "alienation", "vulnerability",
    "longing", "anxiety", "frustration", "pain", "homesickness", "disappointment",
    "heartbreak", "sorrow", "sadness", "rejection", "hurts", "helpless", "crave",
    "isolation", "wilderness", "mental", "stillness", "contemplation", "grief",
    "alleviate", "despair", "guilt", "stress", "unhappiness", "abandonment"
]

df = spark.read.json(input_filename)

# Lowercase selftext and title for keyword search
df = df.withColumn("selftext_lc", lower(col("selftext"))).withColumn("title_lc", lower(col("title")))

# Build a combined string column for efficient matching
df = df.withColumn("combined", col("selftext_lc") + lit(" ") + col("title_lc"))

# Use 'rlike' to filter if ANY keyword appears:
regex = "|".join([fr"\b{kw}\b" for kw in keywords])
filtered_df = df.filter(col("combined").rlike(regex))

# Optionally, to get keywords found per row (without UDF): generate boolean columns and collect
from pyspark.sql.functions import expr

for kw in keywords:
    filtered_df = filtered_df.withColumn(f"matched_{kw}", col("combined").rlike(fr"\b{kw}\b"))

# Gather which keywords matched per row (bit fiddly, avoids true UDFs)
matched_cols = [f"matched_{kw}" for kw in keywords]
found_keywords_expr = "array(" + ", ".join([f"IF({c}, '{kw}', null)" for c, kw in zip(matched_cols, keywords)]) + ")"
filtered_df = filtered_df.withColumn("found_keywords", expr(found_keywords_expr))

# Optionally, remove nulls from found_keywords
filtered_df = filtered_df.withColumn(
    "found_keywords",
    expr("filter(found_keywords, x -> x is not null)")
)

# Select required columns and save as json
for k in keys_to_keep:
    if k not in filtered_df.columns:
        filtered_df = filtered_df.withColumn(k, lit(None))

filtered_df.select(*keys_to_keep, "found_keywords").write.mode("overwrite").json(output_filename)

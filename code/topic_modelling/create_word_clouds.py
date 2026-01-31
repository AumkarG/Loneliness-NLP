import json
import nltk
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os   
from collections import Counter
from typing import List, Union

path = "/home/agadekar8/loneliness_taxonomy/outputs/topics"
output_path = "/home/agadekar8/loneliness_taxonomy/outputs/wordclouds"
os.makedirs(output_path, exist_ok=True)

nltk.download('stopwords')
nltk.download('punkt_tab')
from nltk.corpus import stopwords
stop_words = set(stopwords.words('english'))

def generate_wordcloud(text: str, topic_id):
    wordcloud = WordCloud(width=800, height=400, background_color='white', stopwords=stop_words, collocations=False).generate(text)
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title(f'Topic {topic_id} Word Cloud', fontsize=16)
    plt.tight_layout(pad=0)
    plt.savefig(os.path.join(output_path, f'topic_{topic_id}_wordcloud.png'))
    plt.close()

def generate_bigram_wordcloud(texts: Union[str, List[str]], topic_id):
    """Generate a bigram wordcloud from a string or list of strings.

    This produces bigram frequencies across all provided documents and uses
    generate_from_frequencies for correct weighting.
    """
    if isinstance(texts, str):
        texts = [texts]

    # tokenize, filter non-alpha tokens and stopwords, then collect tokens across docs
    tokens = []
    for doc in texts:
        # basic tokenization; keeps only alphabetic tokens
        doc_tokens = [w for w in nltk.word_tokenize(doc.lower()) if w.isalpha() and w not in stop_words]
        tokens.extend(doc_tokens)

    # build bigrams and count frequencies
    bigrams = list(nltk.bigrams(tokens))
    if not bigrams:
        print(f"No bigrams for topic {topic_id} (not enough tokens).")
        return

    bigram_strings = [' '.join(b) for b in bigrams]
    freqs = Counter(bigram_strings)

    # generate wordcloud from bigram frequencies
    wordcloud = WordCloud(width=800, height=400, background_color='white', collocations=False).generate_from_frequencies(freqs)
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title(f'Topic {topic_id} Bigram Word Cloud', fontsize=16)
    plt.tight_layout(pad=0)
    plt.savefig(os.path.join(output_path, f'topic_{topic_id}_bigram_wordcloud.png'))
    plt.close()


for filename in os.listdir(path):
    if filename.endswith("_subreddit_count.json"):
        topic_id = filename.split('_')[1]
        with open(os.path.join(path, filename), 'r', encoding='utf-8') as f:
            records = json.load(f)
            # keep both combined text for unigram cloud and list of doc-level strings for bigrams
            combined_text = ' '.join([rec.get('title', '') + ' ' + rec.get('selftext', '') for rec in records])
            per_doc_texts = [rec.get('title', '') + ' ' + rec.get('selftext', '') for rec in records]
            generate_wordcloud(combined_text, topic_id)
            generate_bigram_wordcloud(per_doc_texts, topic_id)
            print(f"Generated word cloud for Topic {topic_id}")



#!/usr/bin/env python3
"""Small utility: remove stopwords from a string and reconstruct the string.

Provides two strategies:
- remove_stopwords_simple: splits on whitespace and rebuilds with single spaces
- remove_stopwords_regex: preserves punctuation and spacing where possible

Usage: python3 remove_stopwords.py
"""

import re
import nltk
from nltk.corpus import stopwords
from pprint import pprint


def ensure_stopwords(language='english'):
    try:
        _ = stopwords.words(language)
    except LookupError:
        nltk.download('stopwords', quiet=True)


def remove_stopwords_simple(text: str, language: str = 'english') -> str:
    """Remove stopwords by splitting on whitespace and rejoining.

    This lowercases tokens for matching but preserves original token case in output.
    Multiple original spaces collapse to a single space.
    """
    ensure_stopwords(language)
    stop = set(stopwords.words(language))
    tokens = text.split()
    out_tokens = [t for t in tokens if t.lower() not in stop]
    return ' '.join(out_tokens)


def remove_stopwords_regex(text: str, language: str = 'english') -> str:
    """Remove stopwords while trying to preserve punctuation and spacing.

    Tokenization rule: words (\w+), punctuation (not word, not space), and spaces (\s+).
    If a word is a stopword it is removed. If it is removed and followed by a space,
    that space is also removed to avoid leaving extra whitespace. Punctuation that directly
    follows a removed word is dropped too (so we don't end up with stray commas at the
    start of the output).
    """
    ensure_stopwords(language)
    stop = set(stopwords.words(language))
    tokens = re.findall(r"\w+|[^\w\s]+|\s+", text)

    out = []
    prev_removed = False

    for tok in tokens:
        if tok.isspace():
            # if previous token was removed, skip this space to avoid extra leading space
            if prev_removed:
                prev_removed = False
                continue
            out.append(tok)
            prev_removed = False
            continue

        if re.fullmatch(r"\w+", tok):
            if tok.lower() in stop:
                prev_removed = True
                continue
            out.append(tok)
            prev_removed = False
            continue

        # punctuation
        # if punctuation follows a removed word and the last output item is either empty or space,
        # skip punctuation to avoid leading punctuation
        if prev_removed and (not out or (out and out[-1].isspace())):
            prev_removed = False
            continue
        out.append(tok)
        prev_removed = False

    result = ''.join(out)
    # strip to avoid leading/trailing whitespace introduced by removals
    return result.strip()


if __name__ == '__main__':
    sample = """I went to the store, and the cashier said: 'Are you okay?' But I just smiled."""
    print("Original:\n", sample)
    print('\n--- simple split removal ---')
    print(remove_stopwords_simple(sample))
    print('\n--- regex-preserving removal ---')
    print(remove_stopwords_regex(sample))

    # show available english stopword count
    ensure_stopwords('english')
    print('\nEnglish stopwords count:', len(stopwords.words('english')))

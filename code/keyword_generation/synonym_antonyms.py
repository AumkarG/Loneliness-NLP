import spacy
import numpy as np
from nltk.corpus import wordnet

# Load a large English language model with word vectors
# 'en_core_web_lg' or 'en_core_web_md' are recommended for vector functionality.
# If you don't have it, install it using: python -m spacy download en_core_web_lg



def get_top_synonyms_from_full_vector_space(word_text, nlp, topn=5):
    """
    Get similar words using spaCy's word vectors
    
    Args:
        word_text (str): Input word to find similar words for
        nlp: spaCy language model
        topn (int): Number of similar words to return
        
    Returns:
        tuple: (top similar words, bottom similar words)
    """
    # 1. Get the Lexeme and Vector for the input word
    input_lexeme = nlp.vocab[word_text]
    
    if not input_lexeme.has_vector:
        return f"Warning: The word '{word_text}' is not in the full vector space. Cannot find synonyms."
        
    input_vector = input_lexeme.vector
    input_norm = input_lexeme.vector_norm
    
    similarities = []
    
    # 2. Iterate through ALL keys (word hashes) in the vector table
    # This ensures we access the full set of ~685,000 words.
    #print(len(nlp.vocab.vectors.key2row))
    for orth_hash in nlp.vocab.vectors.key2row:
        # Get the Lexeme object using the hash
        w = nlp.vocab[orth_hash] 
        
        # Apply standard filtering (exclude input word, non-words, very rare words)
        if w.text.lower() == word_text.lower():
            continue
        if w.is_stop: # Filter out very low-frequency or stop words
            continue
        
        # 3. Calculate similarity
        # Retrieve the vector from the model's vector data using the hash's row index
        candidate_vector = w.vector
        candidate_norm = w.vector_norm
        
        # Check for zero vector (to avoid division by zero)
        if candidate_norm == 0 or input_norm == 0:
            continue
            
        # Cosine Similarity Formula: (A . B) / (||A|| * ||B||)
        similarity = np.dot(input_vector, candidate_vector) / (input_norm * candidate_norm)
        
        similarities.append((w.text, similarity))
    
    similarities.sort(key=lambda item: item[1], reverse=True)

        #find unique words only
    seen = set()
    unique_similarities = []    
    for word, score in similarities:
            if word.lower() not in seen:
                seen.add(word.lower())
                unique_similarities.append((word.lower(), score))
    return unique_similarities[:topn],unique_similarities[-topn:],unique_similarities
    print(f"Total similar words found: {len(similarities)}")    

def get_wordnet_synonyms_antonyms(word):
    """
    Get synonyms and antonyms for a given word using NLTK's WordNet
    
    Args:
        word (str): The word to find synonyms and antonyms for
        
    Returns:
        tuple: (list of synonyms, list of antonyms)
    """
    synonyms = []
    antonyms = []
    
    # Get synsets for the word
    for syn in wordnet.synsets(word):
        # Add lemma names as synonyms (excluding the word itself)
        for lemma in syn.lemmas():
            if lemma.name() != word:
                synonyms.append(lemma.name())
            # Get antonyms
            if lemma.antonyms():
                antonyms.append(lemma.antonyms()[0].name())
    
    # Remove duplicates and sort
    synonyms = sorted(list(set(synonyms)))
    antonyms = sorted(list(set(antonyms)))
    
    return synonyms, antonyms

if __name__ == "__main__":
    
    # Example usage of WordNet synonyms/antonyms
    z='''
    test_word = "unhappy"
    syns, ants = get_wordnet_synonyms_antonyms(test_word)
    
    print(f"\nWordNet Synonyms for '{test_word}':")
    print(", ".join(syns) if syns else "No synonyms found")
    
    print(f"\nWordNet Antonyms for '{test_word}':")
    print(", ".join(ants) if ants else "No antonyms found")
    print("hello")

    # 4. Sort and Return the Top N results'''


    #synonyms & antonyms using spacy full vector space

    # Example Usage:
    # Note: You would run spacy.load('en_core_web_lg') once outside this function.
    nlp = spacy.load('en_core_web_lg')


    emotion_list = ["abandoned","rejected","lonely","sad","hurt","empty","alone","horrible",
                "terrible","inadequate","sorrow","saddness","rejection",
                "emptiness","heartache","helpless","helplessness","grief","guilt","loss","lost","unhappy","unhappiness"]

    for word in emotion_list[5:10]:
        synonyms,antonyms,similarities = get_top_synonyms_from_full_vector_space(word, nlp)
        print(f"Word: {word}")
        print("Synonyms:", synonyms)
        print("Antonyms:", antonyms)
        print("-----")
        with open("outputs/similarity_list.txt","a") as f:
            f.write(f"Word: {word}\n")
            for sim in similarities[:50]:
                f.write(f"{sim}\n")
            f.write("\n\n")




b='''
from transformers import pipeline

# Assuming 'gpt2' model is already loaded from your previous execution
try:
    generator = pipeline("text-generation", model="gpt2")
    print("Hugging Face 'gpt2' model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    generator = None

def get_synonym_antonym_hf_fixed(word, task="synonyms", generator=None):
    """
    Uses optimized prompts for GPT-2 to encourage list generation.
    """
    if generator is None:
        return ["Error: Generator model not loaded."]
        
    # --- PROMPT OPTIMIZATION ---
    if task == "synonyms":
        # We start the list for the model
        prompt = f"Synonyms for  the word {word} are: "
    elif task == "antonyms":
        # We define the relationship and start the list
        prompt = f"The opposite of {word} is: "
    else:
        return ["Invalid task. Choose 'synonyms' or 'antonyms'."]
    # ---------------------------

    # Generate the response
    result = generator(
        prompt, 
        max_new_tokens=15, 
        num_return_sequences=1,
        do_sample=True,             
        temperature=0.7,            
        pad_token_id=generator.tokenizer.eos_token_id 
    )
    
    # Extract and clean the generated text
    generated_text = result[0]['generated_text']
    # 1. Remove the prompt (using prompt length, as it's cleaner)
    # 2. Split the remaining text by commas/periods
    # 3. Take only the first few results (as the model may still ramble)
    
    completion = generated_text[len(prompt):].strip()
    
    # Attempt to split by common list separators
    cleaned_list = [w.strip() for w in completion.split(',') if w.strip()]
    
    # If the model starts generating a sentence, this cleanup might fail, 
    # but for simple words it often works better than the previous method.
    
    # Return up to the first 5 results
    return cleaned_list[:5]

# --- Example Usage with the 'lonely' word ---
if generator:
    word = "lonely"
    syns = get_synonym_antonym_hf_fixed(word, "synonyms", generator)
    ants = get_synonym_antonym_hf_fixed(word, "antonyms", generator)
    
    print("\n" + "=" * 30)
    print(f"Word: **{word}**")
    print("-" * 20)
    print(f"Hugging Face Synonyms (Fixed Prompt): {syns}")
    print(f"Hugging Face Antonyms (Fixed Prompt): {ants}")
    
    # Example for a better-performing word
    word_2 = "beautiful"
    syns_2 = get_synonym_antonym_hf_fixed(word_2, "synonyms", generator)
    ants_2 = get_synonym_antonym_hf_fixed(word_2, "antonyms", generator)
    
    print("\n" + "=" * 30)
    print(f"Word: **{word_2}**")
    print("-" * 20)
    print(f"Hugging Face Synonyms (Fixed Prompt): {syns_2}")
    print(f"Hugging Face Antonyms (Fixed Prompt): {ants_2}")'''
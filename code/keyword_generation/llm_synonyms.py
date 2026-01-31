"""
LLM-based synonyms/antonyms helper.

This module will:
- Use OpenAI's API (if OPENAI_API_KEY set and `openai` package available) to get synonyms and antonyms.
- Fall back to a local Transformers text-generation pipeline if OpenAI is not available.
- Return a Python dict with keys 'synonyms' and 'antonyms' (lists of strings).

Usage:
  export OPENAI_API_KEY=...  # optional
  python llm_synonyms.py "not happy"

Notes:
- OpenAI usage requires `openai` package installed and an API key in env var OPENAI_API_KEY.
- Transformers fallback may try to download models; avoid running it on environments without network.
"""
from __future__ import annotations
import os
import json
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def _build_prompt(phrase: str, top_k: int = 10) -> str:
    return (
        f"Provide up to {top_k} synonyms and up to {top_k} antonyms for the word or phrase: \"{phrase}\"."
        "\nIf the phrase contains negation (e.g. 'not happy'), interpret the intended meaning and return synonyms that match the implied meaning"
        " (for 'not happy' that would be synonyms like 'sad', 'unhappy')."
        "\nRespond ONLY with a single valid JSON object with two keys: \"synonyms\" and \"antonyms\"."
        " Each value should be a JSON array of strings (no explanations).\nExample output: {\"synonyms\":[\"sad\",\"unhappy\"], \"antonyms\":[\"happy\"]}"
    )


# ---- OpenAI helper ----

def _call_openai_chat(prompt: str, model: str = "gpt-4", timeout: int = 20) -> Optional[str]:
    """Call OpenAI ChatCompletion and return the assistant text, or None on failure."""
    try:
        import openai
    except Exception as e:
        logger.debug("openai package not available: %s", e)
        return None

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        logger.debug("OPENAI_API_KEY not set in environment")
        return None

    openai.api_key = api_key
    try:
        # Use ChatCompletion for structured responses
        resp = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "system", "content": "You are a helpful assistant."},
                      {"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=512,
            request_timeout=timeout,
        )
        # Extract assistant content
        content = resp.choices[0].message.content.strip()
        return content
    except Exception as e:
        logger.warning("OpenAI call failed: %s", e)
        return None


# ---- Transformers fallback ----

def _call_transformers(prompt: str, model_name: str = "gpt2", max_length: int = 256) -> Optional[str]:
    """Attempt to generate text with HuggingFace Transformers pipeline.

    This is a very weak fallback for environments without OpenAI access. The function
    tries to parse JSON from the generation output.
    """
    try:
        from transformers import pipeline
    except Exception as e:
        logger.debug("transformers not available: %s", e)
        return None

    try:
        gen = pipeline("text-generation", model=model_name)
        out = gen(prompt, max_length=max_length, do_sample=False)
        if isinstance(out, list) and out:
            text = out[0].get("generated_text", "")
            return text
        return None
    except Exception as e:
        logger.warning("Transformers generation failed: %s", e)
        return None


# ---- Top-level function ----

def get_synonyms_antonyms_llm(
    phrase: str,
    top_k: int = 10,
    prefer: str = "openai",
    openai_model: str = "gpt-4",
    hf_model: str = "gpt2",
) -> Dict[str, List[str]]:
    """
    Get synonyms and antonyms for a phrase using an LLM.

    Args:
      phrase: input word or phrase (e.g. 'happy', 'not happy')
      top_k: max number of items to request
      prefer: 'openai' or 'hf' to prefer a backend
      openai_model: model name for OpenAI
      hf_model: model name to pass to transformers fallback

    Returns:
      dict with keys 'synonyms' and 'antonyms' (lists). If the LLM cannot be called
      or parsing fails, returns empty lists.
    """
    prompt = _build_prompt(phrase, top_k=top_k)

    # Try chosen backend first
    if prefer == "openai":
        resp_text = _call_openai_chat(prompt, model=openai_model)
        if resp_text is None:
            resp_text = _call_transformers(prompt, model_name=hf_model)
    else:
        resp_text = _call_transformers(prompt, model_name=hf_model)
        if resp_text is None:
            resp_text = _call_openai_chat(prompt, model=openai_model)

    if not resp_text:
        logger.info("No LLM response available; returning empty lists")
        return {"synonyms": [], "antonyms": []}

    # Try to recover JSON from the LLM reply: the assistant is asked to return only JSON,
    # but we must be robust: find the first '{' and last '}' and parse.
    try:
        start = resp_text.find("{")
        end = resp_text.rfind("}")
        if start != -1 and end != -1 and end > start:
            json_text = resp_text[start : end + 1]
        else:
            # Fall back to the whole text
            json_text = resp_text
        parsed = json.loads(json_text)
        synonyms = parsed.get("synonyms") or parsed.get("synonym") or []
        antonyms = parsed.get("antonyms") or parsed.get("antonym") or []
        # Normalize items to strings and deduplicate while preserving order
        def normalize_list(items):
            seen = set()
            out = []
            for it in items:
                s = str(it).strip()
                if not s:
                    continue
                if s not in seen:
                    seen.add(s)
                    out.append(s)
            return out

        return {"synonyms": normalize_list(synonyms)[:top_k], "antonyms": normalize_list(antonyms)[:top_k]}
    except Exception as e:
        logger.warning("Failed to parse LLM response as JSON: %s", e)
        logger.debug("LLM response was: %s", resp_text)
        return {"synonyms": [], "antonyms": []}


# ---- CLI demo ----
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python llm_synonyms.py \"phrase\"")
        print("Example: python llm_synonyms.py \"not happy\"")
        sys.exit(1)

    phrase = sys.argv[1]

    # Quick check: do we have an OpenAI key?
    if os.environ.get("OPENAI_API_KEY"):
        print("OPENAI_API_KEY detected: will try OpenAI first.")
    else:
        print("No OPENAI_API_KEY detected. Will attempt local Transformers fallback if available.")

    result = get_synonyms_antonyms_llm(phrase, top_k=8)
    print("\nResult:")
    print(json.dumps(result, indent=2))

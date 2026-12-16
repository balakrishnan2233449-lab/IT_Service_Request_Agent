"""Retrieve policy sections from it_policies.pdf and grade how relevant they are."""
import re
from functools import lru_cache

from .data_loader import read_pdf_pages

HEADINGS = ["General rules (all requests)", "Hardware policy", "Software policy",
            "Privileged access policy", "Procurement policy"]
END_HEADING = "6. Process steps"
STOP_WORDS = {"the", "a", "an", "for", "of", "to", "and", "is", "my", "i", "need", "request", "policy"}
SYNONYMS = {"admin": "privileged access", "rights": "privileged access", "licence": "software",
            "license": "software", "laptop": "hardware", "monitor": "hardware", "budget": "procurement cost"}


@lru_cache(maxsize=1)
def chunks():
    """One chunk per policy section, with file, page and section as metadata."""
    result, current = [], None
    for page_number, text in enumerate(read_pdf_pages(), start=1):
        for line in text.splitlines():
            line = line.strip()
            if line in HEADINGS:
                current = {"file": "it_policies.pdf", "page": page_number, "section": line, "text": ""}
                result.append(current)
            elif line.startswith(END_HEADING):
                current = None
            elif current and line and not line.startswith(("FICTIONAL", "Nimbus Demo Works", "Page ")):
                current["text"] += line + " "
    return result


def _words(text):
    return set(re.findall(r"[a-z]+", text.lower())) - STOP_WORDS


def grade(chunk, query):
    """A section is Relevant if the query names its topic."""
    words = _words(query)
    topic = _words(chunk["section"].split(" (")[0])
    if topic and topic <= words:
        return "Relevant", f"The request is about '{chunk['section']}'."
    shared = words & _words(chunk["text"])
    if len(shared) >= 2:
        return "Partly relevant", "Shares words: " + ", ".join(sorted(shared)[:4])
    return "Not relevant", "Does not discuss this request."


def rewrite(query):
    """One simple rewrite: add policy words that mean the same thing."""
    extra = [SYNONYMS[w] for w in sorted(_words(query)) if w in SYNONYMS]
    return " ".join([query, *extra])


def search_policy(query, max_rewrites=1):
    """Search; if nothing is Relevant, rewrite the query at most once."""
    rewritten = False
    while True:
        graded = [dict(c, grade=g, reason=r) for c in chunks() for g, r in [grade(c, query)]]
        found = [c for c in graded if c["grade"] != "Not relevant"]
        if any(c["grade"] == "Relevant" for c in found) or rewritten or not max_rewrites:
            return {"query": query, "rewritten": rewritten, "results": found}
        query, rewritten = rewrite(query), True

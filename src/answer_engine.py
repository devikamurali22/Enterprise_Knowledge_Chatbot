
import os
from typing import Any, Dict, List
import ollama
from .vector_store import search


NOT_FOUND = "not found in the documents"
LLM_MODEL = os.getenv("OLLAMA_MODEL", "mistral:7b")

TOP_K = int(os.getenv("TOP_K", "4"))
MAX_CONTEXT_CHARS = int(os.getenv("MAX_CONTEXT_CHARS", "3500"))
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE", "1.45"))

SYSTEM_PROMPT = f"""
You are an internal enterprise knowledge-base assistant for ABC Company.

Rules:
1. Answer ONLY using the provided document context.
2. Do NOT use outside knowledge.
3. Do NOT guess or invent names, projects, costs, skills, dates, or assignments.
4. If the answer is not clearly present in the context, reply exactly:
   {NOT_FOUND}
5. Every factual answer must include citations using the source filenames from the context.
6. Keep the answer concise and suitable for HR/admin staff.
"""


def _filter_relevant_matches(matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Only keeps those relevant vector-search matches."""
    return [
        match
        for match in matches
        if match.get("distance") is None or match["distance"] <= MAX_DISTANCE
    ]


def _build_context(matches: List[Dict[str, Any]]) -> str:
    """Build compact LLM context with source filenames(for the  citations)."""
    context_blocks = []
    used_chars = 0

    for index, match in enumerate(matches, start=1):
        source = match.get("source", "unknown source")
        text = str(match.get("text", "")).strip()

        if not text:
            continue

        block = f"[Context {index}]\nSource: {source}\nContent:\n{text}\n"

        if used_chars + len(block) > MAX_CONTEXT_CHARS:
            remaining = MAX_CONTEXT_CHARS - used_chars
            if remaining > 300:
                context_blocks.append(block[:remaining])
            break

        context_blocks.append(block)
        used_chars += len(block)

    return "\n---\n".join(context_blocks)


def _valid_sources(matches: List[Dict[str, Any]]) -> List[str]:
    """Return unique source filenames from retrieved matches."""
    sources = []
    for match in matches:
        source = match.get("source")
        if source and source not in sources:
            sources.append(source)
    return sources


def _answer_has_valid_citation(answer: str, sources: List[str]) -> bool:
    """Require a retrieved filename citation unless the answer is NOT_FOUND."""
    if answer.strip().lower().rstrip(".") == NOT_FOUND:
        return True

    return any(source in answer for source in sources)


def _generate_with_ollama(query: str, context: str) -> str:
    """Generate a grounded answer from retrieved context."""
    user_prompt = f"""
Document context:
{context}

User question:
{query}

Instructions:
- Answer only from the document context.
- Include citation filename(s) for every factual answer.
- If the answer is not present, reply exactly:
  {NOT_FOUND}
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={"temperature": 0, "num_predict": 220},
    )

    return response.get("message", {}).get("content", "").strip() or NOT_FOUND


def generate_answer(query: str) -> Dict[str, Any]:
    """Retrieve relevant chunks, answer with Ollama using citations."""
    query = query.strip()

    if not query:
        return {"answer": "Please enter a question.", "citations": [], "matches": []}

    matches = _filter_relevant_matches(search(query, top_k=TOP_K))

    if not matches:
        return {"answer": NOT_FOUND, "citations": [], "matches": []}

    context = _build_context(matches)

    if not context:
        return {"answer": NOT_FOUND, "citations": [], "matches": matches}

    sources = _valid_sources(matches)

    try:
        answer = _generate_with_ollama(query, context)
    except Exception as exc:
        return {
            "answer": (
                "Local LLM service unavailable. Please make sure Ollama is running "
                f"and the model '{LLM_MODEL}' is installed. "
                f"Run: ollama pull {LLM_MODEL}. "
                f"Technical detail: {exc}"
            ),
            "citations": sources,
            "matches": matches,
        }

    if not _answer_has_valid_citation(answer, sources):
        return {"answer": NOT_FOUND, "citations": [], "matches": matches}

    return {"answer": answer, "citations": sources, "matches": matches}

"""Retrieval over a small document set: load, chunk, index, retrieve.

The default index is TF-IDF (scikit-learn). It needs no API, no GPU and no
model download, so it works on restricted laptops. Its weakness is useful to
teach: it only matches words, so "2FA" will not find a document that only says
"multi-factor". Embedding models fix that; see EmbeddingIndex below.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "data" / "kb"


@dataclass
class Chunk:
    source: str
    text: str
    idx: int


def load_corpus(folder: Path = KB_DIR) -> dict[str, str]:
    return {p.name: p.read_text() for p in sorted(folder.glob("*.md"))}


def chunk_text(text: str, source: str, max_words: int = 80, overlap: int = 20) -> list[Chunk]:
    """Split on paragraphs, then pack paragraphs into windows of about max_words.

    Overlap carries the tail of one chunk into the next so a fact that spans a
    boundary is not lost. Try max_words 30 vs 200 in the lab and compare.
    """
    text = re.sub(r"\n\s*\n+", "\n\n", text.strip())
    first_line = text.splitlines()[0] if text else source
    title = first_line.lstrip("# ").strip()
    tokens = re.findall(r"[^\s]+|\n", text)          # words plus line breaks
    chunks, start, i = [], 0, 0
    while start < len(tokens):
        end, count = start, 0
        while end < len(tokens) and count < max_words:
            count += tokens[end] != "\n"
            end += 1
        piece = " ".join(tokens[start:end]).replace(" \n ", "\n").replace("\n ", "\n").strip()
        if piece:
            # Prefix each chunk with its document title so it keeps context.
            chunks.append(Chunk(source, piece if piece.startswith("#") else f"{title}:\n{piece}", i))
            i += 1
        if end >= len(tokens):
            break
        # step back `overlap` words for the next window
        back, j = 0, end
        while j > start + 1 and back < overlap:
            j -= 1
            back += tokens[j] != "\n"
        start = j
    return chunks


def chunk_corpus(corpus: dict[str, str], max_words: int = 80, overlap: int = 20) -> list[Chunk]:
    out: list[Chunk] = []
    for name, text in corpus.items():
        out.extend(chunk_text(text, name, max_words, overlap))
    return out


class TfidfIndex:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vec.fit_transform([c.text for c in chunks])

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        scores = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
        order = scores.argsort()[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in order]


class EmbeddingIndex:
    """Optional: semantic search with a local embedding model.

    pip install sentence-transformers   (downloads a ~90 MB model on first use)
    """

    def __init__(self, chunks: list[Chunk], model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer  # optional dependency

        self.chunks = chunks
        self.model = SentenceTransformer(model_name)
        self.emb = self.model.encode([c.text for c in chunks], normalize_embeddings=True)

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        q = self.model.encode([query], normalize_embeddings=True)[0]
        scores = self.emb @ q
        order = scores.argsort()[::-1][:k]
        return [(self.chunks[i], float(scores[i])) for i in order]


def format_context(hits: list[tuple[Chunk, float]], min_score: float = 0.05) -> str:
    """Render retrieved chunks with source tags the model can cite."""
    kept = [(c, s) for c, s in hits if s >= min_score]
    if not kept:
        return "No relevant documents found."
    return "\n\n".join(f"[source: {c.source}]\n{c.text}" for c, _ in kept)


_default_index: TfidfIndex | None = None


def default_index() -> TfidfIndex:
    global _default_index
    if _default_index is None:
        _default_index = TfidfIndex(chunk_corpus(load_corpus()))
    return _default_index


def search_kb(query: str, k: int = 3) -> str:
    """Tool function: search the IT knowledge base."""
    return format_context(default_index().search(query, k=int(k)))


def make_kb_tool():
    from agentkit.tools import Tool

    return Tool(
        name="search_kb",
        description=("Search the Brightline IT knowledge base (policies and how-to guides). Use it for "
                     "any 'how do I' or 'am I allowed to' question: passwords and lockouts, MFA and the "
                     "authenticator app on a new or lost phone, VPN, laptops and equipment, software "
                     "installs and approval, data handling and pasting customer records or code into AI "
                     "tools, severity levels and response times, onboarding. Read only. Returns passages "
                     "tagged with [source: file]. Cite the source in your answer."),
        input_schema={"type": "object", "properties": {
            "query": {"type": "string", "description": "A question or keywords"},
            "k": {"type": "integer", "description": "Number of passages, default 3"}},
            "required": ["query"]},
        fn=search_kb)

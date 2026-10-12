"""Session 4 lab: build retrieval step by step and watch where it fails.

Run:
    python labs/s4_grounding/lab_retrieval.py
    python labs/s4_grounding/lab_retrieval.py --chunk 30
    python labs/s4_grounding/lab_retrieval.py --query "how long until a locked account unlocks"
    python labs/s4_grounding/lab_retrieval.py --embeddings     # needs sentence-transformers

What to notice:
  * Chunk size changes what comes back. Too small loses context, too big
    buries the answer in noise.
  * Keyword (TF-IDF) search misses synonyms: "2FA" vs "multi-factor".
    That is a retrieval failure, and the model will answer badly or make
    something up unless you catch it.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.rag import EmbeddingIndex, TfidfIndex, chunk_corpus, load_corpus

QUERIES = [
    "How long until a locked account unlocks?",
    "I got a new phone, how do I get back into my authenticator?",
    "my 2FA codes stopped working",                      # synonym trap for keyword search
    "Can I paste customer records into an AI chatbot?",
    "What is the response time for a team that cannot work?",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", type=int, default=80, help="words per chunk")
    ap.add_argument("--overlap", type=int, default=20)
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--query")
    ap.add_argument("--embeddings", action="store_true")
    args = ap.parse_args()

    corpus = load_corpus()
    chunks = chunk_corpus(corpus, args.chunk, args.overlap)
    print(f"Loaded {len(corpus)} documents -> {len(chunks)} chunks "
          f"({args.chunk} words, {args.overlap} overlap)\n")
    print("Example chunk:\n  " + chunks[3].text[:300].replace("\n", "\n  ") + "\n")

    index = EmbeddingIndex(chunks) if args.embeddings else TfidfIndex(chunks)
    for q in [args.query] if args.query else QUERIES:
        print("=" * 72)
        print("Q:", q)
        for rank, (c, score) in enumerate(index.search(q, k=args.k), 1):
            flag = "  (weak match)" if score < 0.1 else ""
            print(f"  {rank}. score={score:.3f} {c.source}{flag}")
            print("     " + c.text[:160].replace("\n", " ") + "...")
    print("\nTry: --chunk 30 and --chunk 200. Which questions get better or worse?")


if __name__ == "__main__":
    main()

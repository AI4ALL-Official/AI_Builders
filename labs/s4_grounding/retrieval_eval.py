"""Session 4: measure retrieval instead of eyeballing it.

A tiny labeled test set: each question lists the document that should come
back. We report hit@k (did the right document appear in the top k?) for
several chunk sizes. Add questions from your own capstone corpus.

Run: python labs/s4_grounding/retrieval_eval.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.rag import TfidfIndex, chunk_corpus, load_corpus

GOLD = [
    ("How long does an account lockout last?", "password_reset.md"),
    ("Can the help desk email me a new password?", "password_reset.md"),
    ("I lost my phone with the authenticator app on it", "mfa_policy.md"),
    ("my 2FA codes stopped working", "mfa_policy.md"),
    ("Internal sites will not load while connected remotely", "vpn_access.md"),
    ("Contractor needs remote access", "vpn_access.md"),
    ("How fast can remote staff get a loaner laptop?", "laptop_requests.md"),
    ("Do I need approval for a $200 headset?", "laptop_requests.md"),
    ("How long does a new software review take?", "software_install_policy.md"),
    ("Can I get admin rights for a day?", "software_install_policy.md"),
    ("Is it OK to paste source code into an AI tool?", "data_handling_policy.md"),
    ("What is the first response time for P2?", "incident_severity.md"),
    ("Does an executive's ticket get higher priority?", "incident_severity.md"),
    ("When are accounts disabled on someone's last day?", "onboarding_offboarding.md"),
    ("Does an agent that changes records need human approval?", "ai_tool_usage_policy.md"),
]


def hit_at_k(index, k: int) -> tuple[float, list[str]]:
    misses = []
    hits = 0
    for q, gold in GOLD:
        sources = [c.source for c, _ in index.search(q, k=k)]
        if gold in sources:
            hits += 1
        else:
            misses.append(f"{q}  (wanted {gold}, got {sources})")
    return hits / len(GOLD), misses


if __name__ == "__main__":
    corpus = load_corpus()
    print(f"{'chunk words':>12} {'chunks':>7} {'hit@1':>7} {'hit@3':>7}")
    worst_misses = []
    for size in (25, 50, 80, 150, 400):
        idx = TfidfIndex(chunk_corpus(corpus, max_words=size, overlap=min(20, size // 3)))
        h1, _ = hit_at_k(idx, 1)
        h3, misses = hit_at_k(idx, 3)
        print(f"{size:>12} {len(idx.chunks):>7} {h1:>7.0%} {h3:>7.0%}")
        if size == 80:
            worst_misses = misses
    print("\nMisses at hit@3 with 80-word chunks:")
    for m in worst_misses or ["none"]:
        print("  -", m)
    print("\nQuestion for discussion: is a miss here the model's fault or the retriever's?")

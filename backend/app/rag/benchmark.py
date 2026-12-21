import json
import platform
import resource
from statistics import mean
from time import perf_counter

import torch

from app.core.config import settings
from app.rag.answer import get_vectorstore

QUESTIONS = [
    "What did George achieve at Klarna?",
    "What experience does George have with artificial intelligence?",
    "What machine learning models has George developed?",
    "What experience does George have with credit risk?",
    "What did George do at Equifax?",
]


def peak_memory_mb() -> float:
    usage = resource.getrusage(resource.RUSAGE_SELF)

    if platform.system() == "Darwin":
        return usage.ru_maxrss / (1024 * 1024)

    return usage.ru_maxrss / 1024


def run_benchmark() -> None:
    print("===== SYSTEM =====")
    print("Architecture:", platform.machine())
    print("PyTorch:", torch.__version__)
    print("Embedding model:", settings.embedding_model)
    print("Vector database:", settings.chroma_db_dir)
    print("CPU threads:", torch.get_num_threads())

    print("\n===== MODEL LOADING =====")

    start = perf_counter()
    vectorstore = get_vectorstore()
    load_time = perf_counter() - start

    print(f"Initial load: {load_time:.3f} seconds")

    start = perf_counter()
    cached_store = get_vectorstore()
    cached_time = perf_counter() - start

    print(f"Cached lookup: {cached_time:.6f} seconds")
    print("Same object:", vectorstore is cached_store)

    print("\n===== RETRIEVAL =====")

    timings = []

    for question in QUESTIONS:
        start = perf_counter()

        documents = vectorstore.similarity_search(
            question,
            k=3,
        )

        elapsed_ms = (perf_counter() - start) * 1000
        timings.append(elapsed_ms)

        if not documents:
            raise RuntimeError("No documents retrieved")

        sources = [document.metadata.get("source_file", "Unknown") for document in documents]

        print(
            json.dumps(
                {
                    "question": question,
                    "latency_ms": round(elapsed_ms, 2),
                    "sources": sources,
                }
            )
        )

    print("\n===== SUMMARY =====")
    print(f"Average retrieval: {mean(timings):.2f} ms")
    print(f"Maximum retrieval: {max(timings):.2f} ms")
    print(f"Peak process memory: {peak_memory_mb():.2f} MiB")


if __name__ == "__main__":
    run_benchmark()

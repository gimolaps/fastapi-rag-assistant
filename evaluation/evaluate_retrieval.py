import json
import time
from pathlib import Path

import httpx


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset.json"
RESULTS_PATH = BASE_DIR / "results"

API_URL = "http://127.0.0.1:8000"

COLLECTION_NAME = "rag_evaluation"
PROBLEM_TYPE = "it_support"
ACCESS_LEVEL = "public"

TOP_K = 3


def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def search_question(question: str):
    payload = {
        "question": question,
        "problem_type": PROBLEM_TYPE,
        "access_level": ACCESS_LEVEL,
        "collection_name": COLLECTION_NAME,
        "top_k": TOP_K
    }

    start_time = time.perf_counter()

    response = httpx.post(
        f"{API_URL}/chat/search",
        json=payload,
        timeout=120
    )

    latency = time.perf_counter() - start_time

    response.raise_for_status()

    return response.json(), latency


def find_source_rank(results, expected_source):
    for rank, result in enumerate(results, start=1):
        if result["source_file"] == expected_source:
            return rank

    return None


def evaluate_retrieval():
    dataset = load_dataset()

    if not dataset:
        raise ValueError("Evaluation dataset is empty")

    evaluation_results = []

    for item in dataset:
        data, latency = search_question(item["question"])

        results = data["results"]

        rank = find_source_rank(
            results,
            item["expected_source"]
        )

        hit_at_1 = int(rank == 1)

        hit_at_3 = int(
            rank is not None and rank <= 3
        )

        reciprocal_rank = (
            1 / rank if rank is not None else 0
        )

        result = {
            "id": item["id"],
            "question": item["question"],
            "expected_source": item["expected_source"],
            "retrieved_sources": [
                chunk["source_file"]
                for chunk in results
            ],
            "rank": rank,
            "hit_at_1": hit_at_1,
            "hit_at_3": hit_at_3,
            "reciprocal_rank": reciprocal_rank,
            "confidence": data["confidence"],
            "latency_seconds": latency
        }

        evaluation_results.append(result)

        print(
            f"Question {item['id']} | "
            f"Rank: {rank} | "
            f"Hit@1: {hit_at_1} | "
            f"Hit@3: {hit_at_3} | "
            f"Latency: {latency:.3f}s"
        )

    return evaluation_results


def calculate_metrics(results):
    total = len(results)

    return {
        "total_questions": total,

        "hit_rate_at_1": sum(
            item["hit_at_1"] for item in results
        ) / total,

        "hit_rate_at_3": sum(
            item["hit_at_3"] for item in results
        ) / total,

        "mrr_at_3": sum(
            item["reciprocal_rank"] for item in results
        ) / total,

        "average_latency_seconds": sum(
            item["latency_seconds"] for item in results
        ) / total
    }


def save_results(results, metrics):
    RESULTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "collection_name": COLLECTION_NAME,
        "problem_type": PROBLEM_TYPE,
        "access_level": ACCESS_LEVEL,
        "top_k": TOP_K,
        "metrics": metrics,
        "results": results
    }

    output_path = RESULTS_PATH / "retrieval_results.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            output,
            f,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":
    results = evaluate_retrieval()

    metrics = calculate_metrics(results)

    save_results(results, metrics)

    print("\n--- Retrieval Evaluation ---\n")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

import json
import time
from pathlib import Path

import httpx


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset.json"
NEGATIVE_DATASET_PATH = BASE_DIR / "negative_dataset.json"
RESULTS_PATH = BASE_DIR / "results"

API_URL = "http://127.0.0.1:8000"

COLLECTION_NAME = "rag_evaluation"
PROBLEM_TYPE = "it_support"
ACCESS_LEVEL = "public"

TOP_K = 3


def load_dataset(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def ask_rag(client, question):
    payload = {
        "question": question,
        "problem_type": PROBLEM_TYPE,
        "access_level": ACCESS_LEVEL,
        "collection_name": COLLECTION_NAME,
        "top_k": TOP_K
    }

    start_time = time.perf_counter()

    response = client.post(
        f"{API_URL}/chat/ask-rag",
        json=payload
    )

    latency = time.perf_counter() - start_time

    response.raise_for_status()

    return response.json(), latency


def evaluate_answers():
    positive_dataset = load_dataset(DATASET_PATH)
    negative_dataset = load_dataset(NEGATIVE_DATASET_PATH)

    dataset = [
        {**item, "answerable": True}
        for item in positive_dataset
    ] + [
        {**item, "answerable": False}
        for item in negative_dataset
    ]

    results = []

    with httpx.Client(timeout=120) as client:
        for item in dataset:
            data, latency = ask_rag(
                client,
                item["question"]
            )

            retrieved_sources = [
                source["source_file"]
                for source in data["sources"]
            ]

            answered = data["status"] in (
                "answered",
                "answered_with_fallback"
            )

            expected_source = item.get("expected_source")

            source_found = (
                expected_source in retrieved_sources
                if item["answerable"]
                else None
            )

            correct_behavior = (
                answered
                if item["answerable"]
                else data["status"] in (
                    "not_found",
                    "insufficient_context"
                )
            )

            result = {
                "id": item["id"],
                "question": item["question"],
                "answerable": item["answerable"],
                "expected_answer": item.get("expected_answer"),
                "generated_answer": data["answer"],
                "expected_source": expected_source,
                "retrieved_sources": retrieved_sources,
                "source_found": source_found,
                "confidence": data["confidence"],
                "status": data["status"],
                "correct_behavior": correct_behavior,
                "answer_relevance": None,
                "groundedness": None,
                "latency_seconds": latency
            }

            results.append(result)

            print(
                f"Question {item['id']} | "
                f"Status: {data['status']} | "
                f"Correct behavior: {correct_behavior} | "
                f"Latency: {latency:.3f}s"
            )

    return results


def calculate_metrics(results):
    positive = [
        item for item in results
        if item["answerable"]
    ]

    negative = [
        item for item in results
        if not item["answerable"]
    ]

    return {
        "total_questions": len(results),

        "answer_rate": sum(
            item["correct_behavior"]
            for item in positive
        ) / len(positive),

        "source_hit_rate": sum(
            item["source_found"]
            for item in positive
        ) / len(positive),

        "abstention_accuracy": sum(
            item["correct_behavior"]
            for item in negative
        ) / len(negative),

        "correct_behavior_rate": sum(
            item["correct_behavior"]
            for item in results
        ) / len(results),

        "average_latency_seconds": sum(
            item["latency_seconds"]
            for item in results
        ) / len(results)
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

    output_path = RESULTS_PATH / "answer_results.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            output,
            f,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":
    results = evaluate_answers()

    metrics = calculate_metrics(results)

    save_results(results, metrics)

    print("\n--- Answer Evaluation ---\n")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

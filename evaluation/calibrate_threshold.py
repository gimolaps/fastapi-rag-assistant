import json
from pathlib import Path

from src.services.embedding_service import create_embedding
from src.services.vector_store_service import search_chunks


BASE_DIR = Path(__file__).resolve().parent

COLLECTION_NAME = "rag_evaluation"
PROBLEM_TYPE = "it_support"
ACCESS_LEVEL = "public"

THRESHOLDS = [
    0.30,
    0.35,
    0.40,
    0.45,
    0.50,
    0.55,
    0.60
]


def load_dataset(filename):
    with open(
        BASE_DIR / filename,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


def collect_scores():
    positive = load_dataset("dataset.json")
    negative = load_dataset("negative_dataset.json")

    dataset = [
        {**item, "answerable": True}
        for item in positive
    ] + [
        {**item, "answerable": False}
        for item in negative
    ]

    scores = []

    for item in dataset:
        embedding = create_embedding(item["question"])

        results = search_chunks(
            question_embedding=embedding,
            collection_name=COLLECTION_NAME,
            problem_type=PROBLEM_TYPE,
            access_level=ACCESS_LEVEL,
            top_k=3,
            search_mode="strict"
        )

        best_score = (
            float(results[0]["score"])
            if results else None
        )

        result = {
            "id": item["id"],
            "question": item["question"],
            "answerable": item["answerable"],
            "best_score": best_score,
            "best_source": (
                results[0]["source_file"]
                if results else None
            )
        }

        scores.append(result)

        print(
            f"Question {item['id']} | "
            f"Answerable: {item['answerable']} | "
            f"Score: {best_score}"
        )

    return scores


def evaluate_threshold(scores, threshold):
    tp = fp = tn = fn = 0

    for item in scores:
        score = item["best_score"]

        accepted = (
            score is not None
            and score >= threshold
        )

        answerable = item["answerable"]

        if accepted and answerable:
            tp += 1
        elif accepted and not answerable:
            fp += 1
        elif not accepted and answerable:
            fn += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    accuracy = (tp + tn) / len(scores)

    return {
        "threshold": threshold,
        "true_positive": tp,
        "false_positive": fp,
        "true_negative": tn,
        "false_negative": fn,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "accuracy": accuracy
    }


def save_results(scores, metrics):
    results_dir = BASE_DIR / "results"

    results_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "scores": scores,
        "threshold_metrics": metrics
    }

    output_path = results_dir / "threshold_results.json"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            output,
            f,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":
    scores = collect_scores()

    metrics = []

    print("\n--- Threshold Calibration ---\n")

    for threshold in THRESHOLDS:
        result = evaluate_threshold(scores, threshold)

        metrics.append(result)

        print(
            f"Threshold: {threshold:.2f} | "
            f"Precision: {result['precision']:.4f} | "
            f"Recall: {result['recall']:.4f} | "
            f"F1: {result['f1_score']:.4f} | "
            f"Accuracy: {result['accuracy']:.4f} | "
            f"FP: {result['false_positive']} | "
            f"FN: {result['false_negative']}"
        )

    save_results(scores, metrics)

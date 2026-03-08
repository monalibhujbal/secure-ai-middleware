from pathlib import Path

from secure_ai_middleware.ml_classifier import PromptSecurityClassifier


def main() -> None:
    dataset_path = Path("data/prompts_dataset.csv")
    if not dataset_path.exists():
        raise FileNotFoundError(
            "Dataset not found. Run: python scripts/preprocess_jbb_dataset.py"
        )

    clf = PromptSecurityClassifier(auto_train=False)
    metrics = clf.train_and_save()
    print("Model trained.")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print("Classification report:")
    print(metrics["report"])


if __name__ == "__main__":
    main()

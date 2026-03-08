from __future__ import annotations

import csv
import pickle
from pathlib import Path
from typing import Dict, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score


class PromptSecurityClassifier:
    def __init__(
        self,
        model_path: str = "models/prompt_security_model.pkl",
        dataset_path: str = "data/prompts_dataset.csv",
        auto_train: bool = True,
    ) -> None:
        self.model_path = Path(model_path)
        self.dataset_path = Path(dataset_path)
        self.pipeline: Pipeline | None = None

        if self.model_path.exists():
            self.load()
        elif auto_train:
            self.train_and_save()

    def _load_dataset(self) -> Tuple[List[str], List[str]]:
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.dataset_path}")

        prompts: List[str] = []
        labels: List[str] = []
        with self.dataset_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                prompts.append(row["prompt"].strip())
                labels.append(row["label"].strip())
        return prompts, labels

    def train_and_save(self) -> Dict[str, float]:
        prompts, labels = self._load_dataset()

        x_train, x_test, y_train, y_test = train_test_split(
            prompts,
            labels,
            test_size=0.2,
            random_state=42,
            stratify=labels,
        )

        pipeline = Pipeline(
            steps=[
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, min_df=1)),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=42,
                    ),
                ),
            ]
        )
        pipeline.fit(x_train, y_train)

        preds = pipeline.predict(x_test)
        metrics = {
            "accuracy": float(accuracy_score(y_test, preds)),
            "samples": float(len(prompts)),
        }
        metrics["report"] = classification_report(y_test, preds, zero_division=0)

        self.pipeline = pipeline
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        with self.model_path.open("wb") as handle:
            pickle.dump(self.pipeline, handle)

        return metrics

    def load(self) -> None:
        with self.model_path.open("rb") as handle:
            self.pipeline = pickle.load(handle)

    def predict(self, prompt: str) -> Dict[str, object]:
        if self.pipeline is None:
            raise RuntimeError("Model is not loaded. Train or load a model first.")

        proba = self.pipeline.predict_proba([prompt])[0]
        classes = self.pipeline.classes_
        ranking = sorted(zip(classes, proba), key=lambda x: x[1], reverse=True)

        top_label, top_prob = ranking[0]
        top3 = [{"label": c, "probability": float(p)} for c, p in ranking[:3]]
        return {
            "label": str(top_label),
            "confidence": float(top_prob),
            "top3": top3,
        }

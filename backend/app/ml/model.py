from pathlib import Path

import joblib

from app.ml.train_model import MODEL_PATH, train_model


class ResumeLevelClassifier:
    def __init__(self, model_path: Path = MODEL_PATH) -> None:
        self.model_path = model_path
        self._pipeline = None

    def load(self) -> None:
        if not self.model_path.exists():
            train_model(model_path=self.model_path)
        self._pipeline = joblib.load(self.model_path)

    def predict(self, text: str) -> tuple[str, float]:
        if self._pipeline is None:
            self.load()

        prediction = self._pipeline.predict([text])[0]
        if hasattr(self._pipeline, "predict_proba"):
            probabilities = self._pipeline.predict_proba([text])[0]
            confidence = float(max(probabilities))
        else:
            confidence = 0.75
        return str(prediction), round(confidence, 4)


classifier = ResumeLevelClassifier()


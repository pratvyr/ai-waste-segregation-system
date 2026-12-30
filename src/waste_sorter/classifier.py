"""Waste-material classification.

The TensorFlow Lite dependency is imported lazily so the sorting logic and
unit tests can run on any computer without the ML runtime installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import IMAGE_SIZE, LABELS


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")


class TFLiteClassifier:
    """Classify an RGB image array with a TensorFlow Lite model."""

    def __init__(self, model_path: str | Path, labels_path: str | Path) -> None:
        self.model_path = Path(model_path)
        self.labels = [
            line.strip()
            for line in Path(labels_path).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if not self.labels:
            raise ValueError(f"No labels found in {labels_path}")

        try:
            from tflite_runtime.interpreter import Interpreter
        except ImportError:
            try:
                from tensorflow.lite import Interpreter
            except ImportError as exc:
                raise RuntimeError(
                    "Install tflite-runtime (or tensorflow) to run the model"
                ) from exc

        self._interpreter = Interpreter(model_path=str(self.model_path))
        self._interpreter.allocate_tensors()
        self._input = self._interpreter.get_input_details()[0]
        self._output = self._interpreter.get_output_details()[0]

    def predict(self, image_rgb) -> Prediction:
        """Return the most likely label for an HxWx3 RGB image array."""
        import numpy as np

        image = np.asarray(image_rgb)
        if image.ndim != 3 or image.shape[2] != 3:
            raise ValueError("image_rgb must have shape (height, width, 3)")

        # Nearest-neighbour resize keeps this module free of an OpenCV
        # dependency; callers with OpenCV may resize before calling predict().
        height, width = IMAGE_SIZE
        rows = (np.linspace(0, image.shape[0] - 1, height)).astype(int)
        cols = (np.linspace(0, image.shape[1] - 1, width)).astype(int)
        resized = image[rows][:, cols]

        input_data = np.expand_dims(resized.astype(np.float32) / 255.0, axis=0)
        if self._input["dtype"] == np.uint8:
            input_data = np.expand_dims(resized.astype(np.uint8), axis=0)

        self._interpreter.set_tensor(self._input["index"], input_data)
        self._interpreter.invoke()
        scores = self._interpreter.get_tensor(self._output["index"])[0]

        if len(scores) != len(self.labels):
            raise ValueError(
                f"Model returned {len(scores)} scores for {len(self.labels)} labels"
            )

        best = int(np.argmax(scores))
        return Prediction(label=self.labels[best], confidence=float(scores[best]))


def demo_prediction(label: str, confidence: float) -> Prediction:
    """Create a validated prediction for demos and hardware-free testing."""
    normalised = label.strip().lower().replace("-", "_").replace(" ", "_")
    if normalised not in LABELS:
        raise ValueError(
            f"Unknown label {label!r}; choose one of: {', '.join(LABELS)}"
        )
    return Prediction(label=normalised, confidence=confidence)

"""Sorting decisions and communication with the ESP32 controller."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Optional

from .classifier import Prediction
from .config import (
    BIN_ANGLES,
    DEFAULT_CONFIDENCE_THRESHOLD,
    FULL_BIN_THRESHOLD_PERCENT,
)


@dataclass(frozen=True)
class SortingDecision:
    destination: str
    servo_angle: int
    reason: str

    @property
    def serial_command(self) -> str:
        return f"SORT:{self.servo_angle}"


def decide(
    prediction: Prediction,
    *,
    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
    fill_levels_percent: Optional[Mapping[str, float]] = None,
) -> SortingDecision:
    """Choose a bin, or manual review when sorting would be unsafe.

    An item is not sorted automatically when the model is uncertain or when
    its destination bin is already effectively full.
    """
    if prediction.label not in BIN_ANGLES:
        return SortingDecision(
            destination="manual_review",
            servo_angle=BIN_ANGLES["manual_review"],
            reason=f"unknown label {prediction.label!r}",
        )

    if prediction.confidence < confidence_threshold:
        return SortingDecision(
            destination="manual_review",
            servo_angle=BIN_ANGLES["manual_review"],
            reason=(
                f"confidence {prediction.confidence:.1%} is below the "
                f"{confidence_threshold:.0%} threshold"
            ),
        )

    fill_level = (fill_levels_percent or {}).get(prediction.label)
    if fill_level is not None and fill_level >= FULL_BIN_THRESHOLD_PERCENT:
        return SortingDecision(
            destination="manual_review",
            servo_angle=BIN_ANGLES["manual_review"],
            reason=f"{prediction.label} bin is {fill_level:.0f}% full",
        )

    return SortingDecision(
        destination=prediction.label,
        servo_angle=BIN_ANGLES[prediction.label],
        reason="confident prediction and destination bin has space",
    )


class SerialSorter:
    """Send sorting commands to the ESP32 over USB serial."""

    def __init__(self, port: str, baud_rate: int = 115200) -> None:
        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("Install pyserial to talk to the ESP32") from exc

        self._serial = serial.Serial(port, baud_rate, timeout=2)

    def sort(self, decision: SortingDecision) -> str:
        self._serial.write(f"{decision.serial_command}\n".encode("ascii"))
        response = self._serial.readline().decode("utf-8", errors="replace").strip()
        return response

    def close(self) -> None:
        self._serial.close()

    def __enter__(self) -> "SerialSorter":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()

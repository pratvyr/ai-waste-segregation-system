"""Command-line entry point for demos and single-image classification."""

from __future__ import annotations

import argparse
import sys

from .classifier import TFLiteClassifier, demo_prediction
from .config import DEFAULT_CONFIDENCE_THRESHOLD
from .controller import SerialSorter, decide


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Classify a waste item and choose its destination bin."
    )
    parser.add_argument("--demo-label", help="label to use in hardware-free demo mode")
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.93,
        help="demo confidence between 0 and 1 (default: 0.93)",
    )
    parser.add_argument("--image", help="path to an image to classify")
    parser.add_argument("--model", help="path to waste_classifier.tflite")
    parser.add_argument("--labels", help="path to labels.txt")
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_CONFIDENCE_THRESHOLD,
        help="minimum confidence for automatic sorting",
    )
    parser.add_argument(
        "--serial-port",
        help="optional ESP32 serial port, for example /dev/ttyUSB0 or COM3",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.demo_label:
        prediction = demo_prediction(args.demo_label, args.confidence)
    elif args.image and args.model and args.labels:
        try:
            import cv2
        except ImportError:
            print("Install opencv-python to classify image files.", file=sys.stderr)
            return 2

        image_bgr = cv2.imread(args.image)
        if image_bgr is None:
            print(f"Could not read image: {args.image}", file=sys.stderr)
            return 2
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        prediction = TFLiteClassifier(args.model, args.labels).predict(image_rgb)
    else:
        print(
            "Use --demo-label, or provide --image, --model, and --labels together.",
            file=sys.stderr,
        )
        return 2

    decision = decide(prediction, confidence_threshold=args.threshold)

    print(
        f"Prediction: {prediction.label} "
        f"({prediction.confidence:.1%} confidence)"
    )
    if decision.destination == "manual_review":
        print(f"Decision: manual review ({decision.reason})")
    else:
        print(
            f"Decision: sort into {decision.destination} bin "
            f"at {decision.servo_angle} degrees"
        )
    print(f"ESP32 command: {decision.serial_command}")

    if args.serial_port:
        with SerialSorter(args.serial_port) as sorter:
            response = sorter.sort(decision)
        print(f"ESP32 response: {response or '(no response)'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

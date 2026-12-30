import unittest

from waste_sorter.classifier import Prediction
from waste_sorter.controller import decide


class DecideTests(unittest.TestCase):
    def test_confident_prediction_sorts_to_matching_bin(self) -> None:
        decision = decide(Prediction("plastic", 0.93))
        self.assertEqual(decision.destination, "plastic")
        self.assertEqual(decision.servo_angle, 60)
        self.assertEqual(decision.serial_command, "SORT:60")

    def test_low_confidence_goes_to_manual_review(self) -> None:
        decision = decide(Prediction("glass", 0.42))
        self.assertEqual(decision.destination, "manual_review")
        self.assertEqual(decision.servo_angle, 180)

    def test_full_bin_goes_to_manual_review(self) -> None:
        decision = decide(
            Prediction("metal", 0.97),
            fill_levels_percent={"metal": 95},
        )
        self.assertEqual(decision.destination, "manual_review")
        self.assertIn("95% full", decision.reason)

    def test_unknown_label_goes_to_manual_review(self) -> None:
        decision = decide(Prediction("textile", 0.99))
        self.assertEqual(decision.destination, "manual_review")


if __name__ == "__main__":
    unittest.main()

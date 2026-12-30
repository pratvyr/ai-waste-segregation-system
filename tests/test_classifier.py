import unittest

from waste_sorter.classifier import Prediction, demo_prediction


class ClassifierTests(unittest.TestCase):
    def test_demo_prediction_normalises_label(self) -> None:
        prediction = demo_prediction("E-Waste", 0.88)
        self.assertEqual(prediction.label, "e_waste")

    def test_demo_prediction_rejects_unknown_label(self) -> None:
        with self.assertRaises(ValueError):
            demo_prediction("textile", 0.88)

    def test_prediction_rejects_invalid_confidence(self) -> None:
        with self.assertRaises(ValueError):
            Prediction("paper", 1.5)


if __name__ == "__main__":
    unittest.main()

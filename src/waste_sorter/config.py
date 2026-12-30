"""Shared configuration for the waste segregation system."""

LABELS = (
    "organic",
    "paper",
    "plastic",
    "metal",
    "glass",
    "e_waste",
)

BIN_ANGLES = {
    "organic": 0,
    "paper": 30,
    "plastic": 60,
    "metal": 90,
    "glass": 120,
    "e_waste": 150,
    "manual_review": 180,
}

DEFAULT_CONFIDENCE_THRESHOLD = 0.70
FULL_BIN_THRESHOLD_PERCENT = 90.0
IMAGE_SIZE = (224, 224)

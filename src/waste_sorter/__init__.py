"""AI-based waste segregation system."""

from .classifier import Prediction
from .controller import SortingDecision, decide

__all__ = ["Prediction", "SortingDecision", "decide"]

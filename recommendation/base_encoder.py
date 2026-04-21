from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

import numpy as np


class AbstractEncoder(ABC):
    """Contract for all text encoders."""

    @abstractmethod
    def encode(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """Encode texts into fixed-size vectors."""
        raise NotImplementedError

    @abstractmethod
    def get_dimension(self) -> int:
        """Return embedding dimension."""
        raise NotImplementedError

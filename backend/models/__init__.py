"""
__init__.py for models package
This file makes the models directory a Python package
"""

from .plate_detector import PlateDetector
from .ocr_reader import OCRReader

__all__ = ['PlateDetector', 'OCRReader']

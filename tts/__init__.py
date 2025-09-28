"""
TTS Audio Generator Package
"""

__version__ = "1.0.0"
__author__ = "TTS Audio Generator Team"

from .generator import TTSGenerator
from .pipeline import TTSPipeline

__all__ = ["TTSGenerator", "TTSPipeline"]
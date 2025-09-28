"""
TTS Generator - Main API class for text-to-speech synthesis
"""

import logging
from typing import Dict, Any, Optional, Union, List
from pathlib import Path
import json

from .pipeline import TTSPipeline, VoiceProfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TTSGenerator:
    """
    Main TTS Generator class providing a clean API for text-to-speech synthesis
    
    Example usage:
        tts = TTSGenerator()
        tts.speak("Hello world", lang="en", voice="female", out_file="output.wav")
    """
    
    def __init__(
        self,
        default_language: str = "en",
        use_phonemes: bool = False,
        device: Optional[str] = None,
        sample_rate: int = 22050,
        model_cache_dir: str = "./models"
    ):
        """
        Initialize TTS Generator
        
        Args:
            default_language: Default language for synthesis
            use_phonemes: Whether to use phoneme conversion
            device: Device to run models on (cuda/cpu)
            sample_rate: Audio sample rate
            model_cache_dir: Directory to cache downloaded models
        """
        self.default_language = default_language
        self.use_phonemes = use_phonemes
        self.device = device
        self.sample_rate = sample_rate
        self.model_cache_dir = Path(model_cache_dir)
        
        # Cache for pipelines (one per language)
        self._pipelines = {}
        
        logger.info(f"TTS Generator initialized (default_lang: {default_language})")
    
    def _get_pipeline(self, language: str) -> TTSPipeline:
        """Get or create pipeline for specified language"""
        if language not in self._pipelines:
            logger.info(f"Creating new pipeline for language: {language}")
            self._pipelines[language] = TTSPipeline(
                language=language,
                use_phonemes=self.use_phonemes,
                device=self.device,
                sample_rate=self.sample_rate
            )
        return self._pipelines[language]
    
    def speak(
        self,
        text: str,
        lang: Optional[str] = None,
        voice: Union[str, Dict[str, Any]] = "female",
        out_file: Optional[str] = None,
        **voice_params
    ) -> Dict[str, Any]:
        """
        Convert text to speech
        
        Args:
            text: Text to synthesize
            lang: Language code (en, hi, ta, bn). Uses default if None
            voice: Voice preset name or custom voice configuration
            out_file: Output file path (optional)
            **voice_params: Additional voice parameters (pitch, speed, tone, volume)
        
        Returns:
            Dictionary containing synthesis results
        """
        # Use default language if not specified
        if lang is None:
            lang = self.default_language
        
        # Get pipeline for the language
        pipeline = self._get_pipeline(lang)
        
        # Handle voice configuration
        if isinstance(voice, str):
            # Voice preset name
            voice_profile = VoiceProfile(voice, **voice_params)
        elif isinstance(voice, dict):
            # Custom voice configuration
            voice_config = voice.copy()
            voice_config.update(voice_params)
            voice_profile = VoiceProfile(**voice_config)
        else:
            # Fallback to default
            voice_profile = VoiceProfile("female", **voice_params)
        
        # Synthesize speech
        result = pipeline.synthesize(
            text=text,
            voice_profile=voice_profile,
            output_path=out_file
        )
        
        return result
    
    def speak_batch(
        self,
        texts: List[str],
        lang: Optional[str] = None,
        voices: Optional[List[Union[str, Dict[str, Any]]]] = None,
        output_dir: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Convert multiple texts to speech
        
        Args:
            texts: List of texts to synthesize
            lang: Language code. Uses default if None
            voices: List of voice configurations (one per text or single for all)
            output_dir: Directory to save audio files
        
        Returns:
            List of synthesis results
        """
        if lang is None:
            lang = self.default_language
        
        pipeline = self._get_pipeline(lang)
        
        # Handle voice configurations
        if voices is None:
            voices = ["female"] * len(texts)
        elif len(voices) == 1:
            voices = voices * len(texts)
        
        # Convert voice configurations to VoiceProfile objects
        voice_profiles = []
        for voice in voices:
            if isinstance(voice, str):
                voice_profiles.append(VoiceProfile(voice))
            elif isinstance(voice, dict):
                voice_profiles.append(VoiceProfile(**voice))
            else:
                voice_profiles.append(VoiceProfile("female"))
        
        return pipeline.batch_synthesize(texts, voice_profiles, output_dir)
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        # Create a temporary pipeline to get supported languages
        temp_pipeline = self._get_pipeline(self.default_language)
        return temp_pipeline.get_supported_languages()
    
    def get_voice_presets(self) -> List[str]:
        """Get list of available voice presets"""
        return list(VoiceProfile.VOICE_PRESETS.keys())
    
    def get_language_info(self, language: str) -> Dict[str, str]:
        """Get information about a specific language"""
        temp_pipeline = self._get_pipeline(self.default_language)
        supported_langs = temp_pipeline.preprocessor.tokenizer.language_processor.SUPPORTED_LANGUAGES
        return {
            "code": language,
            "name": supported_langs.get(language, "Unknown"),
            "supported": language in supported_langs
        }
    
    def create_custom_voice(
        self,
        name: str,
        pitch: float = 0.0,
        speed: float = 1.0,
        tone: float = 0.0,
        volume: float = 1.0
    ) -> Dict[str, Any]:
        """
        Create a custom voice configuration
        
        Args:
            name: Name for the custom voice
            pitch: Pitch adjustment (-1.0 to 1.0)
            speed: Speed multiplier (0.5 to 2.0)
            tone: Tone adjustment (-1.0 to 1.0)
            volume: Volume multiplier (0.1 to 2.0)
        
        Returns:
            Voice configuration dictionary
        """
        voice_config = {
            "name": name,
            "pitch": max(-1.0, min(1.0, pitch)),
            "speed": max(0.5, min(2.0, speed)),
            "tone": max(-1.0, min(1.0, tone)),
            "volume": max(0.1, min(2.0, volume))
        }
        
        logger.info(f"Created custom voice '{name}': {voice_config}")
        return voice_config
    
    def save_voice_preset(self, voice_config: Dict[str, Any], file_path: str):
        """Save a voice configuration to file"""
        with open(file_path, 'w') as f:
            json.dump(voice_config, f, indent=2)
        logger.info(f"Voice preset saved to {file_path}")
    
    def load_voice_preset(self, file_path: str) -> Dict[str, Any]:
        """Load a voice configuration from file"""
        with open(file_path, 'r') as f:
            voice_config = json.load(f)
        logger.info(f"Voice preset loaded from {file_path}")
        return voice_config
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system and model information"""
        pipeline = self._get_pipeline(self.default_language)
        
        return {
            "version": "1.0.0",
            "default_language": self.default_language,
            "supported_languages": self.get_supported_languages(),
            "voice_presets": self.get_voice_presets(),
            "sample_rate": self.sample_rate,
            "device": self.device,
            "use_phonemes": self.use_phonemes,
            "pipeline_info": pipeline.get_pipeline_info()
        }
    
    def benchmark(self, text: str = "This is a benchmark test.") -> Dict[str, Any]:
        """Run a simple benchmark"""
        from .pipeline import TTSBenchmark
        
        pipeline = self._get_pipeline(self.default_language)
        benchmark = TTSBenchmark(pipeline)
        
        # Test basic synthesis
        basic_result = pipeline.synthesize(text)
        
        # Test different voice presets
        voice_results = benchmark.benchmark_voice_profiles(text)
        
        return {
            "basic_synthesis": {
                "text": text,
                "generation_time": basic_result["timing"]["total"],
                "audio_duration": basic_result["duration"],
                "rtf": basic_result["timing"]["total"] / basic_result["duration"]
            },
            "voice_presets": voice_results,
            "system_info": self.get_system_info()
        }
    
    def cleanup(self):
        """Clean up resources"""
        # Clear pipeline cache
        self._pipelines.clear()
        logger.info("TTS Generator cleaned up")
    
    def __del__(self):
        """Destructor to clean up resources"""
        try:
            self.cleanup()
        except:
            pass  # Ignore errors during cleanup


# Convenience function for quick synthesis
def quick_tts(
    text: str,
    lang: str = "en",
    voice: str = "female",
    output_file: Optional[str] = None
) -> Dict[str, Any]:
    """
    Quick text-to-speech synthesis function
    
    Args:
        text: Text to synthesize
        lang: Language code
        voice: Voice preset
        output_file: Output file path
    
    Returns:
        Synthesis result
    """
    tts = TTSGenerator(default_language=lang)
    return tts.speak(text, lang=lang, voice=voice, out_file=output_file)
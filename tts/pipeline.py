"""
TTS Pipeline Module - Orchestrates the complete text-to-speech process
"""

import torch
import numpy as np
import soundfile as sf
import librosa
from typing import Dict, Any, Optional, Union, List
import logging
from pathlib import Path
import time

from .models import TTSModels
from .preprocessing import TextPreprocessor

logger = logging.getLogger(__name__)


class AudioPostProcessor:
    """Post-process generated audio"""
    
    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
    
    def normalize_audio(self, audio: torch.Tensor) -> torch.Tensor:
        """Normalize audio to prevent clipping"""
        # Convert to numpy for processing
        if isinstance(audio, torch.Tensor):
            audio_np = audio.cpu().numpy()
        else:
            audio_np = audio
        
        # Normalize to [-1, 1] range
        max_val = np.abs(audio_np).max()
        if max_val > 0:
            audio_np = audio_np / max_val * 0.95  # Leave some headroom
        
        return torch.from_numpy(audio_np) if isinstance(audio, torch.Tensor) else audio_np
    
    def apply_fade(self, audio: torch.Tensor, fade_in_ms: int = 50, fade_out_ms: int = 100) -> torch.Tensor:
        """Apply fade in/out to prevent clicks"""
        if isinstance(audio, torch.Tensor):
            audio_np = audio.cpu().numpy()
        else:
            audio_np = audio
        
        fade_in_samples = int(fade_in_ms * self.sample_rate / 1000)
        fade_out_samples = int(fade_out_ms * self.sample_rate / 1000)
        
        # Apply fade in
        if fade_in_samples > 0 and fade_in_samples < len(audio_np):
            fade_in_curve = np.linspace(0, 1, fade_in_samples)
            audio_np[:fade_in_samples] *= fade_in_curve
        
        # Apply fade out
        if fade_out_samples > 0 and fade_out_samples < len(audio_np):
            fade_out_curve = np.linspace(1, 0, fade_out_samples)
            audio_np[-fade_out_samples:] *= fade_out_curve
        
        return torch.from_numpy(audio_np) if isinstance(audio, torch.Tensor) else audio_np
    
    def adjust_volume(self, audio: torch.Tensor, volume: float = 1.0) -> torch.Tensor:
        """Adjust audio volume"""
        return audio * volume
    
    def trim_silence(self, audio: torch.Tensor, threshold: float = 0.01) -> torch.Tensor:
        """Trim silence from beginning and end"""
        if isinstance(audio, torch.Tensor):
            audio_np = audio.cpu().numpy()
        else:
            audio_np = audio
        
        # Find non-silent regions
        non_silent = np.abs(audio_np) > threshold
        if not non_silent.any():
            return audio
        
        start_idx = np.argmax(non_silent)
        end_idx = len(audio_np) - np.argmax(non_silent[::-1]) - 1
        
        trimmed = audio_np[start_idx:end_idx+1]
        return torch.from_numpy(trimmed) if isinstance(audio, torch.Tensor) else trimmed


class VoiceProfile:
    """Represents a voice configuration"""
    
    VOICE_PRESETS = {
        "male": {
            "pitch": -0.2,
            "speed": 1.0,
            "tone": 0.0,
            "volume": 1.0
        },
        "female": {
            "pitch": 0.2,
            "speed": 1.0,
            "tone": 0.1,
            "volume": 1.0
        },
        "child": {
            "pitch": 0.5,
            "speed": 1.1,
            "tone": 0.2,
            "volume": 0.9
        },
        "elderly": {
            "pitch": -0.1,
            "speed": 0.9,
            "tone": -0.1,
            "volume": 0.8
        }
    }
    
    def __init__(self, voice_type: str = "female", **custom_params):
        if voice_type in self.VOICE_PRESETS:
            self.config = self.VOICE_PRESETS[voice_type].copy()
        else:
            self.config = self.VOICE_PRESETS["female"].copy()
        
        # Override with custom parameters
        self.config.update(custom_params)
        
        # Validate parameters
        self.config["pitch"] = max(-1.0, min(1.0, self.config["pitch"]))
        self.config["speed"] = max(0.5, min(2.0, self.config["speed"]))
        self.config["tone"] = max(-1.0, min(1.0, self.config["tone"]))
        self.config["volume"] = max(0.1, min(2.0, self.config["volume"]))
    
    def get_config(self) -> Dict[str, float]:
        """Get voice configuration"""
        return self.config.copy()


class TTSPipeline:
    """Complete TTS pipeline"""
    
    def __init__(
        self, 
        language: str = "en",
        use_phonemes: bool = False,
        device: Optional[str] = None,
        sample_rate: int = 22050
    ):
        self.language = language
        self.use_phonemes = use_phonemes
        self.sample_rate = sample_rate
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        
        logger.info(f"Initializing TTS pipeline for {language}")
        
        # Initialize components
        self.preprocessor = TextPreprocessor(language=language, use_phonemes=use_phonemes)
        self.models = TTSModels(language=language, device=self.device)
        self.audio_processor = AudioPostProcessor(sample_rate=sample_rate)
        
        logger.info("TTS pipeline initialized successfully")
    
    def synthesize(
        self,
        text: str,
        voice_profile: Optional[Union[str, VoiceProfile, Dict[str, Any]]] = None,
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Synthesize speech from text
        
        Args:
            text: Input text to synthesize
            voice_profile: Voice configuration (preset name, VoiceProfile object, or dict)
            output_path: Path to save audio file (optional)
        
        Returns:
            Dictionary containing audio data and metadata
        """
        start_time = time.time()
        
        # Handle voice profile
        if isinstance(voice_profile, str):
            voice_profile = VoiceProfile(voice_profile)
        elif isinstance(voice_profile, dict):
            voice_profile = VoiceProfile(**voice_profile)
        elif voice_profile is None:
            voice_profile = VoiceProfile("female")
        
        voice_config = voice_profile.get_config()
        
        logger.info(f"Synthesizing: '{text[:50]}...' with voice config: {voice_config}")
        
        # Step 1: Preprocess text
        preprocessing_start = time.time()
        preprocessed = self.preprocessor.preprocess(text)
        preprocessing_time = time.time() - preprocessing_start
        
        # Step 2: Generate audio using TTS models
        generation_start = time.time()
        audio_tensor = self.models.generate_audio(
            preprocessed["tokens"].unsqueeze(0),  # Add batch dimension
            voice_config=voice_config
        )
        generation_time = time.time() - generation_start
        
        # Step 3: Post-process audio
        postprocessing_start = time.time()
        
        # Remove batch dimension and convert to CPU
        audio_tensor = audio_tensor.squeeze(0).cpu()
        
        # Apply post-processing
        audio_tensor = self.audio_processor.normalize_audio(audio_tensor)
        audio_tensor = self.audio_processor.apply_fade(audio_tensor)
        audio_tensor = self.audio_processor.adjust_volume(audio_tensor, voice_config["volume"])
        audio_tensor = self.audio_processor.trim_silence(audio_tensor)
        
        postprocessing_time = time.time() - postprocessing_start
        
        # Convert to numpy for saving
        audio_np = audio_tensor.numpy()
        
        # Step 4: Save audio if output path provided
        if output_path:
            self.save_audio(audio_np, output_path)
        
        total_time = time.time() - start_time
        
        # Return results
        result = {
            "audio": audio_np,
            "sample_rate": self.sample_rate,
            "duration": len(audio_np) / self.sample_rate,
            "text": text,
            "processed_text": preprocessed["processed_text"],
            "voice_config": voice_config,
            "language": self.language,
            "timing": {
                "preprocessing": preprocessing_time,
                "generation": generation_time,
                "postprocessing": postprocessing_time,
                "total": total_time
            },
            "output_path": output_path
        }
        
        logger.info(f"Synthesis completed in {total_time:.2f}s (audio duration: {result['duration']:.2f}s)")
        
        return result
    
    def save_audio(self, audio: np.ndarray, output_path: str, format: str = "wav"):
        """Save audio to file"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            sf.write(str(output_path), audio, self.sample_rate, format=format.upper())
            logger.info(f"Audio saved to {output_path}")
        except Exception as e:
            logger.error(f"Failed to save audio to {output_path}: {e}")
            raise
    
    def batch_synthesize(
        self,
        texts: List[str],
        voice_profiles: Optional[List[Union[str, VoiceProfile, Dict[str, Any]]]] = None,
        output_dir: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Synthesize multiple texts
        
        Args:
            texts: List of texts to synthesize
            voice_profiles: List of voice profiles (one per text, or single profile for all)
            output_dir: Directory to save audio files
        
        Returns:
            List of synthesis results
        """
        if voice_profiles is None:
            voice_profiles = [None] * len(texts)
        elif len(voice_profiles) == 1:
            voice_profiles = voice_profiles * len(texts)
        
        results = []
        for i, (text, voice_profile) in enumerate(zip(texts, voice_profiles)):
            output_path = None
            if output_dir:
                output_path = Path(output_dir) / f"synthesis_{i:03d}.wav"
            
            result = self.synthesize(text, voice_profile, str(output_path) if output_path else None)
            results.append(result)
        
        return results
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return list(self.preprocessor.tokenizer.language_processor.SUPPORTED_LANGUAGES.keys())
    
    def get_voice_presets(self) -> List[str]:
        """Get list of available voice presets"""
        return list(VoiceProfile.VOICE_PRESETS.keys())
    
    def get_pipeline_info(self) -> Dict[str, Any]:
        """Get information about the pipeline"""
        return {
            "language": self.language,
            "use_phonemes": self.use_phonemes,
            "sample_rate": self.sample_rate,
            "device": self.device,
            "supported_languages": self.get_supported_languages(),
            "voice_presets": self.get_voice_presets(),
            "models_info": self.models.get_model_info()
        }


class TTSBenchmark:
    """Benchmark TTS pipeline performance"""
    
    def __init__(self, pipeline: TTSPipeline):
        self.pipeline = pipeline
    
    def benchmark_text_lengths(self, max_length: int = 500, step: int = 50) -> Dict[str, List]:
        """Benchmark performance across different text lengths"""
        results = {
            "text_lengths": [],
            "generation_times": [],
            "audio_durations": [],
            "rtf": []  # Real-time factor
        }
        
        for length in range(step, max_length + 1, step):
            test_text = "This is a test sentence. " * (length // 25 + 1)
            test_text = test_text[:length]
            
            result = self.pipeline.synthesize(test_text)
            
            results["text_lengths"].append(length)
            results["generation_times"].append(result["timing"]["total"])
            results["audio_durations"].append(result["duration"])
            results["rtf"].append(result["timing"]["total"] / result["duration"])
        
        return results
    
    def benchmark_voice_profiles(self, text: str = "Hello, this is a test.") -> Dict[str, Dict]:
        """Benchmark different voice profiles"""
        results = {}
        
        for preset in self.pipeline.get_voice_presets():
            result = self.pipeline.synthesize(text, voice_profile=preset)
            results[preset] = {
                "generation_time": result["timing"]["total"],
                "audio_duration": result["duration"],
                "rtf": result["timing"]["total"] / result["duration"]
            }
        
        return results
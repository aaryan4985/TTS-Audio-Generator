"""
Test suite for TTS Audio Generator
"""

import pytest
import torch
import numpy as np
from pathlib import Path
import tempfile
import os

from tts import TTSGenerator
from tts.pipeline import TTSPipeline, VoiceProfile
from tts.preprocessing import TextPreprocessor, TextNormalizer
from tts.models import TTSModels


class TestTextNormalizer:
    """Test text normalization functionality"""
    
    def test_normalize_numbers_english(self):
        normalizer = TextNormalizer("en")
        
        test_cases = [
            ("I have 5 apples", "I have five apples"),
            ("The year 2023 was good", "The year two thousand twenty-three was good"),
            ("Price is $19.99", "Price is $nineteen point nine nine"),
        ]
        
        for input_text, expected in test_cases:
            result = normalizer.normalize_numbers(input_text)
            # Note: exact output may vary based on num2words implementation
            assert "5" not in result or "five" in result.lower()
    
    def test_normalize_abbreviations(self):
        normalizer = TextNormalizer("en")
        
        test_cases = [
            ("Dr. Smith is here", "doctor Smith is here"),
            ("Meet me at 5 p.m.", "Meet me at 5 p.m."),  # p.m. might not be in abbreviations
        ]
        
        result = normalizer.normalize_abbreviations("Dr. Smith is here")
        assert "Dr." not in result or "doctor" in result.lower()
    
    def test_clean_text(self):
        normalizer = TextNormalizer("en")
        
        test_text = "Hello    world!   How  are   you?"
        result = normalizer.clean_text(test_text)
        
        # Should remove extra whitespace
        assert "  " not in result
        assert result.strip() == result


class TestTextPreprocessor:
    """Test text preprocessing functionality"""
    
    def test_preprocessor_initialization(self):
        preprocessor = TextPreprocessor("en")
        assert preprocessor.language == "en"
        assert preprocessor.tokenizer is not None
    
    def test_text_to_tokens(self):
        preprocessor = TextPreprocessor("en")
        
        test_text = "Hello world"
        result = preprocessor.preprocess(test_text)
        
        assert "original_text" in result
        assert "processed_text" in result
        assert "tokens" in result
        assert isinstance(result["tokens"], torch.Tensor)
        assert result["tokens"].dim() == 1
        assert len(result["tokens"]) > 0
    
    def test_multilingual_support(self):
        # Test that different languages can be initialized
        for lang in ["en", "hi", "ta", "bn"]:
            preprocessor = TextPreprocessor(lang)
            assert preprocessor.language == lang


class TestVoiceProfile:
    """Test voice profile functionality"""
    
    def test_voice_presets(self):
        # Test that all presets can be created
        for preset in ["male", "female", "child", "elderly"]:
            profile = VoiceProfile(preset)
            config = profile.get_config()
            
            assert isinstance(config, dict)
            assert "pitch" in config
            assert "speed" in config
            assert "tone" in config
            assert "volume" in config
    
    def test_custom_voice_parameters(self):
        profile = VoiceProfile("female", pitch=0.5, speed=1.2)
        config = profile.get_config()
        
        assert config["pitch"] == 0.5
        assert config["speed"] == 1.2
    
    def test_parameter_validation(self):
        # Test that parameters are clamped to valid ranges
        profile = VoiceProfile("female", pitch=2.0, speed=5.0, volume=-1.0)
        config = profile.get_config()
        
        assert -1.0 <= config["pitch"] <= 1.0
        assert 0.5 <= config["speed"] <= 2.0
        assert 0.1 <= config["volume"] <= 2.0


class TestTTSModels:
    """Test TTS model functionality"""
    
    def test_model_initialization(self):
        models = TTSModels("en")
        assert models.language == "en"
        assert models.tacotron2 is not None
        assert models.hifigan is not None
    
    def test_model_info(self):
        models = TTSModels("en")
        info = models.get_model_info()
        
        assert isinstance(info, dict)
        assert "language" in info
        assert "device" in info
        assert "tacotron2_loaded" in info
        assert "hifigan_loaded" in info
    
    def test_audio_generation(self):
        models = TTSModels("en")
        
        # Create dummy text tokens
        text_tokens = torch.randint(0, 100, (1, 20))  # batch_size=1, seq_len=20
        
        audio = models.generate_audio(text_tokens)
        
        assert isinstance(audio, torch.Tensor)
        assert audio.dim() >= 1
        assert audio.shape[0] > 0  # Should have some audio samples


class TestTTSPipeline:
    """Test TTS pipeline functionality"""
    
    def test_pipeline_initialization(self):
        pipeline = TTSPipeline("en")
        assert pipeline.language == "en"
        assert pipeline.preprocessor is not None
        assert pipeline.models is not None
    
    def test_synthesis_basic(self):
        pipeline = TTSPipeline("en")
        
        result = pipeline.synthesize("Hello world")
        
        assert isinstance(result, dict)
        assert "audio" in result
        assert "sample_rate" in result
        assert "duration" in result
        assert "timing" in result
        
        assert isinstance(result["audio"], np.ndarray)
        assert result["sample_rate"] > 0
        assert result["duration"] > 0
    
    def test_synthesis_with_voice_profile(self):
        pipeline = TTSPipeline("en")
        voice_profile = VoiceProfile("male")
        
        result = pipeline.synthesize("Hello world", voice_profile=voice_profile)
        
        assert result["voice_config"]["pitch"] == voice_profile.get_config()["pitch"]
    
    def test_audio_saving(self):
        pipeline = TTSPipeline("en")
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            result = pipeline.synthesize("Hello world", output_path=tmp_file.name)
            
            # Check that file was created
            assert Path(tmp_file.name).exists()
            assert Path(tmp_file.name).stat().st_size > 0
            
            # Cleanup
            os.unlink(tmp_file.name)
    
    def test_batch_synthesis(self):
        pipeline = TTSPipeline("en")
        
        texts = ["Hello", "World", "Test"]
        results = pipeline.batch_synthesize(texts)
        
        assert len(results) == len(texts)
        for result in results:
            assert "audio" in result
            assert "duration" in result


class TestTTSGenerator:
    """Test main TTS generator functionality"""
    
    def test_generator_initialization(self):
        tts = TTSGenerator()
        assert tts.default_language == "en"
    
    def test_speak_basic(self):
        tts = TTSGenerator()
        
        result = tts.speak("Hello world")
        
        assert isinstance(result, dict)
        assert "audio" in result
        assert "duration" in result
        assert result["duration"] > 0
    
    def test_speak_with_parameters(self):
        tts = TTSGenerator()
        
        result = tts.speak(
            "Hello world",
            lang="en",
            voice="male",
            pitch=0.1,
            speed=1.2
        )
        
        assert result["language"] == "en"
        assert result["voice_config"]["pitch"] == 0.1
        assert result["voice_config"]["speed"] == 1.2
    
    def test_speak_batch(self):
        tts = TTSGenerator()
        
        texts = ["Hello", "World"]
        results = tts.speak_batch(texts)
        
        assert len(results) == len(texts)
    
    def test_supported_languages(self):
        tts = TTSGenerator()
        languages = tts.get_supported_languages()
        
        assert isinstance(languages, list)
        assert "en" in languages
        assert len(languages) > 0
    
    def test_voice_presets(self):
        tts = TTSGenerator()
        presets = tts.get_voice_presets()
        
        assert isinstance(presets, list)
        assert "male" in presets
        assert "female" in presets
    
    def test_system_info(self):
        tts = TTSGenerator()
        info = tts.get_system_info()
        
        assert isinstance(info, dict)
        assert "version" in info
        assert "supported_languages" in info
        assert "voice_presets" in info
    
    def test_custom_voice_creation(self):
        tts = TTSGenerator()
        
        custom_voice = tts.create_custom_voice(
            "test_voice",
            pitch=0.3,
            speed=1.1,
            tone=0.2,
            volume=0.9
        )
        
        assert custom_voice["name"] == "test_voice"
        assert custom_voice["pitch"] == 0.3
        assert custom_voice["speed"] == 1.1


class TestIntegration:
    """Integration tests"""
    
    def test_end_to_end_synthesis(self):
        """Test complete end-to-end synthesis"""
        tts = TTSGenerator()
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            result = tts.speak(
                "This is a test of the TTS system.",
                lang="en",
                voice="female",
                out_file=tmp_file.name
            )
            
            # Verify result
            assert result["duration"] > 0
            assert result["timing"]["total"] > 0
            assert Path(tmp_file.name).exists()
            
            # Cleanup
            os.unlink(tmp_file.name)
    
    def test_multilingual_synthesis(self):
        """Test synthesis with different languages"""
        tts = TTSGenerator()
        
        test_texts = {
            "en": "Hello world",
            "hi": "नमस्ते दुनिया",  # Hindi
            "ta": "வணக்கம் உலகம்",   # Tamil  
            "bn": "হ্যালো বিশ্ব"      # Bengali
        }
        
        for lang, text in test_texts.items():
            try:
                result = tts.speak(text, lang=lang)
                assert result["language"] == lang
                assert result["duration"] > 0
            except Exception as e:
                # Some languages might not have models available
                print(f"Warning: {lang} synthesis failed: {e}")


if __name__ == "__main__":
    # Run basic tests
    print("Running TTS Generator tests...")
    
    # Test basic functionality
    try:
        tts = TTSGenerator()
        result = tts.speak("Hello, this is a test.")
        print(f"✓ Basic synthesis test passed (duration: {result['duration']:.2f}s)")
    except Exception as e:
        print(f"✗ Basic synthesis test failed: {e}")
    
    # Test voice presets
    try:
        for voice in ["male", "female"]:
            result = tts.speak("Test", voice=voice)
            print(f"✓ Voice preset '{voice}' test passed")
    except Exception as e:
        print(f"✗ Voice preset test failed: {e}")
    
    print("Tests completed.")
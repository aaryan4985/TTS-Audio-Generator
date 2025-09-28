"""
Utility functions for TTS Audio Generator
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def load_config(config_path: str = "configs/config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    config_file = Path(config_path)
    
    if not config_file.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_default_config()
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return get_default_config()


def get_default_config() -> Dict[str, Any]:
    """Get default configuration"""
    return {
        "default": {
            "language": "en",
            "use_phonemes": False,
            "sample_rate": 22050,
            "device": "auto"
        },
        "languages": {
            "en": {"sample_rate": 22050},
            "hi": {"sample_rate": 22050},
            "ta": {"sample_rate": 22050},
            "bn": {"sample_rate": 22050}
        },
        "voices": {
            "male": {"pitch": -0.2, "speed": 1.0, "tone": 0.0, "volume": 1.0},
            "female": {"pitch": 0.2, "speed": 1.0, "tone": 0.1, "volume": 1.0}
        },
        "audio": {
            "normalize": True,
            "fade_in_ms": 50,
            "fade_out_ms": 100,
            "trim_silence": True
        }
    }


def setup_logging(level: str = "INFO", log_file: Optional[str] = None):
    """Setup logging configuration"""
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def ensure_directory(path: str) -> Path:
    """Ensure directory exists, create if not"""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_model_cache_dir() -> Path:
    """Get or create model cache directory"""
    cache_dir = Path.home() / ".cache" / "tts_generator"
    return ensure_directory(str(cache_dir))


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable string"""
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"


def estimate_audio_duration(text: str, words_per_minute: int = 150) -> float:
    """Estimate audio duration based on text length"""
    words = len(text.split())
    return (words / words_per_minute) * 60


def validate_language_code(lang: str) -> bool:
    """Validate language code"""
    supported_languages = ["en", "hi", "ta", "bn"]
    return lang in supported_languages


def validate_voice_preset(voice: str) -> bool:
    """Validate voice preset"""
    supported_voices = ["male", "female", "child", "elderly"]
    return voice in supported_voices


def clean_filename(filename: str) -> str:
    """Clean filename for safe file system usage"""
    import re
    # Remove invalid characters
    cleaned = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limit length
    cleaned = cleaned[:255]
    return cleaned


def get_audio_info(audio_file: str) -> Dict[str, Any]:
    """Get information about an audio file"""
    try:
        import soundfile as sf
        
        info = sf.info(audio_file)
        return {
            "duration": info.duration,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "format": info.format,
            "subtype": info.subtype,
            "file_size": Path(audio_file).stat().st_size
        }
    except Exception as e:
        logger.error(f"Failed to get audio info: {e}")
        return {}


def batch_process_directory(
    input_dir: str, 
    output_dir: str, 
    file_extension: str = ".txt"
) -> list:
    """Process all text files in a directory"""
    input_path = Path(input_dir)
    output_path = ensure_directory(output_dir)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    
    text_files = list(input_path.glob(f"*{file_extension}"))
    
    if not text_files:
        logger.warning(f"No {file_extension} files found in {input_dir}")
        return []
    
    file_list = []
    for text_file in text_files:
        try:
            with open(text_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if content:
                output_file = output_path / f"{text_file.stem}.wav"
                file_list.append({
                    "text": content,
                    "input_file": str(text_file),
                    "output_file": str(output_file)
                })
        except Exception as e:
            logger.error(f"Failed to read {text_file}: {e}")
    
    return file_list


def save_synthesis_report(results: list, report_file: str):
    """Save synthesis results to a report file"""
    report = {
        "total_files": len(results),
        "total_duration": sum(r.get("duration", 0) for r in results),
        "total_processing_time": sum(r.get("timing", {}).get("total", 0) for r in results),
        "average_rtf": 0,
        "files": []
    }
    
    if report["total_duration"] > 0:
        report["average_rtf"] = report["total_processing_time"] / report["total_duration"]
    
    for result in results:
        file_info = {
            "text": result.get("text", "")[:100] + "...",
            "duration": result.get("duration", 0),
            "processing_time": result.get("timing", {}).get("total", 0),
            "language": result.get("language", ""),
            "voice_config": result.get("voice_config", {}),
            "output_path": result.get("output_path", "")
        }
        report["files"].append(file_info)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Synthesis report saved to {report_file}")


def convert_audio_format(input_file: str, output_file: str, target_format: str = "wav"):
    """Convert audio file to different format"""
    try:
        import soundfile as sf
        
        data, sample_rate = sf.read(input_file)
        sf.write(output_file, data, sample_rate, format=target_format.upper())
        
        logger.info(f"Converted {input_file} to {output_file} ({target_format})")
        return True
    except Exception as e:
        logger.error(f"Audio conversion failed: {e}")
        return False


class ProgressTracker:
    """Track progress of long-running operations"""
    
    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.current = 0
        self.description = description
        
    def update(self, increment: int = 1):
        """Update progress"""
        self.current += increment
        percentage = (self.current / self.total) * 100
        print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%)", end="", flush=True)
        
        if self.current >= self.total:
            print("")  # New line when complete
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.current < self.total:
            print("")  # Ensure new line if not completed


def check_dependencies():
    """Check if required dependencies are available"""
    missing_deps = []
    
    try:
        import torch
    except ImportError:
        missing_deps.append("torch")
    
    try:
        import soundfile
    except ImportError:
        missing_deps.append("soundfile")
    
    try:
        import librosa
    except ImportError:
        missing_deps.append("librosa")
    
    try:
        import fastapi
    except ImportError:
        missing_deps.append("fastapi")
    
    if missing_deps:
        logger.error(f"Missing dependencies: {', '.join(missing_deps)}")
        return False
    
    return True


def get_system_resources():
    """Get system resource information"""
    import psutil
    import torch
    
    return {
        "cpu_count": psutil.cpu_count(),
        "memory_total": psutil.virtual_memory().total,
        "memory_available": psutil.virtual_memory().available,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        "cuda_memory": torch.cuda.get_device_properties(0).total_memory if torch.cuda.is_available() else 0
    }
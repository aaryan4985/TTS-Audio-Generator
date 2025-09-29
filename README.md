# TTS Audio Generator

[![Quick CI Check](https://github.com/aaryan4985/TTS-Audio-Generator/workflows/Quick%20CI%20Check/badge.svg)](https://github.com/aaryan4985/TTS-Audio-Generator/actions/workflows/quick-ci.yml)
[![TTS Audio Generator CI](https://github.com/aaryan4985/TTS-Audio-Generator/workflows/TTS%20Audio%20Generator%20CI/badge.svg)](https://github.com/aaryan4985/TTS-Audio-Generator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A production-ready Text-to-Speech (TTS) system with multi-language support, voice customization, and both CLI and API interfaces.

## Features

- 🎯 **Multi-Model Support**: Tacotron2 for mel-spectrogram generation + HiFi-GAN for high-quality audio synthesis
- 🌍 **Multi-Language**: Support for English, Hindi, Tamil, and Bengali
- 🎤 **Voice Customization**: Multiple voice presets (male, female, child, elderly) with pitch, speed, tone, and volume controls
- 📝 **Advanced Text Processing**: Number normalization, date conversion, abbreviation expansion, and phoneme support
- 🖥️ **CLI Interface**: Easy-to-use command-line tool
- 🌐 **REST API**: FastAPI-powered web service for integration
- ⚡ **Production Ready**: Modular architecture, comprehensive error handling, and performance optimizations

## Installation

1. Clone the repository:

```bash
git clone https://github.com/your-username/TTS-Audio-Generator.git
cd TTS-Audio-Generator
```

2. Install dependencies:

```bash
# Full installation (recommended)
pip install -r requirements.txt

# Development installation
pip install -r requirements-dev.txt

# Minimal installation (CI/testing)
pip install -r requirements-ci.txt
```

3. Install additional system dependencies:

```bash
# For phonemizer (optional but recommended)
# Ubuntu/Debian:
sudo apt-get install espeak espeak-data libespeak1 libespeak-dev

# macOS:
brew install espeak

# Windows: Download and install eSpeak from http://espeak.sourceforge.net/
```

## Quick Start

### Python API

```python
from tts import TTSGenerator

# Initialize TTS generator
tts = TTSGenerator()

# Basic synthesis
result = tts.speak("Hello world!", voice="female", out_file="output.wav")

# Multi-language synthesis
tts.speak("नमस्ते दुनिया!", lang="hi", voice="male", out_file="hindi.wav")

# Custom voice parameters
tts.speak(
    "Custom voice test",
    voice="female",
    pitch=0.2,      # Higher pitch
    speed=1.2,      # Faster speech
    tone=0.1,       # Brighter tone
    volume=0.9,     # Slightly quieter
    out_file="custom.wav"
)
```

### Command Line Interface

```bash
# Basic usage
python main.py speak --text "Hello world" --out output.wav

# Multi-language
python main.py speak --text "नमस्ते" --lang hi --voice male --out hindi.wav

# Custom parameters
python main.py speak \\
    --text "Custom speech" \\
    --voice female \\
    --pitch 0.2 \\
    --speed 1.1 \\
    --out custom.wav

# Batch processing from file
python main.py batch -i texts.txt -o output_dir --lang en --voice female

# Show system information
python main.py info

# Run benchmark
python main.py benchmark
```

### REST API Server

```bash
# Start the server
python main.py server --host 0.0.0.0 --port 8000

# Or with auto-reload for development
python main.py server --reload
```

#### API Usage Examples

```bash
# Synthesize speech (returns audio file)
curl -X POST "http://localhost:8000/speak" \\
     -H "Content-Type: application/json" \\
     -d '{
       "text": "Hello world",
       "language": "en",
       "voice": "female",
       "pitch": 0.1,
       "speed": 1.0
     }' \\
     --output speech.wav

# Get synthesis info without audio
curl -X POST "http://localhost:8000/speak/info" \\
     -H "Content-Type: application/json" \\
     -d '{
       "text": "Hello world",
       "language": "en",
       "voice": "male"
     }'

# Get system information
curl "http://localhost:8000/info"
```

## Configuration

### Supported Languages

| Code | Language | Script     |
| ---- | -------- | ---------- |
| `en` | English  | Latin      |
| `hi` | Hindi    | Devanagari |
| `ta` | Tamil    | Tamil      |
| `bn` | Bengali  | Bengali    |

### Voice Presets

| Preset    | Description           | Default Parameters      |
| --------- | --------------------- | ----------------------- |
| `female`  | Standard female voice | pitch: 0.2, speed: 1.0  |
| `male`    | Standard male voice   | pitch: -0.2, speed: 1.0 |
| `child`   | Child-like voice      | pitch: 0.5, speed: 1.1  |
| `elderly` | Elderly voice         | pitch: -0.1, speed: 0.9 |

### Voice Parameters

- **pitch**: Pitch adjustment (-1.0 to 1.0)
- **speed**: Speed multiplier (0.5 to 2.0)
- **tone**: Tone adjustment (-1.0 to 1.0)
- **volume**: Volume multiplier (0.1 to 2.0)

## Project Structure

```
TTS-Audio-Generator/
├── tts/                    # Main TTS package
│   ├── __init__.py        # Package initialization
│   ├── models.py          # Tacotron2 & HiFi-GAN wrappers
│   ├── preprocessing.py   # Text preprocessing & normalization
│   ├── pipeline.py        # TTS pipeline orchestration
│   └── generator.py       # Main TTS generator class
├── configs/               # Configuration files
│   └── config.yaml       # Main configuration
├── models/               # Model cache directory
├── tests/               # Test suite
│   └── test_tts.py     # Comprehensive tests
├── main.py             # CLI and API entry point
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Advanced Usage

### Custom Voice Creation

```python
from tts import TTSGenerator

tts = TTSGenerator()

# Create custom voice configuration
custom_voice = tts.create_custom_voice(
    name="robot_voice",
    pitch=-0.3,
    speed=0.8,
    tone=-0.2,
    volume=1.2
)

# Use custom voice
result = tts.speak("I am a robot", voice=custom_voice, out_file="robot.wav")

# Save/load voice presets
tts.save_voice_preset(custom_voice, "robot_voice.json")
loaded_voice = tts.load_voice_preset("robot_voice.json")
```

### Batch Processing

```python
from tts import TTSGenerator

tts = TTSGenerator()

# Process multiple texts
texts = [
    "First sentence to synthesize.",
    "Second sentence with different voice.",
    "Third sentence for testing."
]

voices = ["female", "male", "child"]  # Different voice for each

results = tts.speak_batch(
    texts=texts,
    voices=voices,
    output_dir="batch_output"
)

for i, result in enumerate(results):
    print(f"Text {i+1}: {result['duration']:.2f}s audio generated")
```

### Phoneme Processing

```python
from tts import TTSGenerator

# Enable phoneme processing for better pronunciation
tts = TTSGenerator(use_phonemes=True)

result = tts.speak(
    "The word 'epitome' is pronounced differently than it's spelled.",
    voice="female",
    out_file="phonemes.wav"
)
```

## API Reference

### TTSGenerator Class

```python
class TTSGenerator:
    def __init__(
        self,
        default_language: str = "en",
        use_phonemes: bool = False,
        device: Optional[str] = None,
        sample_rate: int = 22050
    )

    def speak(
        self,
        text: str,
        lang: Optional[str] = None,
        voice: Union[str, Dict] = "female",
        out_file: Optional[str] = None,
        **voice_params
    ) -> Dict[str, Any]

    def speak_batch(
        self,
        texts: List[str],
        lang: Optional[str] = None,
        voices: Optional[List] = None,
        output_dir: Optional[str] = None
    ) -> List[Dict[str, Any]]
```

### REST API Endpoints

- `GET /`: Root endpoint with API information
- `GET /info`: System information and capabilities
- `POST /speak`: Synthesize speech and return audio file
- `POST /speak/info`: Get synthesis metadata without audio

## Performance

### Benchmarks

On a typical CPU (Intel i7-8700K):

- English synthesis: ~0.1-0.3x real-time factor
- Model loading: ~2-5 seconds (first time)
- Memory usage: ~1-2GB for loaded models

On GPU (NVIDIA GTX 1080):

- English synthesis: ~0.05-0.15x real-time factor
- Significant speedup for batch processing

### Optimization Tips

1. **GPU Usage**: Set `device="cuda"` for GPU acceleration
2. **Model Caching**: Models are cached after first load
3. **Batch Processing**: Use `speak_batch()` for multiple texts
4. **Phoneme Processing**: Disable if not needed for speed

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`

2. **Model Loading Issues**:

   - Check internet connection for model downloads
   - Verify sufficient disk space in `./models/` directory

3. **Audio Issues**:

   - Install system audio libraries: `sudo apt-get install libsndfile1`
   - For Windows: Install Microsoft Visual C++ Redistributable

4. **Phonemizer Issues**:

   - Install eSpeak: See installation section
   - Disable phonemes: `use_phonemes=False`

5. **Memory Issues**:
   - Use CPU instead of GPU: `device="cpu"`
   - Process shorter texts or use batch processing

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from tts import TTSGenerator
tts = TTSGenerator()
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest

# Run tests
python -m pytest tests/ -v

# Run specific test file
python tests/test_tts.py
```

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and add tests
4. Run tests: `pytest tests/`
5. Submit a pull request

### Adding New Languages

1. Add language configuration in `configs/config.yaml`
2. Update `SUPPORTED_LANGUAGES` in `preprocessing.py`
3. Add character mappings in `TextTokenizer._build_character_mapping()`
4. Train or obtain Tacotron2 and HiFi-GAN models for the language
5. Update model URLs in configuration

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Tacotron2](https://github.com/NVIDIA/tacotron2) for mel-spectrogram generation
- [HiFi-GAN](https://github.com/jik876/hifi-gan) for high-quality audio synthesis
- [FastAPI](https://fastapi.tiangolo.com/) for the REST API framework
- [PyTorch](https://pytorch.org/) for deep learning framework

## Citation

If you use this project in your research, please cite:

```bibtex
@software{tts_audio_generator,
  title={TTS Audio Generator: Multi-language Text-to-Speech System},
  author={Your Name},
  year={2023},
  url={https://github.com/your-username/TTS-Audio-Generator}
}
```

---

For questions, issues, or contributions, please visit our [GitHub repository](https://github.com/your-username/TTS-Audio-Generator).

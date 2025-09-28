# Quick Start Guide

This guide will help you get the TTS Audio Generator up and running quickly.

## 🚀 Quick Installation

```bash
# Clone the repository
git clone https://github.com/your-username/TTS-Audio-Generator.git
cd TTS-Audio-Generator

# Create virtual environment (recommended)
python -m venv tts_env
source tts_env/bin/activate  # On Windows: tts_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python main.py info
```

## 🎤 First Synthesis

```bash
# Generate your first speech
python main.py speak --text "Hello, welcome to TTS Audio Generator!" --out hello.wav

# Try different voices
python main.py speak --text "This is a male voice" --voice male --out male_hello.wav
python main.py speak --text "This is a female voice" --voice female --out female_hello.wav
```

## 🌍 Multi-Language Examples

```bash
# English
python main.py speak --text "Hello world" --lang en --out en_hello.wav

# Hindi (if you have Hindi text)
python main.py speak --text "नमस्ते दुनिया" --lang hi --out hi_hello.wav

# Tamil (if you have Tamil text)  
python main.py speak --text "வணக்கம் உலகம்" --lang ta --out ta_hello.wav

# Bengali (if you have Bengali text)
python main.py speak --text "হ্যালো বিশ্ব" --lang bn --out bn_hello.wav
```

## ⚙️ Voice Customization

```bash
# Higher pitch, faster speed
python main.py speak --text "Custom voice parameters" --pitch 0.3 --speed 1.2 --out custom.wav

# Lower pitch, slower speed, different tone
python main.py speak --text "Deep slow voice" --pitch -0.3 --speed 0.8 --tone -0.2 --out deep.wav
```

## 📚 Batch Processing

```bash
# Create a text file with multiple lines
echo -e "First sentence to synthesize.\nSecond sentence with different content.\nThird sentence for testing." > batch_texts.txt

# Process all lines
python main.py batch -i batch_texts.txt -o batch_output --voice female
```

## 🌐 API Server

```bash
# Start the API server
python main.py server --port 8000

# In another terminal, test the API
curl -X POST "http://localhost:8000/speak" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello from API", "language": "en", "voice": "female"}' \
     --output api_speech.wav
```

## 🐍 Python API

```python
from tts import TTSGenerator

# Initialize
tts = TTSGenerator()

# Basic synthesis
result = tts.speak("Hello from Python API!", out_file="python_hello.wav")
print(f"Generated {result['duration']:.2f}s of audio")

# Custom voice
result = tts.speak(
    "Custom parameters from Python",
    voice="male",
    pitch=-0.1,
    speed=1.1,
    out_file="python_custom.wav"
)
```

## 🎯 Demo Script

```bash
# Run the comprehensive demo
python demo.py

# This will showcase:
# - Basic synthesis
# - All voice presets  
# - Multi-language support
# - Custom voice parameters
# - Batch processing
# - Performance benchmarks
```

## ⚡ Performance Testing

```bash
# Run benchmarks
python main.py benchmark

# Check system info
python main.py info
```

## 🔧 Troubleshooting

### Common Issues:

1. **Import errors**: Make sure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Phonemizer issues**: Install system dependencies
   ```bash
   # Ubuntu/Debian
   sudo apt-get install espeak espeak-data libespeak1 libespeak-dev
   
   # macOS
   brew install espeak
   
   # Windows: Download from http://espeak.sourceforge.net/
   ```

3. **CUDA issues**: For GPU acceleration
   ```bash
   # Check CUDA availability
   python -c "import torch; print(torch.cuda.is_available())"
   ```

4. **Audio issues**: Install system audio libraries
   ```bash
   # Ubuntu/Debian
   sudo apt-get install libsndfile1
   
   # macOS
   brew install libsndfile
   ```

### Getting Help:

- 📖 Read the [full README](README.md)
- 🐛 Report bugs in [Issues](https://github.com/your-username/TTS-Audio-Generator/issues)
- 💬 Ask questions in [Discussions](https://github.com/your-username/TTS-Audio-Generator/discussions)
- 🤝 Contribute following [Contributing Guide](CONTRIBUTING.md)

## 📱 Next Steps

1. **Explore the code**: Check out the modular architecture in the `tts/` directory
2. **Train models**: Add support for new languages by training custom models
3. **Extend functionality**: Add new voice effects, audio formats, or processing features
4. **Deploy**: Set up the API server in production with proper authentication
5. **Contribute**: Help improve the project by contributing code, documentation, or models

---

**Happy synthesizing! 🎤✨**
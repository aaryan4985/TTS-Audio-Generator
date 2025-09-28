# Contributing to TTS Audio Generator

Thank you for your interest in contributing to the TTS Audio Generator! This document provides guidelines for contributing to the project.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/TTS-Audio-Generator.git
   cd TTS-Audio-Generator
   ```
3. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e .  # Install in development mode
   ```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/issue-description
```

### 2. Make Your Changes

- Follow the existing code style and conventions
- Add tests for new functionality
- Update documentation as needed
- Ensure your code passes all tests

### 3. Test Your Changes

```bash
# Run the test suite
python -m pytest tests/ -v

# Run specific tests
python tests/test_tts.py

# Check code style
black tts/ tests/ main.py
flake8 tts/ tests/ main.py
isort tts/ tests/ main.py
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "feat: add new voice customization feature"
```

**Commit Message Format:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (no functional changes)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

### 5. Push and Create a Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub with:
- Clear title and description
- Reference any related issues
- Include screenshots/examples if relevant

## Types of Contributions

### 🐛 Bug Reports

When filing a bug report, please include:
- Python version and OS
- Steps to reproduce the issue
- Expected vs actual behavior
- Error messages or logs
- Minimal code example

### 💡 Feature Requests

For feature requests, please provide:
- Clear description of the feature
- Use case and motivation
- Proposed implementation (if any)
- Consideration of alternatives

### 🔧 Code Contributions

We welcome contributions in these areas:

#### High Priority
- New language support (models and preprocessing)
- Performance optimizations
- Better error handling and logging
- Additional voice customization features

#### Medium Priority
- New audio formats support
- Enhanced text preprocessing
- API improvements
- Documentation improvements

#### Low Priority
- Code style improvements
- Additional tests
- Refactoring for better maintainability

### 📚 Documentation

Help improve our documentation:
- Fix typos and grammar
- Add examples and tutorials
- Improve API documentation
- Create guides for specific use cases

## Code Style Guidelines

### Python Code Style

We follow [PEP 8](https://pep8.org/) with these tools:
- **Black** for code formatting
- **isort** for import sorting  
- **flake8** for linting

### Code Structure

```python
"""
Module docstring explaining the purpose.
"""

import standard_library
import third_party_library

from local_module import LocalClass

# Constants
CONSTANT_VALUE = "value"

class ExampleClass:
    """Class docstring."""
    
    def __init__(self, param: str):
        """Initialize with parameter."""
        self.param = param
    
    def method_name(self, arg: int) -> str:
        """
        Method docstring.
        
        Args:
            arg: Description of argument
            
        Returns:
            Description of return value
        """
        return f"{self.param}_{arg}"
```

### Documentation Style

Use Google-style docstrings:

```python
def synthesize_speech(text: str, language: str = "en") -> Dict[str, Any]:
    """
    Synthesize speech from text.
    
    Args:
        text: Input text to synthesize
        language: Language code (default: "en")
        
    Returns:
        Dictionary containing audio data and metadata
        
    Raises:
        ValueError: If language is not supported
        RuntimeError: If synthesis fails
        
    Example:
        >>> result = synthesize_speech("Hello world", "en")
        >>> audio_data = result["audio"]
    """
```

## Testing Guidelines

### Writing Tests

- Write tests for all new functionality
- Use descriptive test names
- Include both positive and negative test cases
- Test edge cases and error conditions

```python
def test_voice_profile_creation():
    """Test that voice profiles are created correctly."""
    profile = VoiceProfile("female", pitch=0.2)
    config = profile.get_config()
    
    assert config["pitch"] == 0.2
    assert "speed" in config
    assert "tone" in config

def test_invalid_language_raises_error():
    """Test that invalid language raises ValueError."""
    with pytest.raises(ValueError, match="Unsupported language"):
        TTSGenerator(default_language="invalid")
```

### Test Categories

1. **Unit Tests**: Test individual functions/classes
2. **Integration Tests**: Test component interactions  
3. **End-to-End Tests**: Test complete workflows
4. **Performance Tests**: Test speed and memory usage

## Adding New Languages

To add support for a new language:

1. **Update Configuration**:
   ```yaml
   # configs/config.yaml
   languages:
     new_lang:
       models:
         tacotron2: "tacotron2_new_lang"
         vocoder: "hifigan_new_lang"
       sample_rate: 22050
   ```

2. **Add Language Mapping**:
   ```python
   # tts/preprocessing.py
   SUPPORTED_LANGUAGES = {
       # ... existing languages
       "new_lang": "New Language Name"
   }
   ```

3. **Add Character Support**:
   ```python
   # tts/preprocessing.py - TextTokenizer._build_character_mapping()
   if self.language == "new_lang":
       # Add language-specific characters
       new_lang_chars = [chr(i) for i in range(start, end)]
       chars.extend(new_lang_chars)
   ```

4. **Train or Obtain Models**:
   - Train Tacotron2 model for the language
   - Train HiFi-GAN vocoder
   - Add model URLs to configuration

5. **Add Tests**:
   ```python
   def test_new_language_synthesis():
       tts = TTSGenerator()
       result = tts.speak("Test text", lang="new_lang")
       assert result["language"] == "new_lang"
   ```

## Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Creating a Release

1. Update version in `setup.py` and `tts/__init__.py`
2. Update `CHANGELOG.md` with release notes
3. Create and push a git tag:
   ```bash
   git tag -a v1.1.0 -m "Release version 1.1.0"
   git push origin v1.1.0
   ```

## Getting Help

- **Issues**: Create a GitHub issue for bugs or questions
- **Discussions**: Use GitHub Discussions for general questions
- **Email**: Contact maintainers for security issues

## Recognition

Contributors will be recognized in:
- `README.md` contributors section
- Release notes for significant contributions
- `AUTHORS.md` file (for major contributors)

## Resources

- [Python Style Guide](https://pep8.org/)
- [Git Best Practices](https://git-scm.com/book)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

Thank you for contributing to TTS Audio Generator! 🎤✨
"""
Setup script for TTS Audio Generator
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    with open(requirements_file, "r", encoding="utf-8") as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="tts-audio-generator",
    version="1.0.0",
    author="TTS Audio Generator Team",
    author_email="your.email@example.com",
    description="A production-ready Text-to-Speech system with multi-language support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/TTS-Audio-Generator",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.2.4",
            "black>=21.7.0",
            "flake8>=3.9.2",
            "isort>=5.9.3",
            "mypy>=0.910",
        ],
        "api": [
            "fastapi>=0.68.0",
            "uvicorn[standard]>=0.15.0",
        ],
        "phonemes": [
            "phonemizer>=3.2.1",
        ],
    },
    entry_points={
        "console_scripts": [
            "tts-generator=main:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["configs/*.yaml", "*.txt", "*.md"],
    },
    keywords=[
        "text-to-speech",
        "tts",
        "speech-synthesis",
        "tacotron2",
        "hifi-gan",
        "multi-language",
        "voice-synthesis",
        "neural-tts",
        "deep-learning",
        "pytorch",
    ],
    project_urls={
        "Bug Reports": "https://github.com/your-username/TTS-Audio-Generator/issues",
        "Source": "https://github.com/your-username/TTS-Audio-Generator",
        "Documentation": "https://github.com/your-username/TTS-Audio-Generator#readme",
    },
)
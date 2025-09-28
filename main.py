"""
TTS Audio Generator - Main entry point
Provides both CLI and FastAPI server functionality
"""

import argparse
import sys
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

import click
import uvicorn
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import io

from tts import TTSGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global TTS generator instance for API
tts_generator = None


# Pydantic models for API
class TTSRequest(BaseModel):
    text: str = Field(..., description="Text to synthesize", max_length=1000)
    language: Optional[str] = Field("en", description="Language code (en, hi, ta, bn)")
    voice: Optional[str] = Field("female", description="Voice preset (male, female, child, elderly)")
    pitch: Optional[float] = Field(0.0, description="Pitch adjustment (-1.0 to 1.0)", ge=-1.0, le=1.0)
    speed: Optional[float] = Field(1.0, description="Speed multiplier (0.5 to 2.0)", ge=0.5, le=2.0)
    tone: Optional[float] = Field(0.0, description="Tone adjustment (-1.0 to 1.0)", ge=-1.0, le=1.0)
    volume: Optional[float] = Field(1.0, description="Volume multiplier (0.1 to 2.0)", ge=0.1, le=2.0)


class TTSResponse(BaseModel):
    success: bool
    message: str
    audio_duration: Optional[float] = None
    processing_time: Optional[float] = None
    language: Optional[str] = None
    voice_config: Optional[Dict[str, Any]] = None


# FastAPI app
app = FastAPI(
    title="TTS Audio Generator API",
    description="Text-to-Speech API with multi-language support and voice customization",
    version="1.0.0"
)


@click.group()
def cli():
    """TTS Audio Generator - Convert text to speech with multi-language support"""
    pass


@cli.command()
@click.option('--text', '-t', required=True, help='Text to synthesize')
@click.option('--lang', '-l', default='en', help='Language code (en, hi, ta, bn)')
@click.option('--voice', '-v', default='female', help='Voice preset (male, female, child, elderly)')
@click.option('--out', '-o', help='Output audio file path')
@click.option('--pitch', default=0.0, type=float, help='Pitch adjustment (-1.0 to 1.0)')
@click.option('--speed', default=1.0, type=float, help='Speed multiplier (0.5 to 2.0)')
@click.option('--tone', default=0.0, type=float, help='Tone adjustment (-1.0 to 1.0)')
@click.option('--volume', default=1.0, type=float, help='Volume multiplier (0.1 to 2.0)')
@click.option('--phonemes', is_flag=True, help='Use phoneme conversion')
@click.option('--device', help='Device to use (cuda/cpu)')
def speak(text, lang, voice, out, pitch, speed, tone, volume, phonemes, device):
    """Convert text to speech"""
    try:
        # Initialize TTS generator
        tts = TTSGenerator(
            default_language=lang,
            use_phonemes=phonemes,
            device=device
        )
        
        # Synthesize speech
        click.echo(f"Synthesizing: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        click.echo(f"Language: {lang}, Voice: {voice}")
        
        result = tts.speak(
            text=text,
            lang=lang,
            voice=voice,
            out_file=out,
            pitch=pitch,
            speed=speed,
            tone=tone,
            volume=volume
        )
        
        # Display results
        click.echo(f"✓ Synthesis completed in {result['timing']['total']:.2f}s")
        click.echo(f"  Audio duration: {result['duration']:.2f}s")
        click.echo(f"  Real-time factor: {result['timing']['total'] / result['duration']:.2f}x")
        
        if out:
            click.echo(f"  Audio saved to: {out}")
        else:
            click.echo("  Audio generated (not saved)")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--input-file', '-i', required=True, help='Input text file')
@click.option('--output-dir', '-o', required=True, help='Output directory for audio files')
@click.option('--lang', '-l', default='en', help='Language code')
@click.option('--voice', '-v', default='female', help='Voice preset')
@click.option('--format', default='wav', help='Audio format (wav, mp3)')
def batch(input_file, output_dir, lang, voice, format):
    """Process multiple texts from a file"""
    try:
        # Read input file
        input_path = Path(input_file)
        if not input_path.exists():
            click.echo(f"✗ Input file not found: {input_file}", err=True)
            sys.exit(1)
        
        with open(input_path, 'r', encoding='utf-8') as f:
            texts = [line.strip() for line in f if line.strip()]
        
        if not texts:
            click.echo("✗ No text found in input file", err=True)
            sys.exit(1)
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize TTS generator
        tts = TTSGenerator(default_language=lang)
        
        click.echo(f"Processing {len(texts)} texts...")
        
        # Process batch
        results = tts.speak_batch(
            texts=texts,
            lang=lang,
            voices=[voice],
            output_dir=str(output_path)
        )
        
        # Display results
        total_time = sum(r['timing']['total'] for r in results)
        total_duration = sum(r['duration'] for r in results)
        
        click.echo(f"✓ Batch processing completed")
        click.echo(f"  Processed: {len(results)} files")
        click.echo(f"  Total processing time: {total_time:.2f}s")
        click.echo(f"  Total audio duration: {total_duration:.2f}s")
        click.echo(f"  Average RTF: {total_time / total_duration:.2f}x")
        click.echo(f"  Output directory: {output_path}")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def info():
    """Show system information"""
    try:
        tts = TTSGenerator()
        info_data = tts.get_system_info()
        
        click.echo("TTS Audio Generator - System Information")
        click.echo("=" * 50)
        click.echo(f"Version: {info_data['version']}")
        click.echo(f"Default Language: {info_data['default_language']}")
        click.echo(f"Device: {info_data['device']}")
        click.echo(f"Sample Rate: {info_data['sample_rate']} Hz")
        click.echo(f"Use Phonemes: {info_data['use_phonemes']}")
        
        click.echo(f"\nSupported Languages ({len(info_data['supported_languages'])}):")
        for lang in info_data['supported_languages']:
            lang_info = tts.get_language_info(lang)
            click.echo(f"  {lang}: {lang_info['name']}")
        
        click.echo(f"\nVoice Presets ({len(info_data['voice_presets'])}):")
        for preset in info_data['voice_presets']:
            click.echo(f"  {preset}")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--text', default="This is a benchmark test.", help='Test text')
def benchmark(text):
    """Run benchmark tests"""
    try:
        tts = TTSGenerator()
        results = tts.benchmark(text)
        
        click.echo("TTS Benchmark Results")
        click.echo("=" * 30)
        
        basic = results['basic_synthesis']
        click.echo(f"Basic Synthesis:")
        click.echo(f"  Text: {basic['text']}")
        click.echo(f"  Generation Time: {basic['generation_time']:.3f}s")
        click.echo(f"  Audio Duration: {basic['audio_duration']:.3f}s")
        click.echo(f"  Real-time Factor: {basic['rtf']:.3f}x")
        
        click.echo(f"\nVoice Presets Performance:")
        for voice, data in results['voice_presets'].items():
            click.echo(f"  {voice}: {data['generation_time']:.3f}s (RTF: {data['rtf']:.3f}x)")
        
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--host', default='127.0.0.1', help='Host to bind to')
@click.option('--port', default=8000, type=int, help='Port to bind to')
@click.option('--reload', is_flag=True, help='Enable auto-reload')
def server(host, port, reload):
    """Start the FastAPI server"""
    click.echo(f"Starting TTS API server on {host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=reload)


# FastAPI endpoints
@app.on_event("startup")
async def startup_event():
    """Initialize TTS generator on startup"""
    global tts_generator
    tts_generator = TTSGenerator()
    logger.info("TTS API server started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global tts_generator
    if tts_generator:
        tts_generator.cleanup()
    logger.info("TTS API server stopped")


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "TTS Audio Generator API", "version": "1.0.0"}


@app.get("/info")
async def get_info():
    """Get system information"""
    try:
        return tts_generator.get_system_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/speak", response_model=TTSResponse)
async def speak_endpoint(request: TTSRequest):
    """Convert text to speech and return audio file"""
    try:
        # Synthesize speech
        result = tts_generator.speak(
            text=request.text,
            lang=request.language,
            voice=request.voice,
            pitch=request.pitch,
            speed=request.speed,
            tone=request.tone,
            volume=request.volume
        )
        
        # Create audio file in memory
        audio_buffer = io.BytesIO()
        
        # Convert numpy array to WAV format
        import soundfile as sf
        sf.write(audio_buffer, result['audio'], result['sample_rate'], format='WAV')
        audio_buffer.seek(0)
        
        # Return audio as streaming response
        return StreamingResponse(
            io.BytesIO(audio_buffer.getvalue()),
            media_type="audio/wav",
            headers={
                "Content-Disposition": "attachment; filename=speech.wav",
                "X-Audio-Duration": str(result['duration']),
                "X-Processing-Time": str(result['timing']['total']),
                "X-Language": result['language']
            }
        )
        
    except Exception as e:
        logger.error(f"Speech synthesis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/speak/info", response_model=TTSResponse)
async def speak_info_endpoint(request: TTSRequest):
    """Get synthesis information without returning audio"""
    try:
        # Create a temporary file for synthesis
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=True) as tmp_file:
            result = tts_generator.speak(
                text=request.text,
                lang=request.language,
                voice=request.voice,
                out_file=tmp_file.name,
                pitch=request.pitch,
                speed=request.speed,
                tone=request.tone,
                volume=request.volume
            )
        
        return TTSResponse(
            success=True,
            message="Synthesis completed successfully",
            audio_duration=result['duration'],
            processing_time=result['timing']['total'],
            language=result['language'],
            voice_config=result['voice_config']
        )
        
    except Exception as e:
        logger.error(f"Speech synthesis error: {e}")
        return TTSResponse(
            success=False,
            message=str(e)
        )


if __name__ == "__main__":
    cli()
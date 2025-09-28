"""
TTS Audio Generator Demo Script
Demonstrates key features of the TTS system
"""

import os
import time
from pathlib import Path
from tts import TTSGenerator

def demo_basic_synthesis():
    """Demo basic text-to-speech synthesis"""
    print("🎤 Basic Synthesis Demo")
    print("=" * 40)
    
    tts = TTSGenerator()
    
    # Basic synthesis
    text = "Hello! Welcome to the TTS Audio Generator demo."
    print(f"Synthesizing: '{text}'")
    
    start_time = time.time()
    result = tts.speak(text, voice="female", out_file="demo_basic.wav")
    end_time = time.time()
    
    print(f"✓ Synthesis completed in {end_time - start_time:.2f}s")
    print(f"  Audio duration: {result['duration']:.2f}s")
    print(f"  Output file: demo_basic.wav")
    print()

def demo_voice_presets():
    """Demo different voice presets"""
    print("🎭 Voice Presets Demo")
    print("=" * 40)
    
    tts = TTSGenerator()
    text = "This is a test of different voice presets."
    
    voices = ["female", "male", "child", "elderly"]
    
    for voice in voices:
        print(f"Synthesizing with {voice} voice...")
        
        result = tts.speak(
            text, 
            voice=voice, 
            out_file=f"demo_{voice}.wav"
        )
        
        print(f"  ✓ {voice}: {result['duration']:.2f}s audio generated")
    
    print()

def demo_multilingual():
    """Demo multi-language synthesis"""
    print("🌍 Multi-language Demo")
    print("=" * 40)
    
    tts = TTSGenerator()
    
    texts = {
        "en": "Hello, this is English text-to-speech.",
        "hi": "नमस्ते, यह हिंदी टेक्स्ट-टू-स्पीच है।",
        "ta": "வணக்கம், இது தமிழ் டெக்ஸ்ட்-டு-ஸ்பீச் ஆகும்.",
        "bn": "হ্যালো, এটি বাংলা টেক্সট-টু-স্পিচ।"
    }
    
    for lang, text in texts.items():
        print(f"Synthesizing {lang}: '{text[:30]}...'")
        
        try:
            result = tts.speak(
                text, 
                lang=lang, 
                voice="female",
                out_file=f"demo_{lang}.wav"
            )
            print(f"  ✓ {lang}: {result['duration']:.2f}s audio generated")
        except Exception as e:
            print(f"  ✗ {lang}: Error - {e}")
    
    print()

def demo_custom_voice():
    """Demo custom voice parameters"""
    print("⚙️ Custom Voice Parameters Demo")
    print("=" * 40)
    
    tts = TTSGenerator()
    text = "This demonstrates custom voice parameter control."
    
    # Test different parameter combinations
    configs = [
        {"name": "High Pitch", "pitch": 0.5, "speed": 1.0, "tone": 0.2},
        {"name": "Low Pitch", "pitch": -0.5, "speed": 1.0, "tone": -0.2},
        {"name": "Fast Speech", "pitch": 0.0, "speed": 1.5, "tone": 0.0},
        {"name": "Slow Speech", "pitch": 0.0, "speed": 0.7, "tone": 0.0},
        {"name": "Robotic", "pitch": -0.3, "speed": 0.8, "tone": -0.3},
    ]
    
    for config in configs:
        print(f"Generating {config['name']} voice...")
        
        result = tts.speak(
            text,
            voice="female",
            pitch=config["pitch"],
            speed=config["speed"],
            tone=config["tone"],
            out_file=f"demo_{config['name'].lower().replace(' ', '_')}.wav"
        )
        
        print(f"  ✓ {config['name']}: {result['duration']:.2f}s audio")
    
    print()

def demo_batch_processing():
    """Demo batch processing"""
    print("📚 Batch Processing Demo")
    print("=" * 40)
    
    tts = TTSGenerator()
    
    texts = [
        "This is the first sentence for batch processing.",
        "Here is the second sentence with different content.",
        "Finally, this is the third and last sentence.",
    ]
    
    print(f"Processing {len(texts)} texts in batch...")
    
    # Create output directory
    output_dir = "demo_batch_output"
    Path(output_dir).mkdir(exist_ok=True)
    
    start_time = time.time()
    results = tts.speak_batch(texts, voices=["female", "male", "child"], output_dir=output_dir)
    end_time = time.time()
    
    print(f"✓ Batch processing completed in {end_time - start_time:.2f}s")
    print(f"  Generated {len(results)} audio files")
    print(f"  Total audio duration: {sum(r['duration'] for r in results):.2f}s")
    print(f"  Output directory: {output_dir}/")
    print()

def demo_system_info():
    """Demo system information"""
    print("ℹ️ System Information")
    print("=" * 40)
    
    tts = TTSGenerator()
    info = tts.get_system_info()
    
    print(f"Version: {info['version']}")
    print(f"Default Language: {info['default_language']}")
    print(f"Device: {info['device']}")
    print(f"Sample Rate: {info['sample_rate']} Hz")
    print(f"Use Phonemes: {info['use_phonemes']}")
    
    print(f"\nSupported Languages: {', '.join(info['supported_languages'])}")
    print(f"Voice Presets: {', '.join(info['voice_presets'])}")
    print()

def demo_benchmark():
    """Demo benchmark testing"""
    print("⚡ Performance Benchmark")
    print("=" * 40)
    
    tts = TTSGenerator()
    
    print("Running benchmark...")
    benchmark_results = tts.benchmark("This is a performance benchmark test.")
    
    basic = benchmark_results['basic_synthesis']
    print(f"Basic Synthesis:")
    print(f"  Generation Time: {basic['generation_time']:.3f}s")
    print(f"  Audio Duration: {basic['audio_duration']:.3f}s")
    print(f"  Real-time Factor: {basic['rtf']:.3f}x")
    
    print(f"\nVoice Preset Performance:")
    for voice, data in benchmark_results['voice_presets'].items():
        print(f"  {voice.capitalize()}: {data['generation_time']:.3f}s (RTF: {data['rtf']:.3f}x)")
    
    print()

def cleanup_demo_files():
    """Clean up demo output files"""
    print("🧹 Cleaning up demo files...")
    
    # Clean up individual files
    for file_pattern in ["demo_*.wav"]:
        for file_path in Path(".").glob(file_pattern):
            try:
                file_path.unlink()
                print(f"  Removed: {file_path}")
            except Exception as e:
                print(f"  Failed to remove {file_path}: {e}")
    
    # Clean up batch output directory
    batch_dir = Path("demo_batch_output")
    if batch_dir.exists():
        for file_path in batch_dir.glob("*.wav"):
            try:
                file_path.unlink()
            except Exception as e:
                print(f"  Failed to remove {file_path}: {e}")
        
        try:
            batch_dir.rmdir()
            print(f"  Removed directory: {batch_dir}")
        except Exception as e:
            print(f"  Failed to remove directory {batch_dir}: {e}")
    
    print("Cleanup completed.")

def main():
    """Run all demos"""
    print("🚀 TTS Audio Generator - Complete Demo")
    print("=" * 50)
    print()
    
    try:
        # Run demos
        demo_system_info()
        demo_basic_synthesis()
        demo_voice_presets()
        demo_multilingual()
        demo_custom_voice()
        demo_batch_processing()
        demo_benchmark()
        
        print("🎉 Demo completed successfully!")
        print()
        print("Generated files:")
        for wav_file in sorted(Path(".").glob("demo_*.wav")):
            print(f"  - {wav_file}")
        
        batch_dir = Path("demo_batch_output")
        if batch_dir.exists():
            print(f"  - {batch_dir}/ (batch output directory)")
        
        print()
        print("You can play these audio files to hear the results.")
        
        # Ask if user wants to clean up
        response = input("Clean up demo files? (y/n): ").lower().strip()
        if response in ['y', 'yes']:
            cleanup_demo_files()
    
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
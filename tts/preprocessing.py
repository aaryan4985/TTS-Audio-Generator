"""
Text Preprocessing Module
Handles text normalization, number conversion, and phoneme processing for multiple languages
"""

import re
import string
from typing import List, Dict, Optional, Tuple, Union
import logging
from num2words import num2words
from unidecode import unidecode
import torch
import nltk
from indic_transliteration import sanscript
from phonemizer import phonemize
from phonemizer.backend import EspeakBackend

logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)


class TextNormalizer:
    """Normalize text for different languages"""
    
    # Common abbreviations and their expansions
    ABBREVIATIONS = {
        "en": {
            "mr.": "mister", "mrs.": "missus", "dr.": "doctor", "prof.": "professor",
            "sr.": "senior", "jr.": "junior", "vs.": "versus", "etc.": "et cetera",
            "inc.": "incorporated", "ltd.": "limited", "co.": "company",
            "st.": "saint", "ave.": "avenue", "blvd.": "boulevard", "rd.": "road",
        },
        "hi": {
            "श्री": "श्री", "श्रीमती": "श्रीमती", "डॉ.": "डॉक्टर", "प्रो.": "प्रोफेसर",
        },
        "ta": {
            "திரு.": "திரு", "திருमती.": "திருमती", "டாக்டர்": "டாக்டர்",
        },
        "bn": {
            "শ্রী": "শ্রী", "শ্রীমতী": "শ্রীমতী", "ডাঃ": "ডাক্তার",
        }
    }
    
    def __init__(self, language: str = "en"):
        self.language = language
        self.abbreviations = self.ABBREVIATIONS.get(language, {})
    
    def normalize_numbers(self, text: str) -> str:
        """Convert numbers to words"""
        def replace_number(match):
            number = match.group()
            try:
                # Handle different number formats
                if '.' in number:
                    # Decimal numbers
                    parts = number.split('.')
                    integer_part = num2words(int(parts[0]), lang=self.language)
                    decimal_part = ' '.join([num2words(int(d), lang=self.language) for d in parts[1]])
                    return f"{integer_part} point {decimal_part}"
                elif ',' in number:
                    # Numbers with commas
                    clean_number = number.replace(',', '')
                    return num2words(int(clean_number), lang=self.language)
                else:
                    # Simple integers
                    return num2words(int(number), lang=self.language)
            except (ValueError, NotImplementedError):
                # If conversion fails, return original
                return number
        
        # Pattern to match numbers (including decimals and commas)
        number_pattern = r'\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\b'
        return re.sub(number_pattern, replace_number, text)
    
    def normalize_dates(self, text: str) -> str:
        """Convert dates to spoken form"""
        # Pattern for dates like DD/MM/YYYY, MM/DD/YYYY, DD-MM-YYYY
        date_patterns = [
            (r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b', self._format_date),
            (r'\b(\d{4})[/-](\d{1,2})[/-](\d{1,2})\b', self._format_date_iso),
        ]
        
        for pattern, formatter in date_patterns:
            text = re.sub(pattern, formatter, text)
        
        return text
    
    def _format_date(self, match) -> str:
        """Format date DD/MM/YYYY or MM/DD/YYYY"""
        day, month, year = match.groups()
        try:
            if self.language == "en":
                month_name = [
                    "January", "February", "March", "April", "May", "June",
                    "July", "August", "September", "October", "November", "December"
                ][int(month) - 1]
                return f"{month_name} {day}, {year}"
            else:
                # For other languages, keep numeric format but convert to words
                day_word = num2words(int(day), lang=self.language)
                month_word = num2words(int(month), lang=self.language)
                year_word = num2words(int(year), lang=self.language)
                return f"{day_word} {month_word} {year_word}"
        except (ValueError, IndexError):
            return match.group()
    
    def _format_date_iso(self, match) -> str:
        """Format date YYYY/MM/DD"""
        year, month, day = match.groups()
        return self._format_date(type('obj', (object,), {'groups': lambda: (day, month, year)})())
    
    def normalize_abbreviations(self, text: str) -> str:
        """Expand common abbreviations"""
        words = text.split()
        normalized_words = []
        
        for word in words:
            # Check if word (case-insensitive) is in abbreviations
            lower_word = word.lower()
            if lower_word in self.abbreviations:
                normalized_words.append(self.abbreviations[lower_word])
            elif lower_word.rstrip('.') in self.abbreviations:
                normalized_words.append(self.abbreviations[lower_word.rstrip('.')])
            else:
                normalized_words.append(word)
        
        return ' '.join(normalized_words)
    
    def normalize_currency(self, text: str) -> str:
        """Convert currency symbols and amounts to words"""
        currency_symbols = {
            '$': 'dollar', '€': 'euro', '£': 'pound', '¥': 'yen',
            '₹': 'rupee', '₨': 'rupee'
        }
        
        for symbol, word in currency_symbols.items():
            # Pattern for currency amounts like $100, €50.25
            pattern = f'\\{symbol}(\\d+(?:\\.\\d{{1,2}})?)'
            
            def replace_currency(match):
                amount = match.group(1)
                try:
                    if '.' in amount:
                        dollars, cents = amount.split('.')
                        dollars_word = num2words(int(dollars), lang=self.language)
                        cents_word = num2words(int(cents), lang=self.language)
                        return f"{dollars_word} {word}s and {cents_word} cents"
                    else:
                        amount_word = num2words(int(amount), lang=self.language)
                        return f"{amount_word} {word}s"
                except ValueError:
                    return match.group()
            
            text = re.sub(pattern, replace_currency, text)
        
        return text
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove or replace special characters
        # Keep basic punctuation for prosody
        text = re.sub(r'[^\w\s.,!?;:\-\']', ' ', text)
        
        # Normalize quotes
        text = re.sub(r'["""]', '"', text)
        text = re.sub(r"[''']", "'", text)
        
        return text.strip()
    
    def normalize(self, text: str) -> str:
        """Apply all normalization steps"""
        text = self.clean_text(text)
        text = self.normalize_abbreviations(text)
        text = self.normalize_numbers(text)
        text = self.normalize_dates(text)
        text = self.normalize_currency(text)
        
        return text


class LanguageProcessor:
    """Handle language-specific processing"""
    
    SUPPORTED_LANGUAGES = {
        "en": "English",
        "hi": "Hindi", 
        "ta": "Tamil",
        "bn": "Bengali"
    }
    
    def __init__(self, language: str = "en"):
        if language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")
        
        self.language = language
        self.normalizer = TextNormalizer(language)
    
    def transliterate_to_latin(self, text: str) -> str:
        """Transliterate Indic scripts to Latin for phoneme processing"""
        if self.language == "hi":
            # Convert Devanagari to Latin
            try:
                return sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)
            except:
                return unidecode(text)
        elif self.language == "ta":
            # Convert Tamil to Latin
            return unidecode(text)
        elif self.language == "bn":
            # Convert Bengali to Latin
            return unidecode(text)
        else:
            return text
    
    def detect_script(self, text: str) -> str:
        """Detect the script of the input text"""
        # Simple script detection based on Unicode ranges
        if re.search(r'[\u0900-\u097F]', text):  # Devanagari
            return "devanagari"
        elif re.search(r'[\u0B80-\u0BFF]', text):  # Tamil
            return "tamil"
        elif re.search(r'[\u0980-\u09FF]', text):  # Bengali
            return "bengali"
        else:
            return "latin"
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for the specific language"""
        # Normalize the text
        normalized_text = self.normalizer.normalize(text)
        
        # Handle language-specific preprocessing
        if self.language in ["hi", "ta", "bn"]:
            # For Indic languages, ensure proper handling of Unicode
            normalized_text = normalized_text.strip()
            
            # Remove any remaining problematic characters
            normalized_text = re.sub(r'[^\w\s.,!?;:\-\'\u0900-\u097F\u0B80-\u0BFF\u0980-\u09FF]', ' ', normalized_text)
        
        return normalized_text


class PhonemeProcessor:
    """Convert text to phonemes for better TTS quality"""
    
    def __init__(self, language: str = "en"):
        self.language = language
        self.language_processor = LanguageProcessor(language)
        
        # Map our language codes to phonemizer language codes
        self.phonemizer_langs = {
            "en": "en-us",
            "hi": "hi",
            "ta": "ta", 
            "bn": "bn"
        }
        
        # Initialize phonemizer backend
        try:
            self.backend = EspeakBackend(
                language=self.phonemizer_langs.get(language, "en-us"),
                preserve_punctuation=True,
                with_stress=True
            )
        except Exception as e:
            logger.warning(f"Failed to initialize phonemizer for {language}: {e}")
            self.backend = None
    
    def text_to_phonemes(self, text: str) -> str:
        """Convert text to phonemes"""
        if not self.backend:
            return text
        
        try:
            # Preprocess text
            processed_text = self.language_processor.preprocess_text(text)
            
            # For Indic languages, transliterate first if needed
            if self.language in ["hi", "ta", "bn"]:
                processed_text = self.language_processor.transliterate_to_latin(processed_text)
            
            # Convert to phonemes
            phonemes = phonemize(
                processed_text,
                language=self.phonemizer_langs.get(self.language, "en-us"),
                backend='espeak',
                preserve_punctuation=True,
                with_stress=True
            )
            
            return phonemes
        except Exception as e:
            logger.warning(f"Phoneme conversion failed: {e}")
            return text
    
    def phonemes_to_tokens(self, phonemes: str) -> List[str]:
        """Convert phonemes to tokens"""
        # Split phonemes into individual tokens
        # This is a simplified implementation
        tokens = phonemes.split()
        return tokens


class TextTokenizer:
    """Convert text to tokens for TTS models"""
    
    def __init__(self, language: str = "en", use_phonemes: bool = False):
        self.language = language
        self.use_phonemes = use_phonemes
        self.language_processor = LanguageProcessor(language)
        
        if use_phonemes:
            self.phoneme_processor = PhonemeProcessor(language)
        
        # Basic character to index mapping
        self.char_to_idx = self._build_character_mapping()
        self.idx_to_char = {idx: char for char, idx in self.char_to_idx.items()}
    
    def _build_character_mapping(self) -> Dict[str, int]:
        """Build character to index mapping"""
        # Basic English characters
        chars = list(string.ascii_lowercase) + list(string.digits) + [' ', '.', ',', '!', '?', ';', ':', '-', "'"]
        
        # Add language-specific characters
        if self.language == "hi":
            # Add Devanagari characters
            devanagari_chars = [chr(i) for i in range(0x0900, 0x097F)]
            chars.extend(devanagari_chars)
        elif self.language == "ta":
            # Add Tamil characters
            tamil_chars = [chr(i) for i in range(0x0B80, 0x0BFF)]
            chars.extend(tamil_chars)
        elif self.language == "bn":
            # Add Bengali characters
            bengali_chars = [chr(i) for i in range(0x0980, 0x09FF)]
            chars.extend(bengali_chars)
        
        # Special tokens
        special_tokens = ['<pad>', '<eos>', '<unk>']
        chars = special_tokens + chars
        
        return {char: idx for idx, char in enumerate(chars)}
    
    def text_to_tokens(self, text: str) -> torch.Tensor:
        """Convert text to token tensor"""
        # Preprocess text
        processed_text = self.language_processor.preprocess_text(text)
        
        if self.use_phonemes:
            processed_text = self.phoneme_processor.text_to_phonemes(processed_text)
        
        # Convert to lowercase for consistency
        processed_text = processed_text.lower()
        
        # Convert characters to indices
        tokens = []
        for char in processed_text:
            if char in self.char_to_idx:
                tokens.append(self.char_to_idx[char])
            else:
                tokens.append(self.char_to_idx['<unk>'])
        
        # Add end-of-sequence token
        tokens.append(self.char_to_idx['<eos>'])
        
        return torch.tensor(tokens, dtype=torch.long)
    
    def tokens_to_text(self, tokens: torch.Tensor) -> str:
        """Convert token tensor back to text"""
        chars = []
        for token in tokens:
            idx = token.item()
            if idx in self.idx_to_char:
                char = self.idx_to_char[idx]
                if char not in ['<pad>', '<eos>', '<unk>']:
                    chars.append(char)
        
        return ''.join(chars)
    
    def get_vocab_size(self) -> int:
        """Get vocabulary size"""
        return len(self.char_to_idx)


class TextPreprocessor:
    """Main text preprocessing pipeline"""
    
    def __init__(self, language: str = "en", use_phonemes: bool = False):
        self.language = language
        self.use_phonemes = use_phonemes
        
        self.tokenizer = TextTokenizer(language, use_phonemes)
        logger.info(f"Initialized text preprocessor for {language} (phonemes: {use_phonemes})")
    
    def preprocess(self, text: str) -> Dict[str, Union[str, torch.Tensor]]:
        """Complete preprocessing pipeline"""
        # Get processed text
        processed_text = self.tokenizer.language_processor.preprocess_text(text)
        
        # Convert to phonemes if requested
        if self.use_phonemes:
            phoneme_text = self.tokenizer.phoneme_processor.text_to_phonemes(processed_text)
        else:
            phoneme_text = processed_text
        
        # Convert to tokens
        tokens = self.tokenizer.text_to_tokens(text)
        
        return {
            "original_text": text,
            "processed_text": processed_text,
            "phoneme_text": phoneme_text if self.use_phonemes else None,
            "tokens": tokens,
            "vocab_size": self.tokenizer.get_vocab_size()
        }
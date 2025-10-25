"""
Module for processing and preparing text for bias analysis.
"""
import nltk
import re
import logging
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords

# Download necessary NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

logger = logging.getLogger(__name__)

class TextProcessor:
    """Class for text preprocessing and feature extraction."""
    
    def __init__(self):
        """Initialize the text processor."""
        self.stop_words = set(stopwords.words('english'))
        
    def preprocess(self, text):
        """
        Preprocess the input text for analysis.
        
        Args:
            text (str): The raw input text
            
        Returns:
            dict: A dictionary containing processed text data
        """
        logger.debug("Starting text preprocessing")
        
        # Check if input is valid
        if not text or not isinstance(text, str):
            raise ValueError("Input text must be a non-empty string")
        
        # Basic cleaning
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)  # Remove multiple spaces
        
        # Tokenization
        sentences = sent_tokenize(text)
        words = word_tokenize(text)
        
        # Remove stopwords
        words_no_stopwords = [word for word in words if word.lower() not in self.stop_words]
        
        # Calculate basic stats
        word_count = len(words)
        sentence_count = len(sentences)
        avg_sentence_length = word_count / max(1, sentence_count)
        
        # Extract simple features
        processed_data = {
            'original_text': text,
            'sentences': sentences,
            'words': words,
            'words_no_stopwords': words_no_stopwords,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'avg_sentence_length': avg_sentence_length,
            'lowercase_text': text.lower(),
        }
        
        logger.debug(f"Processed text with {word_count} words and {sentence_count} sentences")
        return processed_data

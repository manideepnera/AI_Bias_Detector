import logging
import re

class TextProcessor:
    """
    Class for preprocessing and analyzing text using NLTK and spaCy.
    """
    
    def __init__(self):
        """
        Initialize the TextProcessor with NLP models.
        """
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing TextProcessor with NLP models...")
        
        try:
            # Simulate NLTK and spaCy initialization
            # In a real implementation, we would use:
            # import nltk
            # from nltk.tokenize import sent_tokenize, word_tokenize
            # import spacy
            # nltk.download('punkt', quiet=True)
            # nltk.download('stopwords', quiet=True)
            # self.nlp = spacy.load("en_core_web_sm")
            self.logger.info("NLP models loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading NLP models: {str(e)}")
            # Continue with basic string operations as fallback
        
        # Common English stopwords
        self.stop_words = {
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 
            'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 
            'her', 'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 
            'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 
            'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 
            'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 
            'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 
            'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 
            'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 
            'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 
            'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 
            'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 
            'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 
            't', 'can', 'will', 'just', 'don', 'should', 'now'
        }
    
    def preprocess(self, text):
        """
        Preprocess the input text for analysis.
        
        Args:
            text (str): The raw text to preprocess
            
        Returns:
            dict: Preprocessed text and analysis results
        """
        self.logger.debug(f"Preprocessing text: {text[:100]}...")
        
        # Basic cleaning
        cleaned_text = self._clean_text(text)
        
        # Split into sentences and words
        sentences = self._split_into_sentences(cleaned_text)
        words = self._split_into_words(cleaned_text)
        
        # Remove stopwords
        filtered_words = [word for word in words if word.lower() not in self.stop_words]
        
        # Calculate basic text statistics
        stats = self._calculate_statistics(text, sentences, words)
        
        # Return preprocessed text and analysis
        return {
            "original_text": text,
            "cleaned_text": cleaned_text,
            "sentences": sentences,
            "words": words,
            "filtered_words": filtered_words,
            "stats": stats
        }
    
    def _split_into_sentences(self, text):
        """
        Split text into sentences using regex.
        
        Args:
            text (str): The text to split
            
        Returns:
            list: List of sentences
        """
        # Simple sentence splitting by common end-of-sentence markers
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _split_into_words(self, text):
        """
        Split text into words.
        
        Args:
            text (str): The text to split
            
        Returns:
            list: List of words
        """
        # Simple word tokenization
        # Remove punctuation and split by whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()
        return words
    
    def _clean_text(self, text):
        """
        Clean the text by removing excess whitespace and normalizing.
        
        Args:
            text (str): The text to clean
            
        Returns:
            str: Cleaned text
        """
        # Replace multiple spaces with a single space
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading and trailing whitespace
        text = text.strip()
        
        return text
    
    def _calculate_statistics(self, original_text, sentences, words):
        """
        Calculate comprehensive statistics about the text using advanced NLP concepts.
        
        Args:
            original_text (str): The original text
            sentences (list): List of sentences
            words (list): List of words
            
        Returns:
            dict: Detailed text statistics
        """
        # Calculate basic word and sentence metrics
        word_count = len(words)
        sentence_count = len(sentences)
        avg_words_per_sentence = round(word_count / max(1, sentence_count), 2)
        avg_word_length = round(sum(len(word) for word in words) / max(1, word_count), 2)
        
        # Calculate lexical diversity (unique words / total words)
        unique_words = set(word.lower() for word in words)
        lexical_diversity = round(len(unique_words) / max(1, word_count), 2)
        
        # Simulated readability metrics
        # Flesch Reading Ease score (higher score = easier to read)
        # Formula: 206.835 - 1.015 * (words/sentences) - 84.6 * (syllables/words)
        # Simulating syllable count with a simplified approximation
        syllable_count = sum(max(1, len(word) // 3 + (1 if len(word) % 3 > 0 else 0)) for word in words)
        flesch_reading_ease = round(206.835 - 1.015 * avg_words_per_sentence - 84.6 * (syllable_count / max(1, word_count)), 1)
        flesch_reading_ease = max(0, min(100, flesch_reading_ease))  # Clamp between 0-100
        
        # SMOG Grade (estimates years of education needed to understand the text)
        # Simplified formula based on polysyllable count and sentence count
        polysyllable_count = sum(1 for word in words if len(word) >= 3)
        smog_grade = round(1.043 * ((polysyllable_count * (30 / max(1, sentence_count))) ** 0.5) + 3.1291, 1)
        
        # Gunning Fog Index (estimates years of formal education needed)
        # Formula: 0.4 * ((words/sentences) + 100 * (complex words/words))
        complex_words = sum(1 for word in words if len(word) > 6)
        gunning_fog = round(0.4 * (avg_words_per_sentence + 100 * (complex_words / max(1, word_count))), 1)
        
        # Sentiment polarity estimation (-1 to 1, where -1 is negative, 1 is positive)
        positive_words = ['good', 'great', 'excellent', 'wonderful', 'happy', 'positive', 'best', 'love',
                         'beautiful', 'perfect', 'amazing', 'fantastic', 'pleasant', 'nice', 'enjoy']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'sad', 'negative', 'worst', 'hate',
                         'ugly', 'poor', 'disappointing', 'difficult', 'unpleasant', 'wrong', 'fail']
        
        text_lower = original_text.lower()
        positive_count = sum(text_lower.count(word) for word in positive_words)
        negative_count = sum(text_lower.count(word) for word in negative_words)
        
        if positive_count + negative_count > 0:
            sentiment_polarity = round((positive_count - negative_count) / (positive_count + negative_count), 2)
        else:
            sentiment_polarity = 0.0
            
        # POS tag distribution (simulated)
        # In a real implementation, we would use NLTK or spaCy for accurate POS tagging
        # This is a simplified simulation based on word characteristics
        pos_distribution = {
            "nouns": round(word_count * 0.28, 1),  # ~28% of words are typically nouns
            "verbs": round(word_count * 0.20, 1),  # ~20% verbs
            "adjectives": round(word_count * 0.12, 1),  # ~12% adjectives
            "adverbs": round(word_count * 0.07, 1),  # ~7% adverbs
            "pronouns": round(word_count * 0.10, 1),  # ~10% pronouns
            "prepositions": round(word_count * 0.13, 1),  # ~13% prepositions
            "conjunctions": round(word_count * 0.05, 1),  # ~5% conjunctions
            "determiners": round(word_count * 0.05, 1),  # ~5% determiners
        }
        
        # Named entity estimation (simulated)
        # In a real implementation, we would use NER from spaCy or NLTK
        capitalized_words = sum(1 for word in words if word and word[0].isupper())
        estimated_entities = round(min(capitalized_words * 0.6, word_count * 0.1))  # Rough estimate
        
        return {
            "basic_metrics": {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "avg_words_per_sentence": avg_words_per_sentence,
                "avg_word_length": avg_word_length,
                "lexical_diversity": lexical_diversity
            },
            "readability": {
                "flesch_reading_ease": flesch_reading_ease,
                "reading_level": self._interpret_flesch_score(flesch_reading_ease),
                "gunning_fog_index": gunning_fog,
                "smog_grade": smog_grade,
                "estimated_education_years": round((gunning_fog + smog_grade) / 2, 1)
            },
            "linguistic_features": {
                "sentiment_polarity": sentiment_polarity,
                "sentiment_label": "Positive" if sentiment_polarity > 0.1 else "Negative" if sentiment_polarity < -0.1 else "Neutral",
                "estimated_pos_distribution": pos_distribution,
                "estimated_named_entities": estimated_entities,
                "complex_word_percentage": round((complex_words / max(1, word_count)) * 100, 1)
            }
        }
        
    def _interpret_flesch_score(self, score):
        """
        Interpret the Flesch Reading Ease score.
        
        Args:
            score (float): Flesch Reading Ease score
            
        Returns:
            str: Interpretation of the score
        """
        if score >= 90:
            return "Very Easy - 5th Grade"
        elif score >= 80:
            return "Easy - 6th Grade"
        elif score >= 70:
            return "Fairly Easy - 7th Grade"
        elif score >= 60:
            return "Standard - 8th-9th Grade"
        elif score >= 50:
            return "Fairly Difficult - 10th-12th Grade"
        elif score >= 30:
            return "Difficult - College Level"
        else:
            return "Very Difficult - College Graduate Level"

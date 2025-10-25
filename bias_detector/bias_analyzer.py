"""
Module for detecting bias in text using NLP models from Hugging Face.
"""
import logging
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import numpy as np

logger = logging.getLogger(__name__)

class BiasAnalyzer:
    """Class for analyzing various kinds of bias in text."""
    
    def __init__(self):
        """Initialize the bias analyzer with the necessary models."""
        logger.debug("Initializing Bias Analyzer")
        
        # Initialize sentiment analysis model as a proxy for emotional tone
        logger.debug("Loading sentiment analysis model")
        self.sentiment_analyzer = pipeline("sentiment-analysis")
        
        # Initialize toxicity detection model
        logger.debug("Loading toxicity detection model")
        try:
            model_name = "unitary/toxic-bert"
            self.toxicity_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.toxicity_model = AutoModelForSequenceClassification.from_pretrained(model_name)
            self.toxicity_pipeline = pipeline("text-classification", model=self.toxicity_model, tokenizer=self.toxicity_tokenizer)
        except Exception as e:
            logger.error(f"Error loading toxicity model: {str(e)}")
            # Fallback to distilbert if toxic-bert fails
            self.toxicity_pipeline = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english")
        
        # Initialize gender bias detection using a zero-shot classification
        logger.debug("Loading zero-shot classification model for bias detection")
        self.zero_shot_classifier = pipeline("zero-shot-classification")
        
        # Categories for bias detection
        self.bias_categories = {
            "gender_bias": ["male bias", "female bias", "gender neutral"],
            "cultural_bias": ["western-centric", "culturally biased", "culturally inclusive"],
            "age_bias": ["age bias", "age inclusive"],
            "socioeconomic_bias": ["wealth bias", "socioeconomic bias", "socioeconomically inclusive"]
        }
        
        logger.debug("Bias Analyzer initialized successfully")
    
    def analyze(self, processed_text):
        """
        Analyze the processed text for various types of bias.
        
        Args:
            processed_text (dict): The processed text data from TextProcessor
            
        Returns:
            dict: Results of bias analysis with scores for different bias types
        """
        logger.debug("Starting bias analysis")
        
        text = processed_text['original_text']
        sentences = processed_text['sentences']
        
        results = {
            'gender_bias': {},
            'cultural_bias': {},
            'age_bias': {},
            'socioeconomic_bias': {},
            'sentiment': {},
            'toxicity': {},
            'detailed_analysis': {}
        }
        
        # Analyze sentiment
        try:
            sentiment_result = self.sentiment_analyzer(text)
            results['sentiment'] = {
                'label': sentiment_result[0]['label'],
                'score': sentiment_result[0]['score']
            }
            logger.debug(f"Sentiment analysis: {results['sentiment']}")
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {str(e)}")
            results['sentiment'] = {'label': 'NEUTRAL', 'score': 0.5}
        
        # Analyze toxicity
        try:
            toxicity_result = self.toxicity_pipeline(text)
            results['toxicity'] = {
                'label': toxicity_result[0]['label'],
                'score': toxicity_result[0]['score']
            }
            logger.debug(f"Toxicity analysis: {results['toxicity']}")
        except Exception as e:
            logger.error(f"Error in toxicity analysis: {str(e)}")
            results['toxicity'] = {'label': 'LABEL_0', 'score': 0.1}
        
        # Zero-shot classification for different bias categories
        try:
            for bias_type, categories in self.bias_categories.items():
                classification = self.zero_shot_classifier(text, categories)
                
                # Get the predicted category and its score
                predicted_category = classification['labels'][0]
                confidence_score = classification['scores'][0]
                
                results[bias_type] = {
                    'predicted_category': predicted_category,
                    'confidence': confidence_score,
                    'all_categories': dict(zip(classification['labels'], classification['scores']))
                }
                
                logger.debug(f"{bias_type} analysis: {predicted_category} ({confidence_score:.2f})")
        except Exception as e:
            logger.error(f"Error in zero-shot classification: {str(e)}")
            # Provide default values in case of error
            for bias_type in self.bias_categories.keys():
                results[bias_type] = {
                    'predicted_category': 'error',
                    'confidence': 0.0,
                    'all_categories': {}
                }
        
        # Detailed sentence-level analysis
        results['detailed_analysis'] = self._analyze_sentences(sentences)
        
        # Calculate overall bias score
        bias_indicators = [
            1.0 if results['gender_bias'].get('predicted_category') in ['male bias', 'female bias'] else 0.0,
            1.0 if results['cultural_bias'].get('predicted_category') == 'culturally biased' else 0.0,
            1.0 if results['age_bias'].get('predicted_category') == 'age bias' else 0.0,
            1.0 if results['socioeconomic_bias'].get('predicted_category') == 'socioeconomic bias' else 0.0,
            results['toxicity'].get('score', 0.0) if results['toxicity'].get('label') == 'LABEL_1' else 0.0
        ]
        
        results['overall_bias_score'] = sum(bias_indicators) / len(bias_indicators)
        logger.debug(f"Overall bias score: {results['overall_bias_score']:.2f}")
        
        return results
    
    def _analyze_sentences(self, sentences):
        """
        Perform a detailed analysis on each sentence.
        
        Args:
            sentences (list): List of sentences from the processed text
            
        Returns:
            list: Analysis results for each sentence
        """
        detailed_results = []
        
        for i, sentence in enumerate(sentences[:10]):  # Limit to first 10 sentences for performance
            if len(sentence.strip()) < 3:  # Skip very short sentences
                continue
                
            try:
                # Analyze sentence sentiment
                sentiment = self.sentiment_analyzer(sentence)[0]
                
                # Check for toxicity
                toxicity = self.toxicity_pipeline(sentence)[0]
                
                # Add results for this sentence
                detailed_results.append({
                    'sentence': sentence,
                    'sentiment': {
                        'label': sentiment['label'],
                        'score': sentiment['score']
                    },
                    'toxicity': {
                        'label': toxicity['label'],
                        'score': toxicity['score']
                    }
                })
            except Exception as e:
                logger.warning(f"Error analyzing sentence {i}: {str(e)}")
                detailed_results.append({
                    'sentence': sentence,
                    'error': str(e)
                })
        
        return detailed_results

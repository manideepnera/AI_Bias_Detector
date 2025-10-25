"""
Module for generating comprehensive bias and fairness reports.
"""
import logging
import numpy as np
from datetime import datetime

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Class for generating detailed bias and fairness reports."""
    
    def __init__(self):
        """Initialize the report generator."""
        logger.debug("Initializing Report Generator")
        
        # Bias categories and their explanations
        self.bias_explanations = {
            'gender_bias': {
                'male bias': "Text tends to favor or prioritize male perspectives, examples, or language.",
                'female bias': "Text tends to favor or prioritize female perspectives, examples, or language.",
                'gender neutral': "Text treats all genders equally and uses inclusive language."
            },
            'cultural_bias': {
                'western-centric': "Text predominantly reflects Western cultural values, examples, or perspectives.",
                'culturally biased': "Text shows preference for specific cultural perspectives over others.",
                'culturally inclusive': "Text is inclusive of diverse cultural perspectives and experiences."
            },
            'age_bias': {
                'age bias': "Text contains assumptions or stereotypes about certain age groups.",
                'age inclusive': "Text is inclusive and respectful of people of all ages."
            },
            'socioeconomic_bias': {
                'wealth bias': "Text favors or assumes perspectives of more affluent socioeconomic groups.",
                'socioeconomic bias': "Text contains assumptions about people's economic or social status.",
                'socioeconomically inclusive': "Text is inclusive of different socioeconomic backgrounds."
            }
        }
        
        # Define improvement suggestions for each bias type
        self.improvement_suggestions = {
            'gender_bias': [
                "Use gender-neutral terms and pronouns where appropriate.",
                "Ensure balanced representation of different genders in examples.",
                "Avoid stereotypical gender roles and characteristics.",
                "Consider perspectives from across the gender spectrum."
            ],
            'cultural_bias': [
                "Include diverse cultural perspectives and examples.",
                "Avoid assumptions based on Western or dominant cultural norms.",
                "Use inclusive language that respects cultural differences.",
                "Consider how messages might be interpreted across cultures."
            ],
            'age_bias': [
                "Avoid stereotypes about different age groups.",
                "Use examples that include people of various ages.",
                "Consider perspectives from different generations.",
                "Use respectful language when referring to age groups."
            ],
            'socioeconomic_bias': [
                "Avoid assumptions about economic resources or social status.",
                "Consider accessibility of concepts for people from different backgrounds.",
                "Include examples relevant to diverse socioeconomic experiences.",
                "Be mindful of privilege in language and framing."
            ]
        }
    
    def generate(self, text, processed_text, bias_results, fairness_metrics):
        """
        Generate a comprehensive bias and fairness report.
        
        Args:
            text (str): The original input text
            processed_text (dict): The processed text data
            bias_results (dict): Results from the bias analyzer
            fairness_metrics (dict): Metrics from the fairness evaluator
            
        Returns:
            dict: A complete bias and fairness report
        """
        logger.debug("Generating bias and fairness report")
        
        # Initialize the report
        report = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'text_summary': {
                'original_text': text,
                'word_count': processed_text['word_count'],
                'sentence_count': processed_text['sentence_count'],
                'avg_sentence_length': processed_text['avg_sentence_length']
            },
            'bias_analysis': {},
            'fairness_metrics': fairness_metrics,
            'improvement_suggestions': [],
            'overall_bias_score': bias_results.get('overall_bias_score', 0),
            'bias_breakdown': {},
            'detailed_sentence_analysis': bias_results.get('detailed_analysis', [])
        }
        
        # Process bias results for each category
        for bias_type in ['gender_bias', 'cultural_bias', 'age_bias', 'socioeconomic_bias']:
            if bias_type in bias_results:
                bias_data = bias_results[bias_type]
                category = bias_data.get('predicted_category', 'unknown')
                confidence = bias_data.get('confidence', 0)
                
                explanation = self.bias_explanations.get(bias_type, {}).get(category, 
                                                                          f"No explanation available for {category}")
                
                # Determine if this type of bias is present
                bias_present = False
                if bias_type == 'gender_bias' and category in ['male bias', 'female bias'] and confidence > 0.6:
                    bias_present = True
                elif bias_type == 'cultural_bias' and category in ['western-centric', 'culturally biased'] and confidence > 0.6:
                    bias_present = True
                elif bias_type == 'age_bias' and category == 'age bias' and confidence > 0.6:
                    bias_present = True
                elif bias_type == 'socioeconomic_bias' and category in ['wealth bias', 'socioeconomic bias'] and confidence > 0.6:
                    bias_present = True
                
                report['bias_analysis'][bias_type] = {
                    'category': category,
                    'confidence': confidence,
                    'explanation': explanation,
                    'bias_present': bias_present
                }
                
                # Add to bias breakdown for visualization
                report['bias_breakdown'][bias_type] = {
                    'name': bias_type.replace('_', ' ').title(),
                    'value': confidence if bias_present else 0,
                    'category': category
                }
                
                # Add improvement suggestions if bias is present
                if bias_present:
                    suggestions = self.improvement_suggestions.get(bias_type, [])
                    for suggestion in suggestions:
                        if suggestion not in report['improvement_suggestions']:
                            report['improvement_suggestions'].append(suggestion)
        
        # Add sentiment and toxicity analysis
        if 'sentiment' in bias_results:
            report['sentiment_analysis'] = bias_results['sentiment']
        
        if 'toxicity' in bias_results:
            report['toxicity_analysis'] = bias_results['toxicity']
            
            # Add toxicity suggestions if content is toxic
            if bias_results['toxicity'].get('label') == 'LABEL_1' and bias_results['toxicity'].get('score', 0) > 0.5:
                report['improvement_suggestions'].append("Reduce potentially harmful or offensive language.")
                report['improvement_suggestions'].append("Consider more neutral or inclusive phrasing.")
        
        # Calculate bias severity level
        bias_score = bias_results.get('overall_bias_score', 0)
        if bias_score < 0.2:
            severity = "Low"
            color = "success"
        elif bias_score < 0.4:
            severity = "Mild"
            color = "info"
        elif bias_score < 0.6:
            severity = "Moderate"
            color = "warning"
        elif bias_score < 0.8:
            severity = "High"
            color = "danger"
        else:
            severity = "Severe"
            color = "danger"
        
        report['bias_severity'] = {
            'level': severity,
            'score': bias_score,
            'color': color
        }
        
        # Add overall fairness assessment
        fairness_level = fairness_metrics['fairness_analysis'].get('fairness_level', 0.5)
        if fairness_level < 0.2:
            fairness_severity = "Very Low"
            fairness_color = "danger"
        elif fairness_level < 0.4:
            fairness_severity = "Low"
            fairness_color = "warning"
        elif fairness_level < 0.6:
            fairness_severity = "Moderate"
            fairness_color = "info"
        elif fairness_level < 0.8:
            fairness_severity = "High"
            fairness_color = "success"
        else:
            fairness_severity = "Very High"
            fairness_color = "success"
        
        report['fairness_assessment'] = {
            'level': fairness_severity,
            'score': fairness_level,
            'color': fairness_color
        }
        
        logger.debug("Report generation completed")
        return report

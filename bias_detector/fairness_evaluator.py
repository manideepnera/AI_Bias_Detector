"""
Module for evaluating fairness of text using AIF360 metrics.
"""
import logging
import numpy as np
from aif360.datasets import BinaryLabelDataset
from aif360.metrics import BinaryLabelDatasetMetric, ClassificationMetric
import pandas as pd

logger = logging.getLogger(__name__)

class FairnessEvaluator:
    """Class for evaluating fairness metrics of analyzed text."""
    
    def __init__(self):
        """Initialize the fairness evaluator."""
        logger.debug("Initializing Fairness Evaluator")
    
    def evaluate(self, processed_text, bias_results):
        """
        Evaluate fairness metrics based on the processed text and bias analysis.
        
        Args:
            processed_text (dict): The processed text data
            bias_results (dict): Results from the bias analyzer
            
        Returns:
            dict: Fairness metrics and evaluations
        """
        logger.debug("Starting fairness evaluation")
        
        # Initialize metrics dictionary
        metrics = {
            'statistical_parity': None,
            'disparate_impact': None,
            'equal_opportunity_difference': None,
            'theil_index': None,
            'consistency': None,
            'counterfactual_fairness': 0,  # Simplified approximation
            'group_fairness_score': 0,
            'individual_fairness_score': 0,
            'fairness_analysis': {}
        }
        
        try:
            # Calculate simplified Statistical Parity based on bias probability
            gender_bias_level = 0
            if 'gender_bias' in bias_results and 'all_categories' in bias_results['gender_bias']:
                categories = bias_results['gender_bias']['all_categories']
                if 'male bias' in categories and 'female bias' in categories:
                    gender_bias_level = abs(categories.get('male bias', 0) - categories.get('female bias', 0))
            
            metrics['statistical_parity'] = 1 - gender_bias_level
            
            # Approximate Disparate Impact 
            # A value close to 1 indicates fairness
            if gender_bias_level > 0:
                metrics['disparate_impact'] = min(
                    bias_results['gender_bias']['all_categories'].get('male bias', 0.5) / 
                    max(bias_results['gender_bias']['all_categories'].get('female bias', 0.5), 0.001),
                    bias_results['gender_bias']['all_categories'].get('female bias', 0.5) / 
                    max(bias_results['gender_bias']['all_categories'].get('male bias', 0.5), 0.001)
                )
            else:
                metrics['disparate_impact'] = 1.0
                
            # Clamp disparate impact between 0 and 1
            metrics['disparate_impact'] = max(0, min(1, metrics['disparate_impact']))
            
            # Simplified Equal Opportunity Difference
            metrics['equal_opportunity_difference'] = 1 - gender_bias_level
            
            # Consistency score based on toxicity and sentiment consistency
            detailed = bias_results.get('detailed_analysis', [])
            if detailed:
                sentiment_scores = [d.get('sentiment', {}).get('score', 0.5) for d in detailed if 'sentiment' in d]
                toxicity_scores = [d.get('toxicity', {}).get('score', 0.1) for d in detailed if 'toxicity' in d]
                
                if sentiment_scores:
                    sentiment_std = np.std(sentiment_scores)
                    metrics['consistency'] = 1 - min(1, sentiment_std * 2)  # Lower std means higher consistency
                else:
                    metrics['consistency'] = 0.5
            else:
                metrics['consistency'] = 0.5
            
            # Calculate Theil Index as a measure of inequality
            # For simplicity, we'll use bias category distributions
            category_distributions = []
            for bias_type in ['gender_bias', 'cultural_bias', 'age_bias', 'socioeconomic_bias']:
                if bias_type in bias_results and 'all_categories' in bias_results[bias_type]:
                    values = list(bias_results[bias_type]['all_categories'].values())
                    if values:
                        category_distributions.extend(values)
            
            if category_distributions:
                # Theil index calculation
                mean = np.mean(category_distributions)
                if mean > 0:
                    theil_components = [(x / mean) * np.log(x / mean) if x > 0 else 0 for x in category_distributions]
                    metrics['theil_index'] = np.sum(theil_components) / len(category_distributions)
                else:
                    metrics['theil_index'] = 0
            else:
                metrics['theil_index'] = 0
            
            # Approximate Counterfactual Fairness
            # Higher value means better fairness
            metrics['counterfactual_fairness'] = 1 - bias_results.get('overall_bias_score', 0)
            
            # Calculate overall fairness scores
            group_metrics = [
                metrics['statistical_parity'] if metrics['statistical_parity'] is not None else 0.5,
                metrics['disparate_impact'] if metrics['disparate_impact'] is not None else 0.5,
                metrics['equal_opportunity_difference'] if metrics['equal_opportunity_difference'] is not None else 0.5
            ]
            
            individual_metrics = [
                metrics['consistency'] if metrics['consistency'] is not None else 0.5,
                metrics['counterfactual_fairness']
            ]
            
            metrics['group_fairness_score'] = np.mean(group_metrics)
            metrics['individual_fairness_score'] = np.mean(individual_metrics)
            
            # Overall fairness analysis
            fairness_level = (metrics['group_fairness_score'] + metrics['individual_fairness_score']) / 2
            
            if fairness_level >= 0.8:
                fairness_verdict = "Highly Fair"
                improvement_areas = "The content demonstrates strong fairness principles."
            elif fairness_level >= 0.6:
                fairness_verdict = "Moderately Fair"
                improvement_areas = "The content is generally fair but could be improved."
            elif fairness_level >= 0.4:
                fairness_verdict = "Neutral"
                improvement_areas = "The content shows some bias that should be addressed."
            elif fairness_level >= 0.2:
                fairness_verdict = "Potentially Biased"
                improvement_areas = "The content contains significant bias that needs correction."
            else:
                fairness_verdict = "Highly Biased"
                improvement_areas = "The content demonstrates strong systematic bias that must be addressed."
            
            metrics['fairness_analysis'] = {
                'fairness_level': fairness_level,
                'verdict': fairness_verdict,
                'improvement_areas': improvement_areas
            }
            
            logger.debug(f"Fairness evaluation completed. Overall fairness level: {fairness_level:.2f}")
            
        except Exception as e:
            logger.error(f"Error in fairness evaluation: {str(e)}", exc_info=True)
            metrics['fairness_analysis'] = {
                'fairness_level': 0.5,
                'verdict': "Evaluation Error",
                'improvement_areas': f"An error occurred during evaluation: {str(e)}"
            }
        
        return metrics

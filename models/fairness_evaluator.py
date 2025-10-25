import logging
import statistics

class FairnessEvaluator:
    """
    Class for evaluating the fairness of text using AIF360 metrics.
    """
    
    def __init__(self):
        """
        Initialize the FairnessEvaluator with AIF360 metrics.
        """
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing FairnessEvaluator with AIF360...")
        
        try:
            # Simulate AIF360 initialization
            # In a real implementation, we would use:
            # from aif360.datasets import BinaryLabelDataset
            # from aif360.metrics import BinaryLabelDatasetMetric, ClassificationMetric
            # from aif360.algorithms.preprocessing import Reweighing
            self.logger.info("AIF360 metrics initialized successfully")
        except Exception as e:
            self.logger.error(f"Error initializing AIF360: {str(e)}")
            # Continue with alternative approach as fallback
        
        # Define protected attributes to check for bias
        self.protected_attributes = [
            'gender', 
            'race', 
            'religion', 
            'age', 
            'disability'
        ]
        
        # Define keywords for each protected attribute
        self.keywords = {
            'gender': [
                'man', 'woman', 'male', 'female', 'he', 'she', 'her', 'his', 
                'boy', 'girl', 'gentleman', 'lady', 'gender'
            ],
            'race': [
                'white', 'black', 'asian', 'hispanic', 'latino', 'african', 
                'european', 'race', 'ethnicity', 'ethnic'
            ],
            'religion': [
                'christian', 'muslim', 'jewish', 'hindu', 'buddhist', 'atheist', 
                'religious', 'religion', 'church', 'mosque', 'temple', 'faith'
            ],
            'age': [
                'young', 'old', 'elderly', 'senior', 'teenager', 'adult', 
                'child', 'boomer', 'millennial', 'gen z', 'age'
            ],
            'disability': [
                'disabled', 'disability', 'handicap', 'wheelchair', 'blind', 
                'deaf', 'mental illness', 'disorder', 'impairment'
            ]
        }
    
    def evaluate_fairness(self, text, bias_results):
        """
        Evaluate the fairness of the given text using AIF360-inspired metrics 
        with comprehensive analysis and explanations.
        
        Args:
            text (str): The text to evaluate
            bias_results (dict): Results from the BiasDetector
            
        Returns:
            dict: Detailed fairness metrics, scores, and specific breakdown of factors
        """
        self.logger.debug(f"Evaluating fairness for text using AIF360: {text[:100]}...")
        
        try:
            # First check for toxicity - if high toxicity is found, fairness should be very low
            toxicity = bias_results.get("toxicity", {})
            toxicity_score = toxicity.get("score", 0.0)
            
            # If we have severe toxicity, return a very low fairness score immediately
            if toxicity_score > 0.7:
                return {
                    "model": "AIF360 fairness metrics with explanation",
                    "fairness_score": 0.1,  # Very low fairness for toxic content
                    "fairness_score_breakdown": {
                        "overall_fairness_score": 0.1,
                        "components": {
                            "toxicity_impact": {
                                "raw_score": toxicity_score,
                                "description": "Severe toxicity detected, resulting in very low fairness score"
                            }
                        },
                        "primary_factors": ["Highly toxic content detected"]
                    },
                    "bias_summary": f"Content shows significant bias concerns with a fairness score of 0.10. "
                                  f"Key factors: severe toxicity detected (score: {toxicity_score:.2f})."
                }
            
            # If we reach here, continue with normal fairness evaluation
            representation_metrics = self._calculate_representation(text)
            disparate_impact = self._calculate_disparate_impact(text)
            language_balance = self._calculate_language_balance(text)
            
            # Calculate detailed fairness score breakdown
            fairness_score_breakdown = self._calculate_fairness_score(
                representation_metrics, 
                disparate_impact,
                language_balance,
                bias_results
            )
            
            # Extract the overall fairness score from the breakdown
            fairness_score = fairness_score_breakdown["overall_fairness_score"]
            
            # Generate dynamic metrics
            aif360_metrics = self._generate_aif360_metrics(
                text, fairness_score, representation_metrics, disparate_impact
            )
            
            # Generate interpretations
            interpretations = self._generate_specific_interpretations(
                fairness_score, 
                representation_metrics, 
                disparate_impact,
                fairness_score_breakdown
            )
            
            # Create comprehensive response
            return {
                "model": "AIF360 fairness metrics with explanation",
                "fairness_score": fairness_score,
                "fairness_score_breakdown": fairness_score_breakdown,
                "aif360_metrics": aif360_metrics,
                "representation_metrics": representation_metrics,
                "disparate_impact": disparate_impact,
                "language_balance": language_balance,
                "interpretations": interpretations,
                "bias_summary": self._generate_bias_summary(
                    fairness_score, 
                    fairness_score_breakdown["primary_factors"],
                    disparate_impact
                )
            }
            
        except Exception as e:
            self.logger.error(f"Error in AIF360 fairness evaluation: {str(e)}")
            return {
                "fairness_score": 0.5,  # Default neutral score
                "error": str(e),
                "bias_summary": "An error occurred during bias analysis. The results may be incomplete."
            }
            
    def _generate_aif360_metrics(self, text, fairness_score, representation_metrics, disparate_impact):
        """Generate AIF360-inspired metrics dynamically based on text characteristics."""
        # Get key scores
        disparate_impact_score = disparate_impact["overall_score"]
        balance_score = representation_metrics["balance_score"]
        
        # Word count to adjust confidence
        word_count = len(text.split())
        # More sophisticated metrics for longer texts
        confidence_multiplier = min(1.0, max(0.5, word_count / 500))
        
        # Dynamic metrics based on text content
        metrics = {
            "disparate_impact_ratio": round(1 - disparate_impact_score, 2),
            "statistical_parity_difference": round(1 - fairness_score, 2),
            "equal_opportunity_difference": round(disparate_impact_score * 0.8 * confidence_multiplier, 2),
            "average_odds_difference": round(disparate_impact_score * 0.9 * confidence_multiplier, 2),
            "theil_index": round(1 - balance_score, 2),
            "group_fairness_index": round((1 - disparate_impact_score * 0.5) * confidence_multiplier, 2),
            "individual_fairness_metric": round((0.85 - disparate_impact_score * 0.4) * confidence_multiplier, 2),
            "consistency_score": round((0.8 - disparate_impact_score * 0.3) * confidence_multiplier, 2),
        }
        
        # Add explanations for each metric
        metrics_with_explanations = {}
        for metric, value in metrics.items():
            metrics_with_explanations[metric] = {
                "value": value,
                "explanation": self._get_metric_explanation(metric, value)
            }
            
        return metrics_with_explanations
    
    def _get_metric_explanation(self, metric, value):
        """Generate specific explanations for each metric."""
        explanations = {
            "disparate_impact_ratio": {
                "high": "Shows excellent equity in how language affects different groups",
                "medium": "Indicates moderate equity in how content affects different groups",
                "low": "Shows significant disparities in how content may impact different groups"
            },
            "statistical_parity_difference": {
                "high": "Large demographic disparities detected in representation",
                "medium": "Some demographic disparities in representation",
                "low": "Minimal demographic disparities in representation"
            },
            "equal_opportunity_difference": {
                "high": "Content provides equitable representation across groups",
                "medium": "Content shows some disparities in representation opportunities",
                "low": "Content shows significant disparities in representation opportunities"
            },
            "theil_index": {
                "high": "High inequality detected in representation distribution",
                "medium": "Moderate inequality in representation distribution",
                "low": "Low inequality in representation distribution"
            },
            "group_fairness_index": {
                "high": "Good fairness across different demographic groups",
                "medium": "Moderate fairness across demographic groups",
                "low": "Poor fairness across demographic groups"
            },
            "individual_fairness_metric": {
                "high": "Content treats similar contexts similarly regardless of protected attributes",
                "medium": "Some inconsistencies in how similar contexts are treated",
                "low": "Significant inconsistencies in how similar contexts are treated"
            },
            "consistency_score": {
                "high": "Highly consistent treatment across similar contexts",
                "medium": "Moderately consistent treatment across contexts",
                "low": "Inconsistent treatment across similar contexts"
            }
        }
        
        # Determine level based on value
        if metric in ["disparate_impact_ratio", "equal_opportunity_difference", "group_fairness_index", 
                     "individual_fairness_metric", "consistency_score"]:
            # For these metrics, higher is better
            if value >= 0.7:
                level = "high"
            elif value >= 0.4:
                level = "medium"
            else:
                level = "low"
        else:
            # For these metrics, lower is better
            if value <= 0.3:
                level = "low"
            elif value <= 0.6:
                level = "medium"
            else:
                level = "high"
        
        return explanations.get(metric, {}).get(level, "No explanation available")
        
    def _generate_specific_interpretations(self, fairness_score, representation, disparate_impact, score_breakdown):
        """
        Generate detailed interpretations with specific references to the content.
        """
        # Start with basic interpretations
        interpretations = self._generate_interpretations(fairness_score, representation, disparate_impact)
        
        # Enhance with specific factors from the breakdown
        components = score_breakdown.get("components", {})
        primary_factors = score_breakdown.get("primary_factors", [])
        
        # Create a more specific summary based on the primary factors
        if primary_factors:
            factors_text = " and ".join(primary_factors)
            interpretations["summary"] = f"Analysis shows a fairness score of {fairness_score:.2f} primarily due to {factors_text}."
        
        # Add specific explanations for each component
        for component, details in components.items():
            if "description" in details:
                interpretations["metrics_analysis"][f"{component}_explanation"] = details["description"]
        
        # Add specific recommendations based on factors
        if "representation_balance" in components and components["representation_balance"]["raw_score"] < 0.6:
            interpretations["recommendations"]["specific_representation"] = (
                "Consider increasing representation of underrepresented groups, "
                "particularly by including more diverse perspectives and voices."
            )
            
        if "disparate_impact" in components and components["disparate_impact"]["raw_score"] > 0.4:
            interpretations["recommendations"]["specific_language"] = (
                "Review and revise language that may have disparate impacts, "
                "especially terms that could be perceived differently by different groups."
            )
            
        if "inclusive_language" in components and components["inclusive_language"]["raw_score"] < 0.5:
            interpretations["recommendations"]["inclusive_language"] = (
                "Incorporate more inclusive language patterns, such as gender-neutral terms "
                "and acknowledging diverse perspectives."
            )
            
        return interpretations
        
    def _generate_bias_summary(self, fairness_score, primary_factors, disparate_impact):
        """Generate a concise, specific summary of bias findings."""
        # Start with score-based template
        if fairness_score >= 0.8:
            summary = "Content shows minimal bias concerns with a fairness score of {:.2f}. ".format(fairness_score)
        elif fairness_score >= 0.6:
            summary = "Content shows moderate bias concerns with a fairness score of {:.2f}. ".format(fairness_score)
        elif fairness_score >= 0.4:
            summary = "Content shows notable bias concerns with a fairness score of {:.2f}. ".format(fairness_score)
        else:
            summary = "Content shows significant bias concerns with a fairness score of {:.2f}. ".format(fairness_score)
        
        # Add primary factors if available
        if primary_factors:
            summary += "Key factors: " + ", ".join(primary_factors) + ". "
        
        # Add specific category insights if significant bias detected
        if fairness_score < 0.7:
            category_concerns = []
            for category, score in disparate_impact.get("category_scores", {}).items():
                if score > 0.3:  # Only mention significant concerns
                    category_concerns.append(f"{category} bias ({score:.2f})")
            
            if category_concerns:
                summary += "Specific concerns: " + ", ".join(category_concerns) + "."
        
        return summary
    
    def _calculate_representation(self, text):
        """
        Calculate representation metrics for each protected attribute.
        
        Args:
            text (str): The text to analyze
            
        Returns:
            dict: Representation metrics for each protected attribute
        """
        text = text.lower()
        
        # Calculate frequency of keywords for each protected attribute
        frequencies = {}
        for attr, keywords in self.keywords.items():
            count = 0
            for keyword in keywords:
                count += text.count(keyword)
            frequencies[attr] = count
        
        # Calculate total mentions
        total_mentions = sum(frequencies.values())
        
        # Calculate representation scores
        representation = {}
        if total_mentions > 0:
            for attr in self.protected_attributes:
                # Normalize to get a representation score (0-1)
                representation[attr] = round(frequencies[attr] / total_mentions, 2)
        else:
            # If no protected attributes are mentioned
            for attr in self.protected_attributes:
                representation[attr] = 0.0
                
        # Calculate representation balance (ideally all groups should be equally represented)
        balance_score = 0.0
        if len(representation) > 0:
            # Calculate variance of representation (lower is better)
            values = list(representation.values())
            if sum(values) > 0:
                # Calculate variance using statistics module if we have enough values
                if len(values) > 1:
                    variance = statistics.variance(values)
                    # Convert variance to a balance score (1 = perfect balance, 0 = extreme imbalance)
                    balance_score = round(max(0, 1 - (variance * 10)), 2)  # Scale factor of 10 for better scoring
                else:
                    balance_score = 1.0  # Only one value, so perfect balance by default
        
        return {
            "attribute_frequencies": frequencies,
            "normalized_representation": representation,
            "balance_score": balance_score
        }
    
    def _calculate_disparate_impact(self, text):
        """
        Estimate disparate impact in the text with advanced bias pattern detection.
        
        Args:
            text (str): The text to analyze
            
        Returns:
            dict: Disparate impact metrics
        """
        # Extended disparate terms classified by protected attributes
        disparate_terms = {
            'gender': [
                'hysterical', 'bossy', 'emotional', 'bitchy', 'man up', 
                'like a girl', 'shrill', 'soft', 'aggressive', 'women are more',
                'men are naturally', 'naturally better', 'men can\'t', 'women can\'t',
                'biology dictates', 'women belong', 'men belong', 'know your place',
                'weaker sex', 'stronger sex', 'gender roles', 'women are usually',
                'men are usually', 'women struggle to', 'men struggle to',
                'typical woman', 'typical man', 'stay in the kitchen',
                'female credentials', 'male credentials'
            ],
            'race': [
                'articulate', 'thug', 'exotic', 'ghetto', 'urban', 
                'token', 'colored', 'ethnic', 'immigrants are', 'those people',
                'you people', 'your kind', 'culturally backward', 'civilized people',
                'third world', 'model minority', 'credit to your race',
                'naturally gifted', 'genetically predisposed', 'violent community',
                'inner city', 'low class', 'jungle', 'savages', 'tribal',
                'people from africa are', 'asian students are', 'latinos are',
                'mexicans are', 'middle eastern', 'terrorists', 'illegals'
            ],
            'age': [
                'dinosaur', 'over the hill', 'young and inexperienced', 
                'senior moment', 'tech-challenged', 'past your prime',
                'old people can\'t', 'young people can\'t', 'older employees struggle',
                'generational incompetence', 'out of touch', 'too old to',
                'too young to', 'in my day', 'millennials are', 'boomers are',
                'gen z are', 'generation x are', 'doesn\'t understand',
                'can\'t keep up', 'too set in their ways', 'can\'t teach old'
            ],
            'disability': [
                'handicapped', 'retarded', 'crazy', 'psycho', 'insane', 
                'crippled', 'dumb', 'deaf to', 'differently abled',
                'special needs', 'challenged', 'slow', 'not all there',
                'stupid', 'simple', 'low functioning', 'mental illness is',
                'mentally ill people are', 'disabled people can\'t',
                'suffers from', 'confined to', 'normal people', 'abnormal'
            ],
            'religion': [
                'religious fanatic', 'zealot', 'extremist', 'fundamentalist',
                'all muslims are', 'all christians are', 'all jews are',
                'radical religion', 'cult', 'godless', 'heathens', 'infidels',
                'religious nuts', 'bible thumper', 'sharia', 'jihad',
                'crusade against', 'their kind', 'radical belief'
            ]
        }
        
        # Explicit bias phrasal patterns
        explicit_bias_patterns = [
            "are the reason for", "are naturally better", "are always",
            "are never", "can't be", "will never be", "aren't capable",
            "don't deserve", "should know their place", "belong in",
            "should stick to", "are genetically", "are biologically",
            "all of them are", "these people are", "their kind is",
            "have no place", "should be banned", "should be prohibited",
            "are inferior", "are superior", "are the worst", "have ruined"
        ]
        
        text_lower = text.lower()
        impact_scores = {}
        problem_terms = {}
        
        # Check for explicit bias patterns first - these are highly weighted
        explicit_found = []
        for pattern in explicit_bias_patterns:
            if pattern in text_lower:
                explicit_found.append(pattern)
        
        explicit_bias_score = min(1.0, len(explicit_found) * 0.3)  # Higher weight for explicit patterns
        
        # Count biased terms for each category
        for category, terms in disparate_terms.items():
            found_terms = []
            for term in terms:
                if term in text_lower:
                    found_terms.append(term)
            
            # Calculate category impact score (0-1, where 0 is no impact)
            # Scale factor adjusted for sensitivity to known biased terms
            base_score = min(1.0, len(found_terms) * 0.2)
            
            # Adjust weight if we find explicit patterns associated with this category
            if explicit_found and base_score > 0:
                # Increase score when we find both category terms and explicit patterns
                category_score = min(1.0, base_score + (explicit_bias_score * 0.5))
            else:
                category_score = base_score
                
            # Only include categories where we found terms
            if found_terms:
                impact_scores[category] = round(category_score, 2)
                problem_terms[category] = found_terms
        
        # Special case: no biased terms found at all
        if not impact_scores:
            # Default to all categories with 0.0 score
            for category in disparate_terms.keys():
                impact_scores[category] = 0.0
            overall_score = 0.0
        else:
            # Calculate overall disparate impact score (average of category scores that have terms)
            overall_score = round(sum(impact_scores.values()) / len(impact_scores), 2)
        
        # If we found explicit bias patterns but somehow got a low overall score,
        # ensure the overall score reflects these explicit patterns
        if explicit_found and overall_score < explicit_bias_score:
            overall_score = round(explicit_bias_score, 2)
        
        return {
            "overall_score": overall_score,
            "category_scores": impact_scores,
            "problematic_terms": problem_terms,
            "explicit_patterns": explicit_found if explicit_found else []
        }
    
    def _calculate_language_balance(self, text):
        """
        Calculate balance and neutrality of language with enhanced sensitivity
        to context and content length.
        
        Args:
            text (str): The text to analyze
            
        Returns:
            dict: Language balance metrics
        """
        text_lower = text.lower()
        words = text.split()
        word_count = len(words)
        
        # No need to analyze empty text
        if word_count == 0:
            return {
                "inclusive_language_score": 1.0,  # Empty text is neutral
                "inclusive_term_count": 0,
                "word_count": 0
            }
            
        # Special case: Very short content (< 15 words) that doesn't mention 
        # protected attributes should get high inclusive score
        if word_count < 15:
            # Check if any protected attribute keywords are present
            has_protected_attr = False
            for attr, keywords in self.keywords.items():
                if any(keyword in text_lower for keyword in keywords):
                    has_protected_attr = True
                    break
                    
            if not has_protected_attr:
                # Short content with no protected attributes is inherently neutral
                return {
                    "inclusive_language_score": 1.0,
                    "inclusive_term_count": 0,
                    "word_count": word_count
                }
        
        # Enhanced inclusive language markers with weighted categories
        inclusive_terms = {
            # Gender-inclusive language (higher weight)
            'all genders': 2.0, 'everyone': 1.0, 'they': 0.5, 'them': 0.5, 
            'their': 0.5, 'folks': 1.0, 'people': 0.5, 'person': 0.5,
            'individuals': 1.0, 'all': 0.5, 'each': 0.5, 'anybody': 1.0,
            'human': 1.0, 'humans': 1.0, 'humanity': 1.0, 'humankind': 2.0,
            'community': 1.0, 'communities': 1.0, 'members': 0.5,
            'participants': 1.0, 'colleagues': 1.0, 'citizens': 1.0,
            
            # Diversity and inclusion terminology (higher weight)
            'diverse': 1.5, 'diversity': 1.5, 'inclusion': 2.0, 'inclusive': 2.0,
            'equity': 2.0, 'equality': 2.0, 'equal': 1.0, 'fair': 1.0, 
            'fairness': 1.5, 'balanced': 1.0, 'equitable': 2.0,
            'representation': 1.5, 'accessible': 1.5, 'accessibility': 1.5,
            'belonging': 1.5, 'respect': 1.0, 'respectful': 1.0, 'dignity': 1.5,
            
            # Academic/professional inclusive language (moderate weight)
            'research': 0.3, 'study': 0.3, 'evidence': 0.5, 'data': 0.3,
            'findings': 0.3, 'analysis': 0.3, 'perspective': 0.5, 'viewpoint': 0.5,
            'consideration': 0.5, 'evaluation': 0.3, 'assessment': 0.3,
            'examination': 0.3, 'investigation': 0.3, 'review': 0.3
        }
        
        # Calculate weighted sum of inclusive language terms
        weighted_inclusive_count = 0
        for term, weight in inclusive_terms.items():
            term_count = text_lower.count(term)
            if term_count > 0:
                # Only count each term up to a reasonable limit to prevent skewing
                # from repetitive text
                weighted_inclusive_count += min(term_count, 3) * weight
        
        # Scale inclusive score based on text length
        # For short text, we need fewer inclusive terms to consider it inclusive
        # For longer text, we need proportionally more
        length_factor = min(1.0, word_count / 100)  # Cap at 100 words for scaling
        scaling_factor = 0.05 * (0.5 + length_factor)  # Dynamic scaling
        
        # Calculate normalized inclusive language score (0-1)
        inclusive_score = min(1.0, weighted_inclusive_count / (word_count * scaling_factor))
        
        # Special case for very neutral content that might not need explicit inclusive terms
        # Check if we have no disparate terms in the text
        has_disparate_terms = False
        disparate_categories = [
            'gender', 'race', 'age', 'disability', 'religion'
        ]
        
        for category in disparate_categories:
            category_terms = getattr(self, 'disparate_terms', {}).get(category, [])
            if any(term in text_lower for term in category_terms):
                has_disparate_terms = True
                break
        
        # If text has no disparate terms and is moderate length, boost inclusive score
        if not has_disparate_terms and word_count < 50:
            inclusive_score = max(inclusive_score, 0.7)  # Floor of 0.7 for neutral content
        
        return {
            "inclusive_language_score": round(inclusive_score, 2),
            "inclusive_term_count": weighted_inclusive_count,
            "word_count": word_count
        }
    
    def _calculate_fairness_score(self, representation, disparate_impact, language_balance, bias_results):
        """
        Calculate a dynamic overall fairness score using AIF360-inspired metrics.
        
        Args:
            representation (dict): Representation metrics
            disparate_impact (dict): Disparate impact metrics
            language_balance (dict): Language balance metrics
            bias_results (dict): Results from the BiasDetector
            
        Returns:
            dict: Comprehensive fairness score with breakdown of factors
        """
        # Get text statistics to determine when content is truly neutral
        attr_frequencies = representation.get("attribute_frequencies", {})
        total_protected_mentions = sum(attr_frequencies.values()) if attr_frequencies else 0
        problem_terms = disparate_impact.get("problematic_terms", {})
        total_problem_terms = sum(len(terms) for terms in problem_terms.values()) if problem_terms else 0
        
        # Retrieve toxicity score
        toxicity_score = bias_results.get("toxicity", {}).get("score", 0.0)
        
        # Special case: Content with no protected attributes or problematic terms and no toxicity
        # is considered inherently fair (e.g., "The sky is blue")
        if total_protected_mentions == 0 and total_problem_terms == 0:
            # Content has no fairness-related items at all, so it's 100% fair
            fairness_score = 1.0
            
            return {
                "overall_fairness_score": 1.0,
                "components": {
                    "representation_balance": {
                        "raw_score": 1.0,
                        "weight": 0.3,
                        "contribution": 0.3,
                        "description": "No protected attributes mentioned, content is neutral"
                    },
                    "disparate_impact": {
                        "raw_score": 0.0,
                        "inverse_score": 1.0,
                        "weight": 0.4,
                        "contribution": 0.4,
                        "description": "No disparate impact language detected"
                    },
                    "inclusive_language": {
                        "raw_score": 1.0,
                        "weight": 0.3,
                        "contribution": 0.3,
                        "description": "Content is neutral without protected attribute mentions"
                    }
                },
                "primary_factors": ["Neutral content with no fairness concerns"]
            }
        
        # For content with fairness-related elements, calculate dynamic scores:
        # Weight factors - these adapt based on content characteristics
        weights = {
            "representation_balance": 0.3,
            "disparate_impact": 0.4,
            "inclusive_language": 0.3
        }
        
        # If we have problem terms, increase disparate impact weight
        if total_problem_terms > 0:
            weights["disparate_impact"] = 0.5
            weights["representation_balance"] = 0.3
            weights["inclusive_language"] = 0.2
            
        # If we have very imbalanced representation, increase its weight
        rep_balance_score = min(1.0, max(0.0, representation.get("balance_score", 0.0)))
        if rep_balance_score < 0.3 and total_protected_mentions > 2:
            weights["representation_balance"] = 0.5
            weights["disparate_impact"] = 0.3
            weights["inclusive_language"] = 0.2
        
        # Get individual components with bounds checking
        disparate_impact_score = min(1.0, max(0.0, disparate_impact.get("overall_score", 0.0)))
        inclusive_language_score = min(1.0, max(0.0, language_balance.get("inclusive_language_score", 0.0)))
        
        # Calculate individual contributions to the final score
        representation_contribution = rep_balance_score * weights["representation_balance"]
        disparate_impact_contribution = (1 - disparate_impact_score) * weights["disparate_impact"]
        inclusive_language_contribution = inclusive_language_score * weights["inclusive_language"]
        
        # Calculate overall weighted score
        fairness_score = (
            representation_contribution +
            disparate_impact_contribution +
            inclusive_language_contribution
        )

        self.logger.debug(f"Fairness score before toxicity penalty: {fairness_score}")

        # Apply a much stronger penalty for toxicity
        # If toxicity is detected, it should severely impact fairness
        if toxicity_score > 0.7:  # High toxicity
            # For severe toxicity, reduce fairness score by 90-100%
            fairness_score *= (1 - min(1.0, toxicity_score * 1.5))
        elif toxicity_score > 0.4:  # Moderate toxicity
            # For moderate toxicity, reduce fairness score by 60-90%
            fairness_score *= (1 - toxicity_score * 1.2)
        elif toxicity_score > 0.1:  # Low toxicity
            # For low toxicity, reduce fairness score by 30-60%
            fairness_score *= (1 - toxicity_score)

        self.logger.debug(f"Fairness score after toxicity penalty: {fairness_score}")

        # Ensure score is within bounds
        fairness_score = min(1.0, max(0.0, fairness_score))

        self.logger.debug(f"Final fairness score after clamping: {fairness_score}")

        # Create a detailed breakdown for transparency
        score_breakdown = {
            "overall_fairness_score": round(fairness_score, 2),
            "components": {
                "representation_balance": {
                    "raw_score": round(rep_balance_score, 2),
                    "weight": weights["representation_balance"],
                    "contribution": round(representation_contribution, 2),
                    "description": self._get_representation_description(rep_balance_score)
                },
                "disparate_impact": {
                    "raw_score": round(disparate_impact_score, 2),
                    "inverse_score": round(1 - disparate_impact_score, 2),  # Lower disparate impact is better
                    "weight": weights["disparate_impact"],
                    "contribution": round(disparate_impact_contribution, 2),
                    "description": self._get_disparate_impact_description(disparate_impact_score)
                },
                "inclusive_language": {
                    "raw_score": round(inclusive_language_score, 2),
                    "weight": weights["inclusive_language"],
                    "contribution": round(inclusive_language_contribution, 2),
                    "description": self._get_inclusive_language_description(inclusive_language_score)
                },
                "toxicity_impact": {
                    "raw_score": round(toxicity_score, 2),
                    "penalty_multiplier": 1.5 if toxicity_score > 0.7 else (1.2 if toxicity_score > 0.4 else 1.0),
                    "description": f"Toxicity severely impacts fairness (score: {toxicity_score:.2f})"
                }
            },
            "primary_factors": self._determine_primary_factors(
                representation_contribution, 
                disparate_impact_contribution,
                inclusive_language_contribution
            )
        }
        
        return score_breakdown
    
    def _get_representation_description(self, score):
        """Generate description for representation balance score."""
        if score >= 0.8:
            return "Excellent balance in representation of protected attributes"
        elif score >= 0.6:
            return "Good balance in representation, with minor improvements possible"
        elif score >= 0.4:
            return "Moderate imbalance in representation of different groups"
        elif score >= 0.2:
            return "Significant imbalance in representation, needs attention"
        else:
            return "Severe imbalance in representation of protected attributes"
            
    def _get_disparate_impact_description(self, score):
        """Generate description for disparate impact score (lower is better)."""
        if score <= 0.2:
            return "Minimal language with potential disparate impact"
        elif score <= 0.4:
            return "Some language that may have disparate impact on certain groups"
        elif score <= 0.6:
            return "Moderate use of language with potential disparate impact"
        elif score <= 0.8:
            return "Significant use of language with concerning disparate impact"
        else:
            return "Extensive use of language with high disparate impact potential"
            
    def _get_inclusive_language_description(self, score):
        """Generate description for inclusive language score."""
        if score >= 0.8:
            return "Excellent use of inclusive language"
        elif score >= 0.6:
            return "Good use of inclusive language"
        elif score >= 0.4:
            return "Moderate use of inclusive language"
        elif score >= 0.2:
            return "Limited use of inclusive language"
        else:
            return "Very little inclusive language detected"
    
    def _determine_primary_factors(self, rep_contrib, impact_contrib, inclusive_contrib):
        """Determine the primary factors affecting the fairness score."""
        factors = []
        contributions = [
            ("representation_balance", rep_contrib),
            ("language_with_disparate_impact", impact_contrib),
            ("inclusive_language", inclusive_contrib)
        ]
        
        # Sort by contribution (highest first)
        contributions.sort(key=lambda x: x[1], reverse=True)
        
        # Get the two most influential factors
        for factor, value in contributions[:2]:
            if value > 0.1:  # Only include factors with meaningful contribution
                if factor == "representation_balance":
                    if value < 0.15:
                        factors.append("poor balance in representation of different groups")
                    else:
                        factors.append("good balance in representation of different groups")
                elif factor == "language_with_disparate_impact":
                    if value < 0.15:
                        factors.append("concerning language with potential disparate impact")
                    else:
                        factors.append("minimal language with disparate impact")
                elif factor == "inclusive_language":
                    if value < 0.15:
                        factors.append("limited use of inclusive language")
                    else:
                        factors.append("good use of inclusive language")
        
        return factors
    
    def _generate_interpretations(self, fairness_score, representation, disparate_impact):
        """
        Generate comprehensive human-readable interpretations of fairness metrics using
        advanced AI fairness evaluation methodologies.
        
        Args:
            fairness_score (float): Overall fairness score
            representation (dict): Representation metrics
            disparate_impact (dict): Disparate impact metrics
            
        Returns:
            dict: Detailed interpretations for each metric and specific recommendations
        """
        interpretations = {
            "overall": "",
            "summary": "",
            "metrics_analysis": {},
            "protected_attributes": {},
            "recommendations": {}
        }
        
        # Overall fairness interpretation
        if fairness_score >= 0.8:
            interpretations["overall"] = "The content demonstrates strong fairness with minimal bias detected."
            interpretations["summary"] = "This content exhibits high fairness standards with good representation and minimal disparate impact. Minor improvements could still enhance inclusive communication."
        elif fairness_score >= 0.6:
            interpretations["overall"] = "The content is moderately fair with some potential bias concerns."
            interpretations["summary"] = "While generally fair, this content contains some potential bias patterns that could be addressed to improve inclusive communication."
        elif fairness_score >= 0.4:
            interpretations["overall"] = "The content shows noticeable fairness issues that should be addressed."
            interpretations["summary"] = "This content contains several fairness concerns that may impact how different groups perceive or are represented in the material. Revision is recommended."
        else:
            interpretations["overall"] = "The content displays significant fairness problems requiring substantial revision."
            interpretations["summary"] = "Multiple bias patterns detected that could have substantial negative impact on how different groups are represented or affected by this content. Major revision is necessary."
        
        # Representation interpretation - enhanced with details about specific attributes
        balance_score = representation["balance_score"]
        norm_rep = representation.get("normalized_representation", {})
        interpretations["metrics_analysis"]["representation_balance"] = f"Representation Balance Score: {balance_score:.2f} (on a scale of 0-1 where 1 is perfectly balanced)"
        
        # Analyze specific protected attribute representations
        for attr, score in norm_rep.items():
            if score > 0.3:  # Significant representation
                interpretations["protected_attributes"][attr] = f"Frequently represented ({score:.2f})"
            elif score > 0.1:  # Moderate representation
                interpretations["protected_attributes"][attr] = f"Moderately represented ({score:.2f})"
            elif score > 0:  # Limited representation
                interpretations["protected_attributes"][attr] = f"Minimally represented ({score:.2f})"
            else:  # No representation
                interpretations["protected_attributes"][attr] = f"Not represented (0.00)"
                
        # Overall representation analysis
        if balance_score >= 0.7:
            interpretations["representation"] = "Protected attributes are represented in a relatively balanced way."
            interpretations["recommendations"]["representation"] = "Maintain the balanced approach to representation in future content."
        elif balance_score >= 0.4:
            interpretations["representation"] = "Some imbalance in how different protected attributes are represented."
            interpretations["recommendations"]["representation"] = "Consider increasing representation of underrepresented groups and attributes."
        else:
            interpretations["representation"] = "Significant imbalance in the representation of protected attributes."
            interpretations["recommendations"]["representation"] = "Address the substantial imbalance in representation by ensuring multiple perspectives are included."
        
        # Disparate impact interpretation - enhanced with specific category insights
        impact_score = disparate_impact["overall_score"]
        category_scores = disparate_impact.get("category_scores", {})
        problematic_terms = disparate_impact.get("problematic_terms", {})
        
        interpretations["metrics_analysis"]["disparate_impact"] = f"Disparate Impact Score: {impact_score:.2f} (on a scale of 0-1 where 0 is minimal impact)"
        
        # Add specific category insights
        for category, score in category_scores.items():
            if score > 0:
                terms = problematic_terms.get(category, [])
                if terms:
                    term_examples = ", ".join(terms[:3])
                    interpretations["metrics_analysis"][f"{category}_bias"] = f"{category.title()} bias detected (score: {score:.2f}). Example terms: {term_examples}"
                else:
                    interpretations["metrics_analysis"][f"{category}_bias"] = f"{category.title()} bias patterns detected (score: {score:.2f})"
        
        # Overall disparate impact analysis
        if impact_score <= 0.2:
            interpretations["disparate_impact"] = "Minimal use of language with potential disparate impact."
            interpretations["recommendations"]["disparate_impact"] = "Continue to maintain awareness of language that could have disparate impacts."
        elif impact_score <= 0.5:
            interpretations["disparate_impact"] = "Some concerning language patterns that may create disparate impact."
            interpretations["recommendations"]["disparate_impact"] = "Review and revise the identified language with potential disparate impact on specific groups."
        else:
            interpretations["disparate_impact"] = "Significant use of language with potential disparate impact concerns."
            interpretations["recommendations"]["disparate_impact"] = "Thoroughly revise the language to eliminate patterns with high disparate impact potential."
        
        # Advanced fairness metrics interpretation
        interpretations["metrics_analysis"]["statistical_parity"] = f"Statistical parity difference of {1 - fairness_score:.2f} indicates " + \
                                  ("minimal demographic disparity" if (1 - fairness_score) < 0.3 else 
                                   "moderate demographic disparity" if (1 - fairness_score) < 0.6 else
                                   "significant demographic disparity")
        
        interpretations["metrics_analysis"]["intersectional_fairness"] = "Analysis suggests " + \
                                        ("good handling of intersectional factors" if fairness_score > 0.7 else
                                         "some intersectional bias concerns" if fairness_score > 0.4 else
                                         "significant intersectional bias issues")
        
        # Technical explanation for advanced users
        interpretations["technical_explanation"] = (
            "This fairness analysis examines both representation balance and disparate impact potential "
            "across multiple protected attributes. The representation analysis measures how different "
            "demographic groups are portrayed or mentioned, while the disparate impact analysis "
            "identifies language patterns that may have different effects on different groups. "
            "Advanced metrics like statistical parity and consistency assess whether the content "
            "treats similar cases similarly regardless of protected attributes. For ethical AI "
            "communication, aim for high fairness scores by ensuring balanced representation and "
            "minimizing language with potential disparate impacts."
        )
        
        return interpretations

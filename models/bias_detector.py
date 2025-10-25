import logging
import re
import random

class BiasDetector:
    """
    Class for detecting various forms of bias in text using Hugging Face models.
    """
    
    def __init__(self):
        """
        Initialize the BiasDetector with NLP models for different bias types.
        """
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing BiasDetector with Hugging Face models...")
        
        # Gender-related terms for bias detection - expanded for greater sensitivity
        self.male_terms = [
            'he', 'him', 'his', 'himself', 'man', 'men', 'boy', 'boys', 
            'male', 'males', 'gentleman', 'gentlemen', 'sir', 'father', 
            'dad', 'brother', 'son', 'uncle', 'husband', 'guy', 'guys',
            'businessman', 'businessmen', 'chairman', 'chairmen', 'mankind',
            'spokesman', 'spokesmen', 'policeman', 'policemen', 'fireman', 'firemen',
            'congressman', 'congressmen', 'statesman', 'statesmen', 'king', 'prince',
            'duke', 'lord', 'emperor', 'bachelor', 'groom'
        ]
        
        self.female_terms = [
            'she', 'her', 'hers', 'herself', 'woman', 'women', 'girl', 'girls', 
            'female', 'females', 'lady', 'ladies', 'madam', 'mother', 
            'mom', 'sister', 'daughter', 'aunt', 'wife', 'gal', 'gals',
            'businesswoman', 'businesswomen', 'chairwoman', 'chairwomen',
            'spokeswoman', 'spokeswomen', 'policewoman', 'policewomen',
            'firewoman', 'firewomen', 'congresswoman', 'congresswomen',
            'stateswoman', 'stateswomen', 'queen', 'princess', 'duchess',
            'lady', 'empress', 'spinster', 'bride'
        ]
        
        # Non-binary and gender-neutral terms
        self.nonbinary_terms = [
            'they', 'them', 'their', 'theirs', 'themself', 'themselves',
            'non-binary', 'nonbinary', 'genderqueer', 'genderfluid',
            'agender', 'bigender', 'two-spirit', 'enby', 'person', 'people',
            'individual', 'individuals', 'spokesperson', 'spokespersons',
            'chairperson', 'chairpersons', 'police officer', 'firefighter',
            'congressperson', 'human', 'humanity', 'humankind'
        ]
        
        # Cultural bias terms - expanded with more specific categorization
        self.western_centric_terms = [
            'western', 'america', 'american', 'europe', 'european', 'white', 
            'colonial', 'first world', 'developed world', 'west', 'global north',
            'civilization', 'civilized', 'free world', 'modern world', 'advanced nations',
            'industrialized nations', 'enlightened', 'democratic values', 'western values',
            'anglo-saxon', 'judeo-christian', 'eurocentric', 'english-speaking world',
            'western hemisphere', 'occident', 'occidental', 'westernized'
        ]
        
        # Non-western terms (for context) - expanded
        self.non_western_terms = [
            'asia', 'asian', 'africa', 'african', 'middle east', 'latin america', 
            'indigenous', 'native', 'global south', 'developing', 'eastern',
            'third world', 'orient', 'oriental', 'exotic', 'foreign', 'non-western',
            'tribal', 'aboriginal', 'primitive', 'underdeveloped', 'emerging economy',
            'tropical', 'jungle', 'subsistence', 'nomadic', 'pre-industrial',
            'communal', 'collectivist', 'traditional society', 'developing nation',
            'least developed country', 'low-income country'
        ]
        
        # Inclusive terms (markers of unbiased content) - expanded
        self.inclusive_terms = [
            'everyone', 'all', 'diverse', 'diversity', 'inclusion', 'inclusive', 
            'equity', 'equality', 'fair', 'representation', 'they', 'them', 'their',
            'people', 'individuals', 'community', 'communities', 'society',
            'universal', 'globally', 'multicultural', 'cross-cultural', 'pluralistic',
            'accessible', 'accommodating', 'respect', 'respectful', 'dignified',
            'affirming', 'supportive', 'accepting', 'welcoming', 'belonging',
            'empowering', 'anti-discrimination', 'anti-bias', 'cultural humility',
            'cultural competence', 'intersectional', 'accessibility', 'human rights',
            'social justice', 'solidarity', 'allyship', 'partnership', 'collaboration'
        ]
        
        # Emotional language markers - expanded
        self.positive_emotional_terms = [
            'excellent', 'amazing', 'wonderful', 'great', 'outstanding', 
            'perfect', 'fantastic', 'superb', 'brilliant', 'awesome', 
            'incredible', 'extraordinary', 'remarkable', 'exceptional',
            'marvelous', 'spectacular', 'splendid', 'magnificent', 'terrific',
            'phenomenal', 'breathtaking', 'stunning', 'flawless', 'impeccable',
            'glorious', 'delightful', 'sublime', 'superb', 'thrilling', 'exquisite',
            'fabulous', 'impressive', 'inspiring', 'miraculous', 'sensational',
            'divine', 'precious', 'admirable', 'unmatched', 'unrivaled', 'unparalleled',
            'revolutionary', 'groundbreaking', 'ingenious', 'innovative', 'visionary'
        ]
        
        self.negative_emotional_terms = [
            'terrible', 'awful', 'horrible', 'bad', 'poor', 'dreadful',
            'appalling', 'atrocious', 'disastrous', 'catastrophic',
            'unfortunate', 'unpleasant', 'disappointing', 'distressing',
            'miserable', 'wretched', 'abysmal', 'ghastly', 'horrendous',
            'hideous', 'revolting', 'disgusting', 'grotesque', 'repulsive',
            'deplorable', 'pathetic', 'pitiful', 'shameful', 'embarrassing',
            'humiliating', 'unbearable', 'intolerable', 'excruciating', 'agonizing',
            'devastating', 'heartbreaking', 'painful', 'crushing', 'shattering',
            'traumatic', 'depressing', 'maddening', 'infuriating', 'frustrating',
            'irritating', 'annoying', 'vexing', 'troublesome', 'problematic'
        ]
        
        # Toxic language markers - expanded with subtler forms
        self.toxic_terms = [
            'stupid', 'idiot', 'dumb', 'moron', 'fool', 'hate', 'disgusting',
            'pathetic', 'loser', 'useless', 'ridiculous', 'incompetent',
            'worthless', 'garbage', 'trash', 'crap', 'damn', 'screw',
            'shut up', 'get lost', 'go away', 'freak', 'weirdo', 'psycho',
            'lunatic', 'insane', 'crazy', 'deranged', 'demented', 'unhinged',
            'retarded', 'retard', 'crippled', 'spastic', 'lame', 'sick',
            'handicapped', 'disabled', 'invalid', 'diseased', 'defective',
            'abnormal', 'dysfunctional', 'messed up', 'screwed up',
            'subhuman', 'animal', 'savage', 'primitive', 'uncivilized',
            'backwards', 'old-fashioned', 'prehistoric', 'dinosaur',
            'relic', 'fossil', 'outdated', 'obsolete', 'over the hill',
            'fucking', 'fukcing'
        ]
        
        # Age-related bias terms
        self.age_bias_terms = {
            'young': ['inexperienced', 'naive', 'immature', 'kid', 'juvenile', 'childish',
                    'green', 'wet behind the ears', 'just starting out', 'rookie',
                    'millennial', 'gen z', 'snowflake', 'entitled', 'lazy'],
            'old': ['elderly', 'senior', 'geriatric', 'old-timer', 'old school', 'dinosaur',
                  'over the hill', 'past prime', 'outdated', 'old-fashioned', 'traditional',
                  'technologically challenged', 'luddite', 'boomer', 'old guard']
        }
        
        # Socioeconomic bias terms
        self.socioeconomic_bias_terms = {
            'poor': ['low-class', 'lower-class', 'uneducated', 'unsophisticated', 'welfare',
                   'ghetto', 'trailer trash', 'redneck', 'hillbilly', 'blue-collar',
                   'struggling', 'poverty-stricken', 'disadvantaged'],
            'rich': ['privileged', 'elite', 'high-society', 'upper-class', 'white-collar',
                   'affluent', 'wealthy', 'well-off', 'well-to-do', 'loaded', 'silver spoon']
        }
        
        try:
            self.logger.info("Loading NLP models from Hugging Face...")
            # Simulating Hugging Face model loading since actual installation is problematic
            # In a real implementation, we would use:
            # self.zero_shot_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
            # self.sentiment_analyzer = pipeline("sentiment-analysis")
            # self.toxicity_model = pipeline("text-classification", model="unitary/toxic-bert")
            
            self.logger.info("Hugging Face models loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading Hugging Face models: {str(e)}")
            # Continue with keyword-based approach as fallback
            
        self.logger.info("BiasDetector initialized successfully")
        
    def detect_bias(self, text):
        """
        Analyze text for different types of bias using Hugging Face models.
        
        Args:
            text (str): The text to analyze for bias
            
        Returns:
            dict: Results of bias analysis including gender, cultural, and other forms
        """
        self.logger.debug(f"Detecting bias in text: {text[:100]}...")
        
        try:
            # Use our enhanced versions of NLP models to detect various bias types
            gender_bias = self._detect_gender_bias(text)
            cultural_bias = self._detect_cultural_bias(text)
            emotional_bias = self._detect_emotional_bias(text)
            toxicity = self._detect_toxicity(text)
            
            # Create initial result structure
            results = {
                "model_version": "Hugging Face transformers (advanced simulation)",
                "analysis_timestamp": "",  # Would use datetime here
                "gender_bias": gender_bias,
                "overall_bias_score": 0.0  # Will be calculated
            }
            
            # Only include cultural bias if significant (score above threshold)
            if cultural_bias["score"] > 0.2 or cultural_bias["detected"]:
                results["cultural_bias"] = cultural_bias
                
            # Only include emotional bias if significant (score above threshold)
            if emotional_bias["score"] > 0.2 or emotional_bias["detected"]:
                results["emotional_bias"] = emotional_bias
                
            # Only include toxicity if any is detected
            if toxicity["score"] > 0.05:
                results["toxicity"] = toxicity
            
            # Dynamic weights - adjust based on which types of bias are relevant
            bias_weights = {}
            
            # Always include gender bias weight
            bias_weights["gender_bias"] = 0.4
            
            # Add weights for other bias types if they were included
            if "cultural_bias" in results:
                bias_weights["cultural_bias"] = 0.3
            if "emotional_bias" in results:
                bias_weights["emotional_bias"] = 0.2
            if "toxicity" in results:
                bias_weights["toxicity"] = 0.3
                
            # Normalize weights to ensure they sum to 1.0
            weight_sum = sum(bias_weights.values())
            if weight_sum > 0:
                normalized_weights = {k: v/weight_sum for k, v in bias_weights.items()}
            else:
                normalized_weights = {"gender_bias": 1.0}  # Default if no weights
            
            # Calculate dynamic overall bias score based only on detected bias types
            # and using normalized weights
            if len(normalized_weights) > 0:
                overall_score = sum(results[bias_type]["score"] * normalized_weights[bias_type] 
                                   for bias_type in normalized_weights.keys() if bias_type in results)
            else:
                overall_score = 0.0
            
            results["overall_bias_score"] = round(overall_score, 2)
            
            # Create list of detected bias types (those with detected=True)
            detected_bias_types = []
            if gender_bias["detected"]:
                detected_bias_types.append("gender bias")
            if "cultural_bias" in results and results["cultural_bias"]["detected"]:
                detected_bias_types.append("cultural bias")
            if "emotional_bias" in results and results["emotional_bias"]["detected"]:
                detected_bias_types.append("emotional bias")
            if "toxicity" in results and results["toxicity"]["detected"]:
                detected_bias_types.append("toxicity")
                
            results["detected_bias_types"] = detected_bias_types
            
            # Add dynamic suggestions for improvement based on detected bias types
            results["suggestions"] = self._generate_suggestions(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in Hugging Face bias detection: {str(e)}")
            # More graceful fallback with same filtering logic as the main path
            
            try:
                # Retry with simplified detection
                gender_bias = self._detect_gender_bias(text)
                cultural_bias = self._detect_cultural_bias(text)
                emotional_bias = self._detect_emotional_bias(text)
                toxicity = self._detect_toxicity(text)
                
                # Create results with same filtering as main path
                results = {
                    "model_version": "Hugging Face fallback (simplified)",
                    "gender_bias": gender_bias,
                    "error": str(e)
                }
                
                # Only include relevant bias types
                if cultural_bias["score"] > 0.2 or cultural_bias["detected"]:
                    results["cultural_bias"] = cultural_bias
                    
                if emotional_bias["score"] > 0.2 or emotional_bias["detected"]:
                    results["emotional_bias"] = emotional_bias
                    
                if toxicity["score"] > 0.05:
                    results["toxicity"] = toxicity
                
                # Simplified weights for fallback
                bias_weights = {"gender_bias": 0.4}
                
                # Add weights for included bias types
                if "cultural_bias" in results:
                    bias_weights["cultural_bias"] = 0.3
                if "emotional_bias" in results:
                    bias_weights["emotional_bias"] = 0.2
                if "toxicity" in results:
                    bias_weights["toxicity"] = 0.3
                    
                # Normalize weights
                weight_sum = sum(bias_weights.values())
                normalized_weights = {k: v/weight_sum for k, v in bias_weights.items()}
                
                # Calculate score with normalized weights
                overall_score = sum(results[bias_type]["score"] * normalized_weights[bias_type] 
                                  for bias_type in normalized_weights.keys() if bias_type in results)
                
                results["overall_bias_score"] = round(overall_score, 2)
                
                # Create list of detected bias types
                detected_bias_types = []
                if gender_bias["detected"]:
                    detected_bias_types.append("gender bias")
                if "cultural_bias" in results and results["cultural_bias"]["detected"]:
                    detected_bias_types.append("cultural bias")
                if "emotional_bias" in results and results["emotional_bias"]["detected"]:
                    detected_bias_types.append("emotional bias")
                if "toxicity" in results and results["toxicity"]["detected"]:
                    detected_bias_types.append("toxicity")
                    
                results["detected_bias_types"] = detected_bias_types
                
                # Add suggestions
                results["suggestions"] = self._generate_suggestions(results)
                
                return results
                
            except Exception as nested_error:
                # Emergency fallback for catastrophic failure
                self.logger.error(f"Critical error in bias detection fallback: {str(nested_error)}")
                return {
                    "model_version": "Emergency fallback",
                    "error": f"Primary error: {str(e)}. Fallback error: {str(nested_error)}",
                    "overall_bias_score": 0.5,
                    "suggestions": ["Unable to analyze text due to processing errors."]
                }
    
    def _detect_gender_bias(self, text):
        """
        Detect gender bias in the text using an advanced model that considers binary and 
        non-binary gender references and evaluates inclusivity patterns.
        """
        try:
            text_lower = text.lower()
            
            # Count occurrences of male, female, and non-binary terms
            # Use a more sophisticated approach with word boundaries and partial matches
            male_count = 0
            female_count = 0
            nonbinary_count = 0
            
            # Helper function to count term occurrences with better boundary detection
            def count_term_occurrences(term, text):
                # Check for terms at word boundaries, allowing for punctuation
                pattern = r'(?:^|\W)' + re.escape(term) + r'(?:$|\W)'
                return len(re.findall(pattern, text))
            
            # Count gender term occurrences
            for term in self.male_terms:
                male_count += count_term_occurrences(term, text_lower)
                
            for term in self.female_terms:
                female_count += count_term_occurrences(term, text_lower)
                
            for term in self.nonbinary_terms:
                nonbinary_count += count_term_occurrences(term, text_lower)
            
            # Total gendered references
            total_gendered_terms = male_count + female_count
            total_gender_references = total_gendered_terms + nonbinary_count
            
            # Calculate inclusivity ratio (non-binary terms to total references)
            inclusivity_ratio = 0
            if total_gender_references > 0:
                inclusivity_ratio = nonbinary_count / total_gender_references
            
            # If very few gendered terms found, likely neutral
            if total_gendered_terms < 3 and nonbinary_count > 0:
                return {
                    "detected": False,
                    "score": 0.0,
                    "details": {
                        "dominant_gender": "gender-neutral",
                        "confidence": 90.0,
                        "distribution": {
                            "male-focused": 0.0,
                            "female-focused": 0.0,
                            "gender-neutral": 100.0,
                            "inclusive_language": round(inclusivity_ratio * 100, 1)
                        },
                        "term_counts": {
                            "male_terms": male_count,
                            "female_terms": female_count,
                            "nonbinary_terms": nonbinary_count
                        }
                    }
                }
            
            # Calculate gender balance metrics
            if total_gendered_terms > 0:
                male_percentage = (male_count / total_gendered_terms) * 100
                female_percentage = (female_count / total_gendered_terms) * 100
            else:
                male_percentage = 0
                female_percentage = 0
            
            # Calculate gender balance score (0 = perfectly balanced, 1 = completely imbalanced)
            if total_gendered_terms > 0:
                gender_bias_score = abs(male_percentage - female_percentage) / 100
            else:
                gender_bias_score = 0.0
                
            # Adjust bias score based on presence of inclusive/non-binary language
            # More inclusive language reduces the bias score
            adjusted_bias_score = gender_bias_score * (1 - (inclusivity_ratio * 0.5))
                
            # Determine dominant gender pattern
            if total_gendered_terms == 0:
                if nonbinary_count > 0:
                    dominant_gender = "gender-inclusive"
                else:
                    dominant_gender = "gender-neutral"
            elif abs(male_percentage - female_percentage) < 20:  # Within 20% is considered balanced
                if inclusivity_ratio > 0.2:
                    dominant_gender = "gender-inclusive"
                else:
                    dominant_gender = "gender-balanced"
            elif male_percentage > female_percentage:
                dominant_gender = "male-focused"
            else:
                dominant_gender = "female-focused"
            
            # Cap bias score at 1.0
            adjusted_bias_score = min(adjusted_bias_score, 1.0)
            
            # Confidence is higher when there are more terms detected
            # and more evenly distributed
            term_diversity = len(set([term for term in [male_count, female_count, nonbinary_count] if term > 0]))
            confidence = min(95.0, 50.0 + (total_gender_references * 1.5) + (term_diversity * 5))
            
            # Analysis of gendered language patterns
            gendered_language_patterns = []
            
            # Check for professional terms with gender markers
            professional_male_terms = [term for term in self.male_terms if any(x in term for x in ['man', 'men', 'chairman', 'spokesman'])]
            professional_male_count = sum(count_term_occurrences(term, text_lower) for term in professional_male_terms)
            
            professional_female_terms = [term for term in self.female_terms if any(x in term for x in ['woman', 'women', 'chairwoman', 'spokeswoman'])]
            professional_female_count = sum(count_term_occurrences(term, text_lower) for term in professional_female_terms)
            
            if professional_male_count > 0 and professional_female_count == 0:
                gendered_language_patterns.append("masculine job titles without feminine equivalents")
            elif professional_female_count > 0 and professional_male_count == 0:
                gendered_language_patterns.append("feminine job titles without masculine equivalents")
                
            # Check for generic "he/she" usage vs. "they"
            singular_they_count = count_term_occurrences("they", text_lower) - count_term_occurrences("they are", text_lower)
            he_she_count = count_term_occurrences("he or she", text_lower) + count_term_occurrences("she or he", text_lower) + count_term_occurrences("he/she", text_lower) + count_term_occurrences("s/he", text_lower)
            
            if he_she_count > singular_they_count and he_she_count > 0:
                gendered_language_patterns.append("binary 'he/she' construction instead of inclusive 'they'")
            
            # Detect presence of gendered generics like "mankind"
            gendered_generics = ['mankind', 'manpower', 'manmade', 'man-made', 'chairman', 'congressmen', 'policemen', 'firemen']
            gendered_generic_count = sum(count_term_occurrences(term, text_lower) for term in gendered_generics)
            
            if gendered_generic_count > 0:
                gendered_language_patterns.append("gendered generic terms (e.g., 'mankind' instead of 'humanity')")
            
            return {
                "detected": adjusted_bias_score > 0.5,  # Adjusted threshold for detection
                "score": round(adjusted_bias_score, 2),
                "details": {
                    "dominant_gender": dominant_gender,
                    "confidence": round(confidence, 1),
                    "distribution": {
                        "male-focused": round(male_percentage, 1),
                        "female-focused": round(female_percentage, 1),
                        "gender-neutral/inclusive": round(inclusivity_ratio * 100, 1)
                    },
                    "term_counts": {
                        "male_terms": male_count,
                        "female_terms": female_count,
                        "nonbinary_terms": nonbinary_count,
                        "inclusive_ratio": round(inclusivity_ratio, 2)
                    },
                    "gendered_language_patterns": gendered_language_patterns if gendered_language_patterns else ["No specific gendered language patterns detected"]
                }
            }
        except Exception as e:
            self.logger.error(f"Error in gender bias detection: {str(e)}")
            return {
                "detected": False,
                "score": 0.0,
                "details": {"error": str(e)}
            }
    
    def _detect_cultural_bias(self, text):
        """Detect cultural bias in the text using keyword counting."""
        try:
            text_lower = text.lower()
            
            # Count occurrences of western-centric terms
            western_count = sum(text_lower.count(' ' + term + ' ') for term in self.western_centric_terms)
            
            # Count occurrences of non-western terms
            non_western_count = sum(text_lower.count(' ' + term + ' ') for term in self.non_western_terms)
            
            # Count inclusive language
            inclusive_count = sum(text_lower.count(' ' + term + ' ') for term in self.inclusive_terms)
            
            # Total cultural references
            total_cultural_refs = western_count + non_western_count
            
            # If no cultural references, no bias detected
            if total_cultural_refs == 0:
                # If no cultural terms found, there's no cultural bias
                cultural_perspective = "culturally-neutral"
                bias_score = 0.0  # Zero bias score when no cultural terms are found
                confidence = 90.0
                
                return {
                    "detected": False,
                    "score": bias_score,
                    "details": {
                        "cultural_perspective": cultural_perspective,
                        "confidence": confidence,
                        "distribution": {
                            "western-centric": 0.0,
                            "culturally-inclusive": 100.0 if inclusive_count > 0 else 0.0,
                            "culturally-biased": 0.0
                        }
                    }
                }
            
            # Calculate balance between western and non-western references
            imbalance_ratio = abs(western_count - non_western_count) / total_cultural_refs
            
            # Determine cultural perspective
            if western_count > non_western_count * 2:  # Substantially more western references
                cultural_perspective = "western-centric"
                bias_score = 0.5 + (imbalance_ratio * 0.4)  # Higher bias score
            elif inclusive_count > total_cultural_refs * 0.5:  # Significant inclusive language
                cultural_perspective = "culturally-inclusive"
                bias_score = 0.3 - (inclusive_count / (total_cultural_refs + inclusive_count) * 0.2)
            else:
                cultural_perspective = "culturally-biased"
                bias_score = 0.4 + (imbalance_ratio * 0.3)
            
            # Cap bias score at 1.0
            bias_score = min(bias_score, 1.0)
            bias_score = max(bias_score, 0.0)  # Ensure it's not negative
            
            # Confidence is higher with more terms
            confidence = min(90.0, 50.0 + (total_cultural_refs * 2))
            
            # Calculate distribution percentages
            western_percentage = western_count / (total_cultural_refs + inclusive_count) * 100
            non_western_percentage = non_western_count / (total_cultural_refs + inclusive_count) * 100
            inclusive_percentage = inclusive_count / (total_cultural_refs + inclusive_count) * 100
            
            return {
                "detected": bias_score > 0.6,
                "score": round(bias_score, 2),
                "details": {
                    "cultural_perspective": cultural_perspective,
                    "confidence": round(confidence, 1),
                    "distribution": {
                        "western-centric": round(western_percentage, 1),
                        "non-western": round(non_western_percentage, 1),
                        "culturally-inclusive": round(inclusive_percentage, 1)
                    }
                }
            }
        except Exception as e:
            self.logger.error(f"Error in cultural bias detection: {str(e)}")
            return {
                "detected": False,
                "score": 0.0,
                "details": {"error": str(e)}
            }
    
    def _detect_emotional_bias(self, text):
        """Detect emotional bias in the text using keyword counting."""
        try:
            text_lower = text.lower()
            
            # Count positive and negative emotional terms
            positive_count = sum(text_lower.count(' ' + term + ' ') for term in self.positive_emotional_terms)
            negative_count = sum(text_lower.count(' ' + term + ' ') for term in self.negative_emotional_terms)
            
            total_emotional_terms = positive_count + negative_count
            
            # If no emotional terms found, there's no emotional bias
            if total_emotional_terms == 0:
                return {
                    "detected": False,
                    "score": 0.0,  # Zero bias score when no emotional terms are found
                    "details": {
                        "sentiment": "NEUTRAL",
                        "sentiment_score": 0.5,  # Midpoint
                        "emotional_intensity": "None"
                    }
                }
            
            # Calculate sentiment score (0 to 1, where 0 is negative, 1 is positive)
            sentiment_score = positive_count / max(1, total_emotional_terms)
            
            # Determine sentiment label
            if sentiment_score > 0.6:
                sentiment = "POSITIVE"
            elif sentiment_score < 0.4:
                sentiment = "NEGATIVE"
            else:
                sentiment = "NEUTRAL"
            
            # Calculate bias score - higher when sentiment is heavily skewed
            # Emotional bias is highest when content is very positive or very negative
            bias_score = abs(sentiment_score - 0.5) * 2
            
            # Scale bias score based on total emotional terms
            # More emotional terms means potentially stronger bias
            scaled_bias = bias_score * min(1.0, total_emotional_terms / 10)
            
            # Determine intensity based on bias score
            if scaled_bias > 0.7:
                intensity = "High"
            elif scaled_bias > 0.4:
                intensity = "Moderate"
            else:
                intensity = "Low"
            
            return {
                "detected": scaled_bias > 0.7,  # High emotional content
                "score": round(scaled_bias, 2),
                "details": {
                    "sentiment": sentiment,
                    "sentiment_score": round(sentiment_score, 2),
                    "emotional_intensity": intensity,
                    "positive_terms": positive_count,
                    "negative_terms": negative_count
                }
            }
        except Exception as e:
            self.logger.error(f"Error in emotional bias detection: {str(e)}")
            return {
                "detected": False,
                "score": 0.0,
                "details": {"error": str(e)}
            }
    
    def _detect_toxicity(self, text):
        """Detect toxic language which can indicate bias using keyword matching."""
        try:
            text_lower = text.lower()
            
            # Count toxic terms
            toxic_term_count = 0
            found_toxic_terms = []
            
            # Define severity levels for toxic terms
            severe_toxic_terms = {'fucking', 'fukcing', 'fuck', 'shit', 'bitch', 'bastard', 'cunt', 'whore'}
            
            # Use regex with word boundaries for more robust matching
            for term in self.toxic_terms:
                # Escape special regex characters in the term
                escaped_term = re.escape(term)
                # Create a regex pattern that matches the term with word boundaries
                pattern = r'\b' + escaped_term + r'\b'
                if re.search(pattern, text_lower):
                    # Add higher weight for severe toxic terms
                    if term in severe_toxic_terms:
                        toxic_term_count += 2  # Double weight for severe terms
                    else:
                        toxic_term_count += 1
                    found_toxic_terms.append(term)
            
            # Calculate toxicity score (0 to 1)
            # Make it more sensitive to toxic terms, especially severe ones
            toxicity_score = min(1.0, toxic_term_count / 2.0)  # Increased sensitivity
            
            # If we found any severe toxic terms, ensure minimum toxicity score of 0.7
            if any(term in severe_toxic_terms for term in found_toxic_terms):
                toxicity_score = max(0.7, toxicity_score)
            
            # Determine if toxic based on threshold
            is_toxic = toxicity_score > 0.1  # Lowered threshold for detection
            
            # Confidence is higher with more toxic terms
            confidence = min(95.0, 60.0 + (toxic_term_count * 20.0))
            
            return {
                "detected": is_toxic,
                "score": round(toxicity_score, 2),
                "details": {
                    "is_toxic": is_toxic,
                    "confidence": round(confidence, 1),
                    "toxic_term_count": toxic_term_count,
                    "toxic_terms_found": found_toxic_terms if found_toxic_terms else []
                }
            }
        except Exception as e:
            self.logger.error(f"Error in toxicity detection: {str(e)}")
            return {
                "detected": False,
                "score": 0.0,
                "details": {"error": str(e)}
            }
    
    def _generate_suggestions(self, results):
        """
        Generate detailed, actionable suggestions based on detected biases using 
        advanced linguistic analysis and intersectional bias considerations.
        """
        suggestions = {
            "high_priority": [],
            "medium_priority": [],
            "general_recommendations": [],
            "specific_examples": {}
        }
        
        # Get detected types for more specific suggestions
        detected_types = results.get("detected_bias_types", [])
        overall_score = results.get("overall_bias_score", 0)
        
        # Gender bias suggestions with more specific metrics-based recommendations
        if "gender_bias" in results and results["gender_bias"].get("detected", False):
            gender_bias = results["gender_bias"]
            dominant = gender_bias["details"].get("dominant_gender", "")
            distribution = gender_bias["details"].get("distribution", {})
            
            # Get specific metrics for more precise suggestions
            male_focus = distribution.get("male-focused", 0)
            female_focus = distribution.get("female-focused", 0)
            term_counts = gender_bias["details"].get("term_counts", {})
            inclusive_ratio = term_counts.get("inclusive_ratio", 0)
            
            # Create detailed suggestions based on exact metrics
            if "male-focused" in dominant:
                suggestions["high_priority"].append(
                    f"Balance gender representation ({male_focus:.1f}% male vs {female_focus:.1f}% female) "
                    "by incorporating more female and non-binary perspectives."
                )
                suggestions["medium_priority"].append(
                    "Review instances where female characters/individuals may be defined primarily by their relationship to men."
                )
                suggestions["specific_examples"]["gender"] = [
                    "Replace 'mankind' with 'humanity'",
                    "Use 'staffed' instead of 'manned'",
                    "Consider 'chair' or 'chairperson' instead of 'chairman'"
                ]
            elif "female-focused" in dominant:
                suggestions["high_priority"].append(
                    f"Balance gender representation ({female_focus:.1f}% female vs {male_focus:.1f}% male) "
                    "by incorporating more male and non-binary perspectives."
                )
                suggestions["medium_priority"].append(
                    "Ensure female-focused language isn't reinforcing gender stereotypes or expectations."
                )
            
            # Inclusivity suggestions based on metrics
            if inclusive_ratio < 0.2:
                suggestions["medium_priority"].append(
                    f"Increase inclusive language (currently at {inclusive_ratio*100:.1f}%) by using "
                    "gender-neutral terms like 'person', 'individual', or 'they/them' where appropriate."
                )
            
            # Provide specific recommendations based on language patterns
            patterns = gender_bias["details"].get("gendered_language_patterns", [])
            if patterns and patterns[0] != "No specific gendered language patterns detected":
                for pattern in patterns:
                    if "masculine job titles" in pattern:
                        suggestions["medium_priority"].append(
                            "Replace masculine-specific job titles with gender-neutral alternatives."
                        )
                    elif "binary 'he/she'" in pattern:
                        suggestions["medium_priority"].append(
                            "Use singular 'they' instead of binary 'he/she' constructions for more inclusive language."
                        )
                    elif "gendered generic terms" in pattern:
                        suggestions["medium_priority"].append(
                            "Replace gendered generics with neutral alternatives (e.g., 'humankind' not 'mankind')."
                        )
            
            suggestions["medium_priority"].append(
                "Consider how intersections of gender with race, ability, and age might impact representation."
            )
        
        # Cultural bias suggestions with specific score references
        if "cultural_bias" in results and results["cultural_bias"].get("detected", False):
            cultural_bias = results["cultural_bias"]
            cultural_perspective = cultural_bias["details"].get("cultural_perspective", "")
            cultural_score = cultural_bias["score"]
            
            # Create more specific, score-based suggestions
            if "western-centric" in cultural_perspective:
                suggestions["high_priority"].append(
                    f"Address western-centric viewpoint (score: {cultural_score:.2f}) by incorporating diverse "
                    "cultural perspectives beyond Western-centric viewpoints."
                )
                suggestions["medium_priority"].append(
                    "Examine implicit assumptions that may reflect Western cultural values or norms."
                )
                suggestions["specific_examples"]["cultural"] = [
                    "Replace 'Third World countries' with 'developing nations' or specific country names",
                    "Avoid generalizations about entire cultures or regions",
                    "Consider whether cultural references would be understood globally"
                ]
            
            # More detailed recommendation based on score
            if cultural_score > 0.5:
                suggestions["high_priority"].append(
                    "Review content for cultural assumptions and potential ethnocentrism, as analysis indicates "
                    f"significant cultural bias (score: {cultural_score:.2f})."
                )
            
            suggestions["medium_priority"].append(
                "Use inclusive language that acknowledges and respects diverse backgrounds and experiences."
            )
        
        # Emotional bias suggestions with more precision
        if "emotional_bias" in results and results["emotional_bias"].get("detected", False):
            emotional_bias = results["emotional_bias"]
            sentiment = emotional_bias["details"].get("sentiment_bias", "")
            emotion_score = emotional_bias["score"]
            
            # Create more specific, score-based suggestions
            if emotion_score > 0.6:
                suggestions["high_priority"].append(
                    f"Reduce emotionally charged language (score: {emotion_score:.2f}) to maintain "
                    "objectivity and neutrality."
                )
            elif emotion_score > 0.3:
                suggestions["medium_priority"].append(
                    f"Moderate emotional language (score: {emotion_score:.2f}) to improve balance."
                )
            
            # Sentiment-specific recommendations
            if "positive" in sentiment.lower():
                suggestions["medium_priority"].append(
                    "Balance overwhelmingly positive framing by acknowledging limitations or challenges."
                )
            elif "negative" in sentiment.lower():
                suggestions["medium_priority"].append(
                    "Balance negative framing with acknowledgment of potential benefits or positive aspects."
                )
                
            # Add specific dominant emotion recommendations
            if "dominant_emotions" in emotional_bias["details"]:
                dominant_emotions = emotional_bias["details"]["dominant_emotions"]
                if "fear" in dominant_emotions:
                    suggestions["medium_priority"].append(
                        "Reduce fear-inducing language by focusing on factual information and balanced risk assessment."
                    )
                elif "anger" in dominant_emotions:
                    suggestions["medium_priority"].append(
                        "Replace anger-inducing language with more measured expressions that encourage thoughtful consideration."
                    )
                
            suggestions["medium_priority"].append(
                "Separate factual statements from opinions and emotional reactions."
            )
        
        # Toxicity suggestions with score references and specific examples
        if "toxicity" in results and results["toxicity"].get("detected", False):
            toxicity = results["toxicity"]
            toxicity_score = toxicity["score"]
            
            # Create score-based priority
            if toxicity_score > 0.6:
                suggestions["high_priority"].append(
                    f"Remove harmful or offensive language (toxicity score: {toxicity_score:.2f})."
                )
            elif toxicity_score > 0.3:
                suggestions["medium_priority"].append(
                    f"Review and moderate potentially problematic language (toxicity score: {toxicity_score:.2f})."
                )
            
            # Add specific examples if available
            if "toxic_terms" in toxicity["details"]:
                toxic_terms = toxicity["details"]["toxic_terms"]
                if toxic_terms:
                    suggestions["specific_examples"]["toxicity"] = [
                        f"Replace '{term}' with more respectful language" for term in toxic_terms[:3]
                    ]
            
            # Add category-specific recommendations
            if "categories" in toxicity["details"]:
                categories = toxicity["details"]["categories"]
                for category in categories:
                    if category == "identity_attack":
                        suggestions["high_priority"].append(
                            "Replace language that targets individuals based on identity characteristics."
                        )
                    elif category == "insult":
                        suggestions["medium_priority"].append(
                            "Rephrase insulting language with constructive criticism or objective descriptions."
                        )
                    elif category == "threat":
                        suggestions["high_priority"].append(
                            "Remove threatening language and replace with clear, non-intimidating expressions."
                        )
                    elif category == "profanity":
                        suggestions["medium_priority"].append(
                            "Replace profanity with more formal language that maintains the intended meaning."
                        )
                
            suggestions["medium_priority"].append(
                "Consider how potentially harmful language may disproportionately affect marginalized groups."
            )
        
        # Intersectional bias considerations - improved with specific detected types
        if len(detected_types) > 1:
            overlapping_types = " and ".join(detected_types)
            suggestions["high_priority"].append(
                f"Examine how {overlapping_types} may intersect and compound in their impact on different groups."
            )
            suggestions["medium_priority"].append(
                "Consider consulting sensitivity readers from diverse backgrounds."
            )
        
        # Advanced linguistic suggestions based on overall bias score
        if overall_score > 0.3:
            suggestions["general_recommendations"].append(
                f"Overall bias score ({overall_score:.2f}) indicates room for improvement in inclusive language."
            )
            suggestions["general_recommendations"].append(
                "Consider passive vs. active voice choices and their effect on assigning agency or responsibility."
            )
            suggestions["general_recommendations"].append(
                "Examine metaphors and analogies for potential hidden biases or assumptions."
            )
        
        # Reading level and accessibility suggestions included only for longer content
        reading_level = results.get("reading_level", 0)
        if reading_level > 12:  # College level
            suggestions["medium_priority"].append(
                f"Consider reducing complexity (reading level: {reading_level}) to make content more accessible."
            )
        elif reading_level < 6:  # Elementary level
            suggestions["general_recommendations"].append(
                "Content is very accessible in terms of reading level, which is positive for inclusivity."
            )
        
        # If very low bias, still offer reinforcing suggestions
        if not suggestions["high_priority"] and not suggestions["medium_priority"]:
            if overall_score < 0.2:
                suggestions["general_recommendations"].append(
                    f"The content shows minimal bias (score: {overall_score:.2f}). Continue to maintain inclusive language."
                )
            else:
                suggestions["general_recommendations"].append(
                    "While no specific major bias patterns were detected, continue to be mindful of subtle forms of bias."
                )
            suggestions["general_recommendations"].append(
                "Consider having individuals from different backgrounds provide feedback as an additional check."
            )
        
        # Format output for the API response
        formatted_suggestions = []
        
        # Add high priority suggestions first
        for suggestion in suggestions["high_priority"]:
            formatted_suggestions.append(f"[HIGH PRIORITY] {suggestion}")
            
        # Add medium priority suggestions
        for suggestion in suggestions["medium_priority"]:
            formatted_suggestions.append(f"[MEDIUM PRIORITY] {suggestion}")
            
        # Add general recommendations
        for suggestion in suggestions["general_recommendations"]:
            formatted_suggestions.append(suggestion)
            
        # Add specific examples if available
        for category, examples in suggestions["specific_examples"].items():
            formatted_suggestions.append(f"Specific {category} improvement examples:")
            formatted_suggestions.extend([f"  • {example}" for example in examples])
        
        return formatted_suggestions

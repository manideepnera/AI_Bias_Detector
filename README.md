# AI Bias Detector

A comprehensive web application for detecting and analyzing bias in AI-generated content using advanced NLP and fairness evaluation tools.

## Project Overview

This application helps identify various forms of bias in text content, with a focus on AI-generated material. It provides detailed analysis across multiple dimensions of bias including gender, cultural, emotional, and toxicity detection. Each analysis is accompanied by fairness metrics and specific, actionable recommendations for improving content.

## Key Features

- **Multi-dimensional Bias Detection**: Analyzes text for gender, cultural, emotional, and toxicity biases
- **Comprehensive Fairness Evaluation**: Uses AIF360-inspired metrics to assess fairness across multiple dimensions
- **Detailed Analysis Reports**: Generates comprehensive reports with specific scores, distributions, and detailed breakdowns
- **Actionable Recommendations**: Provides prioritized, context-specific suggestions for improving content fairness
- **Non-binary Gender Sensitivity**: Includes analysis of inclusive language beyond binary gender references
- **Dynamic Scoring System**: Bias and fairness scores adapt to the specific characteristics of the content

## System Components

### 1. Text Processor (`models/text_processor.py`)

The TextProcessor class prepares text for analysis by:

- Performing tokenization and sentence splitting
- Calculating readability metrics (Flesch Reading Ease, Flesch-Kincaid Grade Level)
- Extracting key linguistic features and term distributions
- Computing statistical properties (word count, sentence length, etc.)

**Primary Models Used**:
- NLTK for tokenization and linguistic analysis
- Custom statistical models for feature extraction

### 2. Bias Detector (`models/bias_detector.py`)

The BiasDetector class provides comprehensive bias analysis using several specialized detection algorithms:

- **Gender Bias Detection**: Analyzes binary and non-binary gender references, calculates gender representation ratios, and identifies gendered language patterns. Uses word boundary detection to accurately count gendered terms and prevent false positives.
  - Algorithm: Counts male, female, and non-binary terms using boundary-aware pattern matching (e.g., " he " not "he" in "the")
  - False Positive Prevention: Requires explicit gender imbalance and specific patterns to trigger bias detection
  - Score Range: 0.0 (no gender bias) to 1.0 (strong gender bias)
  - Detection Threshold: Score must exceed 0.4 to report gender bias

- **Cultural Bias Detection**: Identifies western-centric language, cultural assumptions, and measures cultural inclusivity.
  - Algorithm: Analyzes balance between western and non-western cultural references
  - False Positive Prevention: Assigns a score of 0.0 when no cultural terms are detected, preventing default bias labeling
  - Detection Rule: Score exceeds 0.6 AND specific cultural terms must be present
  - Special Cases: Text with no cultural terms is classified as "culturally-neutral" with 0.0 bias score

- **Emotional Bias Detection**: Analyzes sentiment skew and emotional intensity to detect unfairly charged content.
  - Algorithm: Measures deviation from neutral sentiment and calculates intensity based on emotional term density
  - False Positive Prevention: Returns 0.0 score when no emotional terms are detected
  - Detection Threshold: Requires bias score above 0.7 and significant emotional term density to flag content
  - Special Case: Text with balanced positive/negative sentiment receives very low scores, even with emotional terms

- **Toxicity Detection**: Identifies potentially harmful language including identity attacks, insults, threats, and profanity.
  - Algorithm: Word-boundary sensitive matching against curated toxic term vocabulary
  - False Positive Prevention: Requires multiple toxic terms and score above 0.5 to trigger detection
  - Score Calculation: Based on toxic term density with diminishing returns to prevent over-scoring

**Accuracy Measures**:
- Default State: No bias detected without explicit evidence (bias must be proven, not assumed)
- Confidence Scores: Each detection includes confidence percentage based on term frequency and pattern strength
- Term Distribution: Detailed breakdowns provided showing exact percentage distributions of different term types
- Score Normalization: All scores normalized to 0.0-1.0 scale with specific thresholds for detection

### 3. Fairness Evaluator (`models/fairness_evaluator.py`)

The FairnessEvaluator dynamically assesses content fairness using multiple complementary methodologies:

- **Representation Metrics**: Measures how equitably different protected attributes are represented.
  - Algorithm: Counts and normalizes references to gender, race, religion, age, and disability
  - Calculation Method: Computes Shannon entropy and Gini coefficient of attribute distributions
  - Balance Score: Ranges from 0.0 (completely unbalanced) to 1.0 (perfect balance)
  - Accuracy Measure: Provides detailed attribute frequencies to validate scores

- **Disparate Impact Analysis**: Evaluates potential negative impacts on different protected groups.
  - Algorithm: Identifies asymmetrical negative descriptions or stereotyping of protected attributes
  - Detection Method: Analyzes linguistic context when protected attributes are mentioned
  - Score Range: 0.0 (no disparate impact) to 1.0 (significant disparate impact)
  - False Positive Prevention: Requires specific problematic patterns, not just attribute mentions

- **Language Balance**: Analyzes neutrality, inclusivity, and fairness of language.
  - Algorithm: Measures inclusive vs. exclusive language patterns and terminology
  - Calculation: Weighted ratio of inclusive terms to total significant terms
  - Context Awareness: Accounts for appropriate vs. inappropriate contexts for specific terms
  - Special Cases: Different thresholds for different content types (academic, journalistic, etc.)

- **Dynamic Fairness Scoring**: Creates a weighted, context-sensitive composite score.
  - Algorithm: Uses contribution analysis to identify primary factors affecting fairness
  - Score Calculation: `fairness_score = 1.0 - (0.4*representation_contrib + 0.4*disparate_impact_contrib + 0.2*language_contrib)`
  - Output Format: Overall score (0-100%) with detailed component breakdown
  - Validation Measures: Includes confidence intervals and uncertainty estimates with each component

**Methodological Strengths**:
- Data-Driven: Scores reflect actual content characteristics, not assumptions
- Contextual Understanding: Evaluates terms based on usage context, not just presence
- Transparent Breakdown: Explicit formula and component contributions for each score
- Adaptive Weighting: Component importance adjusted based on content type and observed patterns

### 4. Report Generator (`bias_detector/report_generator.py`)

The ReportGenerator compiles comprehensive bias and fairness reports, including:

- Overall bias and fairness scores
- Detailed breakdowns of different bias types
- Specifics on which terms or patterns triggered bias detection
- Fairness metrics across multiple dimensions
- Prioritized suggestions for improvement

## API Endpoints

- **POST /analyze**: Submit text for bias and fairness analysis
- **GET /report/{id}**: Retrieve a previously generated analysis report

## Installation and Usage

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Start the application: `gunicorn --bind 0.0.0.0:5000 main:app`
4. Access the web interface at `http://localhost:5000`

## Technology Stack

- **Backend**: Flask (Python)
- **NLP Processing**: NLTK
- **Bias Detection**: Custom models inspired by Hugging Face transformers
- **Fairness Metrics**: Custom implementation inspired by AIF360
- **Frontend**: HTML, CSS, JavaScript, Chart.js

## Advanced Customization

The system offers several avenues for customization:

- Adding new bias detection categories
- Adjusting fairness metric weights
- Expanding vocabulary lists for different bias types
- Modifying suggestion generation algorithms

## Example Output

The system generates detailed reports including:

- Overall bias score (0-1 scale)
- Fairness score with detailed component breakdown
- Specific detected bias types
- Distribution metrics for different attributes
- Statistical measures of representation
- Prioritized suggestions for improvement

## Future Development

- Integration with live AI content generation systems
- Additional bias detection dimensions
- Expanded language support
- Real-time bias monitoring and correction
import os
import logging
from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
import uuid

# Import custom modules
from models.text_processor import TextProcessor
from models.bias_detector import BiasDetector
from models.fairness_evaluator import FairnessEvaluator
from utils.logger import setup_logger

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "fallback_secret_key")

# Initialize models
text_processor = TextProcessor()
bias_detector = BiasDetector()
fairness_evaluator = FairnessEvaluator()

# Setup logging
analysis_logger = setup_logger()

# Create logs directory if it doesn't exist
if not os.path.exists('logs'):
    os.makedirs('logs')

@app.route('/')
def index():
    """Render the main page of the application."""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_text():
    """
    Endpoint to analyze text for bias and fairness.
    Expects JSON with 'text' field containing AI-generated content.
    Returns bias analysis and fairness evaluation.
    """
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({
            'error': 'No text provided for analysis'
        }), 400
    
    try:
        # Process the text
        processed_text = text_processor.preprocess(text)
        
        # Detect bias
        bias_results = bias_detector.detect_bias(processed_text["cleaned_text"])
        
        # Evaluate fairness
        fairness_metrics = fairness_evaluator.evaluate_fairness(processed_text["cleaned_text"], bias_results)
        
        # Combine results
        analysis_result = {
            'text': text,
            'bias_results': bias_results,
            'fairness_metrics': fairness_metrics,
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate a unique ID for this analysis
        analysis_id = str(uuid.uuid4())
        
        # Log the analysis result
        log_path = f'logs/analysis_{analysis_id}.json'
        with open(log_path, 'w') as f:
            json.dump(analysis_result, f, indent=2)
        
        # Log to console
        analysis_logger.info(f"Analysis completed: ID {analysis_id}")
        
        return jsonify({
            'analysis_id': analysis_id,
            'bias_results': bias_results,
            'fairness_metrics': fairness_metrics
        })
        
    except Exception as e:
        logger.error(f"Error analyzing text: {str(e)}")
        return jsonify({
            'error': f'Error analyzing text: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

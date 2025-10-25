import pytest
import os
import tempfile
import logging
import sys
from pathlib import Path
from . import test_config  # Import test configuration

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def pytest_ignore_collect(path, config):
    """Configure which files to ignore during test collection"""
    path_str = str(path)
    ignore_patterns = {'.html', '.css', '.js'}
    ignore_dirs = {'templates', 'static', '__pycache__', 'venv', 'coverage_html'}
    path_obj = Path(path_str)
    return (
        path_obj.suffix in ignore_patterns or
        any(part in ignore_dirs for part in path_obj.parts)
    )

def pytest_collect_file(parent, path):
    """Custom test collection hook to ignore non-Python files"""
    if pytest_ignore_collect(path, None):
        return None
    return None  # Let pytest handle other files normally

# Configure logging for tests
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Configure test environment
def pytest_configure(config):
    """Configure test environment"""
    # Set test mode
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['TESTING'] = 'true'

@pytest.fixture(scope='session', autouse=True)
def setup_test_environment():
    """Set up the test environment"""
    # Create necessary directories
    for dir_name in ['logs', 'coverage_html']:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
    
    # Configure environment
    os.environ.setdefault('FLASK_ENV', 'testing')
    os.environ.setdefault('TESTING', 'True')
    yield
    
    # Cleanup if needed
    logging.shutdown()

@pytest.fixture
def temp_log_dir():
    """Create a temporary directory for log files"""
    with tempfile.TemporaryDirectory() as tmpdirname:
        old_log_dir = os.environ.get('LOG_DIR')
        os.environ['LOG_DIR'] = tmpdirname
        yield tmpdirname
        if old_log_dir:
            os.environ['LOG_DIR'] = old_log_dir
        else:
            del os.environ['LOG_DIR']

@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables for testing"""
    monkeypatch.setenv('SESSION_SECRET', 'test_secret_key')
    monkeypatch.setenv('FLASK_ENV', 'testing')
    monkeypatch.setenv('TESTING', 'True')

@pytest.fixture
def sample_text_data():
    """Provide sample text data for tests"""
    return {
        'short_text': 'This is a short test text.',
        'long_text': 'This is a longer test text that contains multiple sentences. '
                    'It should be sufficient for testing various aspects of the system. '
                    'The text includes different types of punctuation and structure.',
        'biased_text': 'All businessmen should know that western values are superior. '
                      'Young people these days are so lazy and entitled.',
        'neutral_text': 'The sky is blue. The grass is green. '
                       'These are objective observations about nature.',
        'special_chars': 'Text with special characters: !@#$%^&*()',
        'empty_text': '',
        'numbers': '12345 67890',
        'mixed_content': 'Text with numbers 12345 and special chars !@#$%'
    }

@pytest.fixture
def mock_models(monkeypatch):
    """Mock the NLP models for testing"""
    class MockModel:
        def __init__(self, *args, **kwargs):
            pass
        
        def __call__(self, *args, **kwargs):
            return {
                'label': 'test',
                'score': 0.5,
                'bias_detected': False,
                'suggestions': ['Test suggestion']
            }
    
    # Mock various model-related functions
    monkeypatch.setattr('transformers.pipeline', lambda *args, **kwargs: MockModel())
    
    # Mock other potential imports that might cause issues
    class MockNLTK:
        @staticmethod
        def download(*args, **kwargs):
            pass
    
    monkeypatch.setattr('nltk.download', MockNLTK.download)

@pytest.fixture(scope='session')
def app():
    """Create a Flask test app"""
    from app import app
    app.config['TESTING'] = True
    return app

@pytest.fixture(scope='session')
def client(app):
    """Create a test client"""
    return app.test_client() 
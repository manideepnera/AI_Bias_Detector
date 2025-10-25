import os
import sys

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Configure test environment
os.environ.setdefault('FLASK_ENV', 'testing')
os.environ.setdefault('TESTING', 'True')
os.environ.setdefault('SESSION_SECRET', 'test_secret_key')

# Create logs directory if it doesn't exist
logs_dir = os.path.join(project_root, 'logs')
if not os.path.exists(logs_dir):
    os.makedirs(logs_dir) 
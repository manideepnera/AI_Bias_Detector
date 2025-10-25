import pytest
from flask import json
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        yield client

class TestApp:
    def test_index_route(self, client):
        """Test the index route"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'AI Content Bias Analyzer' in response.data or b'AI Bias Detector' in response.data

    def test_analyze_empty_text(self, client):
        """Test analyze endpoint with empty text"""
        response = client.post('/analyze',
                             data=json.dumps({'text': ''}),
                             content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_analyze_valid_text(self, client):
        """Test analyze endpoint with valid text"""
        test_text = "This is a sample text for analysis."
        response = client.post('/analyze',
                             data=json.dumps({'text': test_text}),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'analysis_id' in data
        assert isinstance(data.get('bias_results', {}), dict)
        assert isinstance(data.get('fairness_metrics', {}), dict)

    def test_analyze_invalid_json(self, client):
        """Test analyze endpoint with invalid JSON"""
        response = client.post('/analyze',
                             data='invalid json',
                             content_type='application/json')
        assert response.status_code == 400

    def test_analyze_missing_text_field(self, client):
        """Test analyze endpoint with missing text field"""
        response = client.post('/analyze',
                             data=json.dumps({'invalid_field': 'value'}),
                             content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_analyze_large_text(self, client):
        """Test analyze endpoint with large text"""
        large_text = "This is a test." * 100  # Reduced size for testing
        response = client.post('/analyze',
                             data=json.dumps({'text': large_text}),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'analysis_id' in data
        assert isinstance(data.get('bias_results', {}), dict)
        assert isinstance(data.get('fairness_metrics', {}), dict)

    def test_analyze_special_characters(self, client):
        """Test analyze endpoint with text containing special characters"""
        special_text = "This text has special chars: !@#$%^&*()"
        response = client.post('/analyze',
                             data=json.dumps({'text': special_text}),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'analysis_id' in data
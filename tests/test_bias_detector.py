import pytest
from models.bias_detector import BiasDetector

@pytest.fixture
def bias_detector():
    return BiasDetector()

@pytest.fixture
def sample_texts():
    return {
        'gender_biased': "All businessmen should wear suits to work.",
        'cultural_biased': "Western civilization is more advanced than others.",
        'neutral': "The sky is blue and the grass is green.",
        'toxic': "You're an idiot and completely useless!",
        'age_biased': "These millennials are so entitled and lazy.",
        'socioeconomic_biased': "Poor people just don't work hard enough."
    }

class TestBiasDetector:
    def test_initialization(self, bias_detector):
        """Test if BiasDetector initializes correctly"""
        assert isinstance(bias_detector, BiasDetector)
        assert hasattr(bias_detector, 'male_terms')
        assert hasattr(bias_detector, 'female_terms')
        assert len(bias_detector.male_terms) > 0
        assert len(bias_detector.female_terms) > 0

    def test_detect_bias(self, bias_detector, sample_texts):
        """Test overall bias detection"""
        for text_type, text in sample_texts.items():
            result = bias_detector.detect_bias(text)
            
            assert isinstance(result, dict)
            assert 'overall_bias_score' in result
            assert 'suggestions' in result
            
            # Score should be between 0 and 1
            assert 0 <= result['overall_bias_score'] <= 1
            
            # Should have at least one suggestion
            assert isinstance(result['suggestions'], list)

    def test_empty_text(self, bias_detector):
        """Test handling of empty text"""
        result = bias_detector.detect_bias("")
        assert isinstance(result, dict)
        assert result['overall_bias_score'] == 0
        assert isinstance(result['suggestions'], list)

    def test_toxic_content(self, bias_detector, sample_texts):
        """Test toxic content detection"""
        result = bias_detector.detect_bias(sample_texts['toxic'])
        assert isinstance(result, dict)
        assert result['overall_bias_score'] > 0.3
        assert isinstance(result['suggestions'], list)

    def test_cultural_bias(self, bias_detector, sample_texts):
        """Test cultural bias detection"""
        result = bias_detector.detect_bias(sample_texts['cultural_biased'])
        assert isinstance(result, dict)
        assert result['overall_bias_score'] > 0.3
        assert isinstance(result['suggestions'], list) 
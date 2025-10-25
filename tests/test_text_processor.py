import pytest
from models.text_processor import TextProcessor

@pytest.fixture
def text_processor():
    return TextProcessor()

@pytest.fixture
def sample_text():
    return """This is a sample text with multiple sentences.
    It contains various elements to test. The text processor
    should handle this properly."""

class TestTextProcessor:
    def test_initialization(self, text_processor):
        """Test if TextProcessor initializes correctly"""
        assert isinstance(text_processor, TextProcessor)
        assert hasattr(text_processor, 'stop_words')
        assert len(text_processor.stop_words) > 0

    def test_preprocess(self, text_processor, sample_text):
        """Test text preprocessing functionality"""
        result = text_processor.preprocess(sample_text)
        
        # Check if all expected keys are present
        assert isinstance(result, dict)
        assert all(key in result for key in [
            'original_text',
            'cleaned_text',
            'sentences',
            'words',
            'filtered_words',
            'stats'
        ])
        
        # Check if original text is preserved
        assert result['original_text'] == sample_text
        
        # Check if words are properly extracted
        assert len(result['words']) > 0
        assert all(isinstance(word, str) for word in result['words'])
        
        # Check if filtered words exclude stop words
        assert len(result['filtered_words']) <= len(result['words'])

    def test_clean_text(self, text_processor):
        """Test text cleaning functionality"""
        messy_text = "  Multiple    spaces   and\ttabs\n\nand newlines  "
        cleaned = text_processor._clean_text(messy_text)
        assert isinstance(cleaned, str)
        assert "  " not in cleaned  # No double spaces
        assert cleaned.strip() == cleaned  # No leading/trailing whitespace

    def test_special_characters(self, text_processor):
        """Test handling of text with special characters"""
        special_text = "This text has special chars: !@#$%^&*()"
        result = text_processor.preprocess(special_text)
        assert result['original_text'] == special_text
        assert len(result['words']) > 0 
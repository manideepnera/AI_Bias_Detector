import pytest
from models.fairness_evaluator import FairnessEvaluator

@pytest.fixture
def fairness_evaluator():
    return FairnessEvaluator()

@pytest.fixture
def sample_texts():
    return {
        'balanced': """
            The team consists of people from various backgrounds.
            Both men and women contribute equally to the project.
            Young and experienced professionals work together.
        """,
        'unbalanced': """
            The company only hires young programmers.
            All managers are male and from western countries.
            They don't consider candidates from different backgrounds.
        """,
        'neutral': "The software performs calculations accurately."
    }

@pytest.fixture
def sample_bias_results():
    return {
        'bias_detected': True,
        'bias_types': ['gender', 'age'],
        'bias_scores': {
            'gender': 0.7,
            'age': 0.6,
            'cultural': 0.3
        }
    }

class TestFairnessEvaluator:
    def test_initialization(self, fairness_evaluator):
        """Test if FairnessEvaluator initializes correctly"""
        assert isinstance(fairness_evaluator, FairnessEvaluator)
        assert hasattr(fairness_evaluator, 'protected_attributes')
        assert hasattr(fairness_evaluator, 'keywords')
        assert len(fairness_evaluator.protected_attributes) > 0

    def test_evaluate_fairness(self, fairness_evaluator, sample_texts, sample_bias_results):
        """Test fairness evaluation for different texts"""
        # Test balanced text
        balanced_result = fairness_evaluator.evaluate_fairness(
            sample_texts['balanced'],
            sample_bias_results
        )
        assert isinstance(balanced_result, dict)
        assert 'fairness_score' in balanced_result
        assert balanced_result['fairness_score'] >= 0.5

        # Test unbalanced text
        unbalanced_result = fairness_evaluator.evaluate_fairness(
            sample_texts['unbalanced'],
            sample_bias_results
        )
        assert isinstance(unbalanced_result, dict)
        assert unbalanced_result['fairness_score'] <= 0.7

    def test_empty_input(self, fairness_evaluator):
        """Test handling of empty input"""
        result = fairness_evaluator.evaluate_fairness("", {})
        assert isinstance(result, dict)
        assert 'fairness_score' in result
        assert result['fairness_score'] >= 0

    def test_neutral_text(self, fairness_evaluator, sample_texts, sample_bias_results):
        """Test evaluation of neutral text"""
        result = fairness_evaluator.evaluate_fairness(
            sample_texts['neutral'],
            sample_bias_results
        )
        assert isinstance(result, dict)
        assert 'fairness_score' in result
        assert result['fairness_score'] >= 0

    def test_protected_attributes_coverage(self, fairness_evaluator):
        """Test if all protected attributes are properly evaluated"""
        for attr in fairness_evaluator.protected_attributes:
            assert attr in fairness_evaluator.keywords
            assert len(fairness_evaluator.keywords[attr]) > 0
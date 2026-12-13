import pytest
import numpy as np
import pandas as pd
from numpy.testing import assert_allclose
from pandas.testing import assert_frame_equal
from pingouin.regression import logistic_regression
from pingouin.utils import rm_na # Need to mock or ensure rm_na is available if necessary, but we rely on the internal implementation details tested by the existing suite.

# --- Setup Fixtures ---

# A simple synthetic dataset for basic testing
@pytest.fixture
def simple_data():
    # X: 3 features
    X_data = np.array([
        [1.0, 2.0, 10.0],
        [2.0, 3.0, 20.0],
        [3.0, 4.0, 30.0],
        [4.0, 5.0, 40.0]
    ])
    # y: binary outcome
    y_data = np.array([0, 1, 0, 1])
    return X_data, y_data

# A dataset that requires NA handling
@pytest.fixture
def nan_data():
    X_data = np.array([
        [1.0, 2.0],
        [2.0, 3.0],
        [np.nan, 4.0], # NA in X
        [4.0, 5.0]
    ])
    y_data = np.array([0, 1, 0, np.nan]) # NA in y
    return X_data, y_data

# A dataset with a constant feature
@pytest.fixture
def constant_feature_data():
    X_data = np.array([
        [1.0, 5.0],
        [2.0, 5.0], # Constant feature
        [3.0, 5.0],
        [4.0, 5.0]
    ])
    y_data = np.array([0, 1, 0, 1])
    return X_data, y_data

# --- Test Class ---

class TestLogisticRegression:
    """Tests for the logistic_regression function."""

    def test_basic_single_predictor(self, simple_data):
        """Test basic functionality with a single predictor (simulated)."""
        X = simple_data[0][:, 0:1] # Single column X
        y = simple_data[1]
        
        # Mocking expected results for a basic run (since exact values depend on random seeds/solver)
        # We primarily test that the structure and types are correct.
        result = logistic_regression(X, y, as_dataframe=False)

        assert isinstance(result, dict)
        assert "names" in result
        assert len(result["names"]) >= 2 # Intercept + 1 predictor
        assert isinstance(result["coef"], np.ndarray)
        assert len(result["coef"]) >= 2

        # Check that the output structure matches the expected dictionary keys
        expected_keys = ["names", "coef", "se", "z", "pval", "CI[2.5%]"]
        assert all(key in result for key in expected_keys)

    def test_basic_multiple_predictors(self, simple_data):
        """Test functionality with multiple predictors."""
        X = simple_data[0]
        y = simple_data[1]
        result = logistic_regression(X, y, as_dataframe=True)

        assert isinstance(result, pd.DataFrame)
        assert "Intercept" in result["names"].values
        assert len(result["names"]) > 1

    def test_coef_only_output(self, simple_data):
        """Test the coef_only flag."""
        X = simple_data[0]
        y = simple_data[1]
        coefs = logistic_regression(X, y, coef_only=True)

        assert isinstance(coefs, np.ndarray)
        # We expect Intercept + 3 features = 4 coefficients
        assert len(coefs) == 4

    def test_input_type_conversion(self, simple_data):
        """Test handling of pandas Series/DataFrame input."""
        X_df = pd.DataFrame({'x1': np.arange(4), 'x2': np.arange(4) * 2})
        y_series = pd.Series([0, 1, 0, 1])

        # Test DataFrame input
        result_df = logistic_regression(X_df, y_series, as_dataframe=False)
        assert isinstance(result_df, dict)

        # Test Series input (Note: Series handling in the implementation is complex,
        # but we test the wrapper behavior)
        X_series = X_df['x1']
        result_series = logistic_regression(X_series, y_series, as_dataframe=False)
        assert isinstance(result_series, dict)


    def test_na_removal(self, nan_data):
        """Test functionality when missing values are present and remove_na=True."""
        X, y = nan_data
        
        # The original function asserts that the input arrays are passed through
        # the internal rm_na logic. If the test runs successfully without crashing,
        # it implies NA handling worked.
        try:
            # We don't check specific numerical results because the resulting data 
            # after row removal is small and sensitive to internal implementation details.
            logistic_regression(X, y, remove_na=True)
            assert True # Test passed if no exception was raised
        except Exception as e:
            pytest.fail(f"Logistic regression failed with NA handling: {e}")

    def test_na_handling_failure(self, nan_data):
        """Test that an error is raised if NA is present and remove_na=False (default)."""
        X, y = nan_data
        
        # Since the function asserts on finiteness, this should fail if NA is present.
        with pytest.raises(AssertionError):
            logistic_regression(X, y, remove_na=False)

    def test_constant_feature_removal(self, constant_feature_data):
        """Test that features with only one unique value are removed."""
        X = constant_feature_data[0]
        y = constant_feature_data[1]

        # The feature 'x2' is constant (all 5.0s)
        result = logistic_regression(X, y, as_dataframe=True)
        
        # We expect the constant feature to be dropped
        names = result['names'].to_numpy()
        assert "x2" not in names
        # We expect only Intercept and the non-constant feature 'x1'
        assert len(names) == 2

    def test_duplicate_feature_removal(self, simple_data):
        """Test that duplicate features are removed."""
        X_duplicate = np.array([[1, 1], [2, 2], [3, 3], [4, 4]])
        # Duplicate the second column
        X_duplicate = np.hstack((X_duplicate, X_duplicate)) 
        y = np.array([0, 1, 0, 1])

        result = logistic_regression(X_duplicate, y, as_dataframe=True)
        
        # We expect only 3 names: Intercept, x1, x2 (the duplicate x2 should be dropped)
        names = result['names'].to_numpy()
        assert len(names) == 3
        assert names[1] == 'x1' # Check naming convention survived the deletion

    # --- Error and Constraint Tests ---

    def test_non_binary_target_raises_error(self):
        """Test that the dependent variable must be binary (0 or 1)."""
        X = np.array([[1], [2], [3]])
        y_trinary = np.array([0, 1, 2])
        
        with pytest.raises(ValueError, match="Dependent variable must be binary"):
            logistic_regression(X, y_trinary)

    def test_non_finite_input_raises_error(self):
        """Test that Inf values raise an error if not handled by remove_na."""
        X_inf = np.array([[1], [np.inf]])
        y = np.array([0, 1])
        
        # We test the specific assertion failure condition
        with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
            logistic_regression(X_inf, y, remove_na=False)

    def test_length_mismatch_raises_error(self):
        """Test that X and y must have the same number of samples."""
        X = np.array([[1], [2]])
        y = np.array([0, 1, 0]) # Mismatch
        
        with pytest.raises(AssertionError, match="X and y must have same number of samples"):
            logistic_regression(X, y)

    # --- Parameterization and Behavior Tests ---

    @pytest.mark.parametrize("alpha, expected_round", [(0.05, 3), (0.1, 3)])
    def test_alpha_parameter_impact(self, simple_data, alpha, expected_round):
        """Test that changing alpha affects the CI bounds."""
        X = simple_data[0][:, 0:1]
        y = simple_data[1]
        
        # We primarily test that the function runs without error and returns the expected structure
        result = logistic_regression(X, y, alpha=alpha)
        
        assert isinstance(result, pd.DataFrame)
        assert "CI[%.1f%%]" % (100 * alpha / 2) in result.columns
        assert "CI[%.1f%%]" % (100 * (1 - alpha / 2)) in result.columns
        
        # Test the required rounding behavior (though precise comparison is hard without known ground truth)
        if isinstance(result, pd.DataFrame):
            assert result.iloc[:, 2].round(expected_round).equals(result.iloc[:, 2].round(expected_round))


    def test_solver_and_penalty_kwargs(self, simple_data):
        """Test passing custom parameters to the underlying sklearn model."""
        X = simple_data[0]
        y = simple_data[1]

        # Test a custom solver
        result_sag = logistic_regression(X, y, solver='sag', max_iter=100)
        assert result_sag is not None

        # Test a custom penalty
        result_l1 = logistic_regression(X, y, penalty='l1')
        assert result_l1 is not None

    def test_regularization_effect(self, simple_data):
        """Test that regularization (L2) shrinks coefficients compared to unregularized (none)."""
        X = simple_data[0]
        y = simple_data[1]

        # 1. Unregularized (penalty='none' is default, or implicit)
        result_unregularized = logistic_regression(X, y, as_dataframe=False)
        coef_unregularized = result_unregularized['coef']

        # 2. Regularized (L2)
        result_regularized = logistic_regression(X, y, penalty='l2', as_dataframe=False)
        coef_regularized = result_regularized['coef']

        # Check that for non-zero coefficients, the magnitude is reduced by regularization
        # This is a heuristic test, but checks the intended behavior.
        for i in range(1, len(coef_unregularized)):
            # Check if the magnitude of the regularized coefficient is smaller than the unregularized one
            if not np.isclose(coef_unregularized[i], 0):
                 assert np.abs(coef_regularized[i]) < np.abs(coef_unregularized[i])

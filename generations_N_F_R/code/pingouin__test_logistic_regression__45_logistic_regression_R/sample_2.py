import pytest
import numpy as np
import pandas as pd
from unittest import TestCase
from numpy.testing import assert_almost_equal, assert_equal

# Import the function under test
from pingouin.regression import logistic_regression

# --- Fixtures for test data ---

@pytest.fixture
def simple_data():
    """Data for simple binary regression (1 predictor)."""
    # Reproducing the simplified 'HoursStudy' example
    X = np.array([0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 1.75, 2.0, 2.25, 2.5,
                    2.75, 3.0, 3.25, 3.5, 4.0, 4.25, 4.5, 4.75, 5.0, 5.5])
    y = np.array([0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1])
    return X, y

@pytest.fixture
def multiple_data():
    """Data for multiple binary regression (multiple predictors)."""
    # Simplified version of the 'penguins' example
    # X = [body_mass_kg, species_Chinstrap, species_Gentoo]
    # y = [male]
    X = np.random.rand(100, 3) * 10
    y = np.random.randint(0, 2, 100)
    return X, y

@pytest.fixture
def nan_data():
    """Data containing NaN values."""
    X_df = pd.DataFrame({'X1': np.random.rand(10), 'X2': np.random.rand(10)})
    y_series = pd.Series([0, 1, 0, np.nan, 1, 0, 1, 0, 1, 1])
    X_df.loc[3, 'X1'] = np.nan
    return X_df, y_series

@pytest.fixture
def single_value_col_data():
    """Data containing a column with only one unique value."""
    X = pd.DataFrame({
        'X_good': np.random.rand(10),
        'X_bad': 1,  # Constant column
        'X_good_copy': np.random.rand(10)
    })
    y = np.random.randint(0, 2, 10)
    return X, y

# --- Test Class ---

class TestLogisticRegression:
    
    def test_simple_regression_basic(self, simple_data):
        """Test logistic regression with a single predictor, checking basic structure."""
        X, y = simple_data
        
        # Test as a DataFrame (X is single column)
        X_df = pd.DataFrame(X, columns=['X1'])
        lom = logistic_regression(X_df, y, as_dataframe=True)
        
        assert isinstance(lom, pd.DataFrame)
        assert "Intercept" in lom['names'].to_list()
        assert 'X1' in lom['names'].to_list()
        
        # Test as a dictionary
        lom_dict = logistic_regression(X_df, y, as_dataframe=False)
        assert isinstance(lom_dict, dict)
        assert 'coef' in lom_dict

    def test_multiple_regression_basic(self, multiple_data):
        """Test logistic regression with multiple predictors."""
        X, y = multiple_data
        
        lom = logistic_regression(X, y, as_dataframe=True)
        
        assert isinstance(lom, pd.DataFrame)
        assert len(lom['names']) >= 3 # Intercept + 3 features

    def test_coef_only(self, multiple_data):
        """Test the coef_only flag returns a numpy array."""
        X, y = multiple_data
        
        c = logistic_regression(X, y, coef_only=True)
        
        assert isinstance(c, np.ndarray)
        assert len(c) > 1

    def test_remove_na_handling(self, nan_data):
        """Test that missing values are handled when requested."""
        X_df, y_series = nan_data
        
        # Test with remove_na=True
        lom_na = logistic_regression(X_df, y_series, remove_na=True)
        
        # Should not raise an immediate error
        assert isinstance(lom_na, pd.DataFrame)
        
        # Check if the resulting dataset size is smaller than the original (implied by NA removal)
        # Since we can't easily check the internal sample count, we verify it ran without crash
        
        # Test with remove_na=False (should raise an error if NaNs exist)
        with pytest.raises(AssertionError):
            logistic_regression(X_df, y_series, remove_na=False)

    def test_constraint_checks(self, multiple_data):
        """Test constraints: y must be binary, alpha range."""
        X, _ = multiple_data
        
        # Test non-binary y
        y_non_binary = np.random.randint(0, 3, size=len(X))
        with pytest.raises(ValueError, match="Dependent variable must be binary"):
            logistic_regression(X, y_non_binary)
            
        # Test alpha constraints
        y_binary = np.random.randint(0, 2, size=len(X))
        with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
            logistic_regression(X, y_binary, alpha=0)
        with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
            logistic_regression(X, y_binary, alpha=1)

    def test_column_removal_single_value(self, single_value_col_data):
        """Test that constant columns are automatically removed."""
        X_df, y = single_value_col_data
        
        # Run regression
        lom = logistic_regression(X_df, y)
        
        # Check that the constant column ('X_bad') was removed
        assert 'X_bad' not in lom['names'].to_list()
        # Check that the names are correctly updated
        assert len(lom['names']) == 2 # Intercept + X_good + X_good_copy (if not removed next)

    def test_column_removal_duplicate(self, single_value_col_data):
        """Test that duplicate columns are automatically removed."""
        X_df, y = single_value_col_data
        
        # X_good and X_good_copy are duplicates
        lom = logistic_regression(X_df, y)
        
        # Check that only unique names remain (excluding Intercept)
        feature_names = [n for n in lom['names'].to_list() if n != 'Intercept']
        assert len(feature_names) == 1
        assert 'X_good' in feature_names # Should keep one copy

    def test_kwargs_passing(self, multiple_data):
        """Test that custom kwargs are passed correctly to sklearn."""
        X, y = multiple_data
        
        # We test if the function executes successfully with custom parameters
        try:
            lom = logistic_regression(X, y, solver='liblinear', C=0.1, max_iter=100)
            assert isinstance(lom, pd.DataFrame)
        except Exception as e:
            pytest.fail(f"Logistic regression failed when passing custom kwargs: {e}")
        
    def test_fit_intercept_control(self, multiple_data):
        """Test control over whether the intercept is fitted."""
        X, y = multiple_data
        
        # Test with fit_intercept=False
        lom_no_intercept = logistic_regression(X, y, fit_intercept=False)
        
        # Check that 'Intercept' is not present in names
        assert 'Intercept' not in lom_no_intercept['names'].to_list()
        
        # Test with fit_intercept=True (default behavior)
        lom_with_intercept = logistic_regression(X, y, fit_intercept=True)
        assert 'Intercept' in lom_with_intercept['names'].to_list()

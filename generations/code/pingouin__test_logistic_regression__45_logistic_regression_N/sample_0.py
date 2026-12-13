import numpy as np
import pandas as pd
import pytest
from pingouin.regression import logistic_regression
import warnings
from unittest.mock import patch

# Helper function to create a basic binary dataset
def create_synthetic_data(n_samples=10, n_features=2):
    # Create X: Features
    X = np.random.rand(n_samples, n_features) * 10
    # Create y: Binary target (e.g., probability > 0.5 is 1)
    y = (np.sum(X, axis=1) > 10).astype(int)
    
    X_df = pd.DataFrame(X, columns=[f'x{i+1}' for i in range(n_features)])
    y_series = pd.Series(y, name='y')
    return X_df, y_series

# --- Test Cases for Basic Functionality and Structure ---

def test_basic_single_feature_regression():
    """Test logistic regression with a single predictor."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=1)
    
    results = logistic_regression(X_df.iloc[:, 0], y_series)
    
    # Check output type (default is DataFrame)
    assert isinstance(results, pd.DataFrame)
    
    # Check structural integrity
    assert 'names' in results.columns
    assert 'coef' in results.columns
    assert 'pval' in results.columns
    assert len(results) == 2 # Intercept + 1 feature
    
    # Check that coefficients are numeric
    assert np.issubdtype(results['coef'].dtype, np.floating)

def test_multiple_feature_regression():
    """Test logistic regression with multiple predictors."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=3)
    X_multi = X_df.iloc[:, :3]
    
    results = logistic_regression(X_multi, y_series)
    
    # Check structural integrity
    assert isinstance(results, pd.DataFrame)
    assert len(results) == 4 # Intercept + 3 features

def test_coef_only_return_type():
    """Test the behavior when coef_only=True."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=2)
    
    results = logistic_regression(X_df, y_series, coef_only=True)
    
    # Check that the output is a numpy array
    assert isinstance(results, np.ndarray)
    # Check that the array size is correct (Intercept + 2 features)
    assert results.shape[0] == 3

def test_as_dataframe_false():
    """Test returning results as a dictionary."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=2)
    
    results = logistic_regression(X_df, y_series, as_dataframe=False)
    
    # Check that the output is a dictionary
    assert isinstance(results, dict)
    # Check that keys are present
    assert 'names' in results
    assert 'coef' in results

# --- Test Cases for Input Handling and Constraints ---

def test_input_as_numpy_array():
    """Test functionality when inputs are raw NumPy arrays."""
    X = np.random.rand(20, 2)
    y = (np.random.rand(20) > 0.5).astype(int)
    
    # This should run without error
    results = logistic_regression(X, y)
    assert isinstance(results, pd.DataFrame)
    assert len(results) > 0

def test_assertion_non_binary_y():
    """Test that a ValueError is raised if y is not binary (0 or 1)."""
    X_df, _ = create_synthetic_data()
    y_non_binary = np.random.choice([0, 1, 2], size=20) # y contains 2
    
    with pytest.raises(ValueError, match="Dependent variable must be binary."):
        logistic_regression(X_df, y_non_binary)

def test_assertion_length_mismatch():
    """Test that an AssertionError is raised if X and y have different lengths."""
    X_df, _ = create_synthetic_data()
    y_short = np.random.choice([0, 1], size=10) # Shorter y
    
    with pytest.raises(AssertionError, match="X and y must have same number of samples"):
        logistic_regression(X_df, y_short)

def test_handling_of_constant_feature():
    """Test that features with zero variance are removed."""
    # Create a dataset where the second feature is constant
    X = np.random.rand(20, 2)
    X[:, 1] = 5.0 
    y = (np.random.rand(20) > 0.5).astype(int)
    
    # The expected number of features after removal is 1 (Intercept + x1)
    results = logistic_regression(X, y)
    
    # The number of rows should be 2 (Intercept + 1 remaining feature)
    assert len(results) == 2
    
    # Check that the feature names reflect the removal
    assert 'x2' not in results['names'].values

# --- Test Cases for Cleaning and Parameters ---

def test_remove_na_functionality():
    """Test that the function handles NaN values correctly when remove_na=True."""
    # Create data with NaNs
    X_data = np.array([[1.0, 2.0], [np.nan, 2.0], [3.0, 4.0]])
    y_data = np.array([0, 1, np.nan])
    
    # When remove_na=True, the function should proceed without crashing
    # and operate on the non-NaN rows (N=2)
    results = logistic_regression(X_data, y_data, remove_na=True)
    
    # We cannot check the exact coefficients, but we verify it did not raise
    # a target NaN/Inf assertion error.
    assert isinstance(results, pd.DataFrame)

def test_na_handling_failure():
    """Test that the function raises an error if NaN exists and remove_na=False (default)."""
    X_data = np.array([[1.0, 2.0], [np.nan, 2.0]])
    y_data = np.array([0, 1])
    
    # The function logic asserts that X_gd (X is finite) is True
    with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
        logistic_regression(X_data, y_data, remove_na=False)

def test_sklearn_parameter_passing():
    """Test passing custom arguments (like solver or max_iter) to sklearn."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=1)
    
    # Test passing a specific solver
    results = logistic_regression(X_df, y_series, solver='liblinear')
    
    # If the function completes successfully, the parameter passing worked.
    assert isinstance(results, pd.DataFrame)

def test_alpha_parameter_effect():
    """Test that the alpha parameter changes the confidence interval width."""
    X_df, y_series = create_synthetic_data(n_samples=20, n_features=1)
    
    # Test with a small alpha (narrow CI)
    results_tight = logistic_regression(X_df, y_series, alpha=0.01)
    
    # Test with a large alpha (wide CI)
    results_wide = logistic_regression(X_df, y_series, alpha=0.5)
    
    # The range (UL - LL) should be different
    ci_tight_width = results_tight['CI[0.5%]'].iloc[1] - results_tight['CI[99.5%]'].iloc[1]
    ci_wide_width = results_wide['CI[25.0%]'].iloc[1] - results_wide['CI[75.0%]'].iloc[1]
    
    # The relationship between alpha and CI width is expected: 0.01 -> tighter
    # Due to the random nature of the data, we assert the widths are likely different.
    # This test is more behavioral than strictly numerical.
    assert ci_tight_width < ci_wide_width

# --- Test Case for edge case: single feature 1D input ---

def test_single_feature_1d_input():
    """Test when X is a 1-dimensional array (requires internal reshaping)."""
    X = np.random.rand(20)
    y = (np.random.rand(20) > 0.5).astype(int)
    
    # The function should handle the 1D input correctly
    results = logistic_regression(X, y)
    
    # Check output structure (1 feature + intercept)
    assert len(results) == 2
    assert isinstance(results, pd.DataFrame)

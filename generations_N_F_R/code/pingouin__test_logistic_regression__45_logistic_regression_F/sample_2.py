import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from pandas.testing import assert_frame_equal
from numpy.testing import assert_almost_equal

# --- Fixtures/Setup ---

@pytest.fixture
def simple_data():
    """A simple dataset suitable for logistic regression."""
    # X: [1, 2, 3, 4, 5]
    # y: [0, 1, 1, 0, 1] (Binary)
    X = pd.Series([1, 2, 3, 4, 5], name='X1')
    y = pd.Series([0, 1, 1, 0, 1], name='Y')
    return X, y

@pytest.fixture
def multiple_feature_data():
    """A dataset with multiple features and binary outcome."""
    # X: 3 features
    X = pd.DataFrame({
        'F1': np.random.rand(10),
        'F2': np.random.rand(10) * 2,
        'F3': np.random.randint(0, 2, 10)
    })
    # y: binary outcome
    y = pd.Series(np.random.randint(0, 2, 10))
    return X, y

@pytest.fixture
def data_with_na():
    """A dataset containing NaN values."""
    X = pd.DataFrame({
        'F1': [1.0, 2.0, np.nan, 4.0],
        'F2': [10.0, np.nan, 30.0, 40.0]
    })
    y = pd.Series([0, 1, 0, 1])
    # Introduce a NaN in Y
    y_nan = y.copy()
    y_nan.iloc[2] = np.nan
    return X, y_nan

# --- Test Suite ---

def test_logistic_regression_single_predictor_basic(simple_data):
    """Test basic functionality with a single predictor."""
    X, y = simple_data
    # Use a small, fixed alpha for predictability
    alpha = 0.1
    
    results = logistic_regression(X, y, alpha=alpha, as_dataframe=False)
    
    assert isinstance(results, dict)
    assert 'coef' in results
    assert 'se' in results
    assert len(results['coef']) == 2  # Intercept + 1 feature
    
    # Check the structure
    assert results['names'][0] == 'Intercept'
    assert results['names'][1] == 'X1'

def test_logistic_regression_multiple_predictors_dataframe(multiple_feature_data):
    """Test functionality with multiple predictors (DataFrame input)."""
    X, y = multiple_feature_data
    
    results = logistic_regression(X, y, as_dataframe=True)
    
    assert isinstance(results, pd.DataFrame)
    # Check if the number of features + intercept is correct
    assert results.shape[0] == X.shape[1] + 1 
    assert 'Intercept' in results['names'].values
    assert results['names'].tolist()[0] == 'Intercept'

def test_logistic_regression_input_types(simple_data):
    """Test that the function accepts different input types (Series vs NumPy)."""
    X_series, y_series = simple_data
    
    # Test Series input
    results_s = logistic_regression(X_series, y_series, as_dataframe=False)
    assert isinstance(results_s, dict)
    
    # Test NumPy input
    X_np = X_series.to_numpy()
    y_np = y_series.to_numpy()
    results_np = logistic_regression(X_np, y_np, as_dataframe=False)
    assert isinstance(results_np, dict)
    
    # Test NumPy input with multiple features
    X_multi_np = np.column_stack([np.random.rand(5), np.random.rand(5)])
    y_multi_np = np.random.randint(0, 2, 5)
    results_multi_np = logistic_regression(X_multi_np, y_multi_np, as_dataframe=False)
    assert len(results_multi_np['coef']) == 3 # Intercept + 2 features

def test_logistic_regression_coef_only(simple_data):
    """Test the coef_only functionality."""
    X, y = simple_data
    
    coef_result = logistic_regression(X, y, coef_only=True)
    
    assert isinstance(coef_result, np.ndarray)
    assert coef_result.shape[0] == 2
    
    # Verify that the result is indeed the coefficient vector
    # (We cannot assert exact values without a known seed/R reference, but we can check shape)
    pass 

def test_logistic_regression_remove_na(data_with_na):
    """Test that the function handles NaN values when remove_na=True."""
    X, y = data_with_na
    
    # X has 4 samples, but 1 row has NaN in Y.
    # With remove_na=True, the row with NaN in Y should be dropped.
    # The remaining data size should be 3.
    
    # Check if the function runs without error
    results = logistic_regression(X, y, remove_na=True, as_dataframe=False)
    
    assert isinstance(results, dict)
    # We can't check the exact output, but we confirm execution succeeded
    assert len(results['coef']) == 2

def test_logistic_regression_input_validation_non_binary_y():
    """Test error handling when y is not binary."""
    X = pd.Series([1, 2, 3])
    y = pd.Series([0, 1, 2]) # Non-binary
    
    with pytest.raises(ValueError, match="Dependent variable must be binary."):
        logistic_regression(X, y)

def test_logistic_regression_feature_selection_constant_column():
    """Test that constant columns are removed."""
    X = pd.DataFrame({
        'F1': [1, 2, 3],
        'F2': [1, 1, 1], # Constant feature
        'F3': [2, 3, 2]
    })
    y = pd.Series([0, 1, 0])
    
    # The constant column F2 should be dropped internally
    results = logistic_regression(X, y, as_dataframe=True)
    
    # Expected names: Intercept, F1, F3
    assert len(results['names']) == 3
    assert 'F2' not in results['names']
    assert 'Intercept' in results['names']

def test_logistic_regression_feature_selection_duplicate_columns():
    """Test that duplicate columns are removed."""
    X = pd.DataFrame({
        'F1': [1, 2, 3],
        'F2': [1, 2, 3], # Duplicate of F1
        'F3': [1, 2, 3]  # Duplicate of F1
    })
    y = pd.Series([0, 1, 0])
    
    # Only F1 (or F3) should remain, plus the intercept
    results = logistic_regression(X, y, as_dataframe=True)
    
    # Expected names: Intercept, F1
    assert len(results['names']) == 2
    assert 'F2' not in results['names']
    assert 'F3' not in results['names']

def test_logistic_regression_custom_kwargs(simple_data):
    """Test passing custom parameters to sklearn (e.g., solver, C)."""
    X, y = simple_data
    
    # Test a custom solver
    results = logistic_regression(X, y, solver='liblinear', alpha=0.01)
    
    assert isinstance(results, dict)
    # Check that the function ran successfully using the specified parameter
    assert 'CI[1.0%]' in results 
    
    # Test a custom C parameter (regularization strength)
    results_regularized = logistic_regression(X, y, C=0.1, as_dataframe=False)
    assert 'CI[1.0%]' in results_regularized
    
def test_logistic_regression_fit_intercept_false(simple_data):
    """Test forcing the model to not include an intercept."""
    X, y = simple_data
    
    # Note: We must pass X as a NumPy array here if we want to explicitly control
    # the intercept parameter, as Pingouin's wrapper logic might add it internally.
    # We rely on the internal `fit_intercept=False` behavior if available.
    X_np = X.to_numpy()
    y_np = y.to_numpy()
    
    results = logistic_regression(
        X_np, y_np, fit_intercept=False, as_dataframe=False
    )
    
    # If intercept is forced off, the coefficient vector should only contain the features (1 element)
    assert len(results['names']) == 1 
    assert results['names'][0] == 'x1' # The internal name generation changes if intercept is disabled
    
def test_logistic_regression_single_feature_single_sample_edge_case():
    """Test handling of very small datasets (though results might be unstable)."""
    # A single sample cannot produce meaningful regression results, but should not crash.
    X = pd.DataFrame({'F1': [1.0]})
    y = pd.Series([0])
    
    # The internal checks (e.g., feature variance) might prevent execution, 
    # but if they pass, the function should complete without error.
    results = logistic_regression(X, y, as_dataframe=False)
    
    # If the internal checks are robust, this should run, resulting in 2 coefficients
    assert isinstance(results, dict)
    assert len(results['coef']) == 2

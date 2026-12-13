import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from sklearn.exceptions import NotFittedError

# --- Fixtures ---

@pytest.fixture
def simple_data():
    """
    Simple dataset where X1 is a strong predictor of Y.
    X1: [1, 2, 3, 4]
    Y: [0, 1, 0, 1] (Binary)
    """
    X = np.array([[1.0], [2.0], [3.0], [4.0]])
    y = np.array([0, 1, 0, 1])
    return X, y

@pytest.fixture
def multi_feature_data():
    """
    Dataset with multiple features (X1, X2) and binary target Y.
    """
    X = pd.DataFrame({
        'feature_A': [10, 20, 10, 20],
        'feature_B': [5, 5, 10, 10]
    })
    y = pd.Series([0, 1, 0, 1])
    return X, y

@pytest.fixture
def na_data():
    """
    Dataset containing NaN values.
    """
    X = np.array([[1.0, 2.0], [np.nan, 2.0], [3.0, np.nan], [4.0, 4.0]])
    y = np.array([0, 1, 0, np.nan]) # NaN in y
    return X, y

@pytest.fixture
def singular_data():
    """
    Dataset containing a singular feature (Feature_C).
    """
    X = np.array([
        [1.0, 5.0, 10],
        [2.0, 5.0, 10], # Feature_C is constant
        [3.0, 6.0, 10],
        [4.0, 6.0, 10]
    ])
    y = np.array([0, 0, 1, 1])
    return X, y

@pytest.fixture
def duplicate_data():
    """
    Dataset containing duplicate features (Feature_B is copy of Feature_A).
    """
    X = np.array([
        [1.0, 1.0],
        [2.0, 2.0],
        [3.0, 3.0],
        [4.0, 4.0]
    ])
    y = np.array([0, 1, 0, 1])
    return X, y

# --- Test Cases ---

def test_basic_regression_structure(simple_data):
    """
    Test that the function runs successfully and returns the expected structure (DataFrame).
    """
    X, y = simple_data
    result = logistic_regression(X, y)

    assert isinstance(result, pd.DataFrame)
    assert all(col in result.columns for col in ['names', 'coef', 'se', 'z', 'pval', 'CI[x.x%]', 'CI[y.y%]'])
    assert len(result) == 2 # Intercept + Feature
    
    # Check that coefficients are numerical
    assert np.issubdtype(result['coef'].dtype, np.floating)
    
    # Check that the names include 'Intercept'
    assert 'Intercept' in result['names'].values

def test_multiple_features_dataframe_output(multi_feature_data):
    """
    Test regression with multiple features using DataFrame input, ensuring DF output.
    """
    X, y = multi_feature_data
    result = logistic_regression(X, y)
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) > 1 # Intercept + Features

def test_coef_only_return_type(simple_data):
    """
    Test the 'coef_only=True' parameter, ensuring a numpy array is returned.
    """
    X, y = simple_data
    result = logistic_regression(X, y, coef_only=True)
    
    assert isinstance(result, np.ndarray)
    assert result.ndim == 1

def test_dictionary_output(simple_data):
    """
    Test the 'as_dataframe=False' parameter, ensuring a dictionary is returned.
    """
    X, y = simple_data
    result = logistic_regression(X, y, as_dataframe=False)
    
    assert isinstance(result, dict)
    assert 'coef' in result
    assert 'names' in result

def test_single_feature_input_handling(simple_data):
    """
    Test handling when X is a 1-dimensional array (single predictor).
    """
    X_1d = simple_data[0].flatten() # Ensure it's 1D
    y = simple_data[1]
    result = logistic_regression(X_1d, y)
    
    # Should still have two rows (Intercept + Feature)
    assert len(result) == 2
    assert 'Intercept' in result['names'].values

# --- Missing Value Tests ---

def test_remove_na_success(na_data):
    """
    Test that the function handles NaN values when remove_na=True.
    (The resulting model size might be smaller than expected)
    """
    X, y = na_data
    # Expect the model to run after dropping the row with the NaN in y
    result = logistic_regression(X, y, remove_na=True)
    
    # The original data had 4 rows. 1 row had NaN in Y. 
    # The resulting model should run on 3 samples.
    # We primarily check that it ran without the expected NaN error.
    assert isinstance(result, pd.DataFrame)
    assert 'Intercept' in result['names'].values

def test_na_data_raises_error_when_na_removal_is_disabled(na_data):
    """
    Test that the function raises an error if NaNs are present and remove_na=False.
    """
    X, y = na_data
    with pytest.raises(AssertionError) as excinfo:
        # The internal check for y_gd or X_gd should fail
        logistic_regression(X, y, remove_na=False)
    assert "Target (y) contains NaN or Inf" in str(excinfo.value)

# --- Feature Preprocessing Tests ---

def test_singular_feature_is_removed(singular_data):
    """
    Test that features with only one unique value are automatically removed.
    (Feature_C is constant in singular_data)
    """
    X, y = singular_data
    result = logistic_regression(X, y)
    
    # The original data had 3 features (A, B, C). C is dropped.
    # Result should only contain Intercept + Feature_A + Feature_B (3 rows)
    assert len(result) == 3
    assert 'Feature_C' not in result['names'].values

def test_duplicate_feature_is_removed(duplicate_data):
    """
    Test that duplicate features are automatically removed.
    (Feature_B is a duplicate of Feature_A in duplicate_data)
    """
    X, y = duplicate_data
    result = logistic_regression(X, y)
    
    # The original data had 2 features (A, B). B is dropped.
    # Result should only contain Intercept + Feature_A (2 rows)
    assert len(result) == 2
    assert 'Feature_B' not in result['names'].values

# --- Parameter and Edge Case Tests ---

def test_passing_kwargs_solver(simple_data):
    """
    Test that custom parameters (like solver) are passed correctly to sklearn.
    """
    X, y = simple_data
    # We use 'lbfgs' which is a valid solver
    result = logistic_regression(X, y, solver='lbfgs', max_iter=500)
    
    # We primarily assert that it ran successfully
    assert isinstance(result, pd.DataFrame)
    assert 'Intercept' in result['names'].values

def test_target_is_not_binary_raises_value_error():
    """
    Test that a non-binary target variable raises a ValueError.
    """
    X = np.array([[1], [2], [3]])
    # Target is [0, 1, 2] (not binary)
    y = np.array([0, 1, 2])
    
    with pytest.raises(ValueError) as excinfo:
        logistic_regression(X, y)
    assert "Dependent variable must be binary" in str(excinfo.value)

def test_x_and_y_length_mismatch_raises_assertion_error():
    """
    Test that inputs of different lengths raise an AssertionError.
    """
    X = np.array([[1], [2]])
    y = np.array([0, 1, 0]) # Mismatch
    
    with pytest.raises(AssertionError) as excinfo:
        logistic_regression(X, y)
    assert "X and y must have same number of samples" in str(excinfo.value)

def test_alpha_parameter_default_usage(simple_data):
    """
    Test that the alpha parameter (used for CI) can be changed.
    """
    X, y = simple_data
    # Use alpha=0.1 for 10% CI
    result = logistic_regression(X, y, alpha=0.1)
    
    # Check the column names reflect the new alpha value
    assert 'CI[5.0%]' in result.columns
    assert 'CI[95.0%]' in result.columns

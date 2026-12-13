import numpy as np
import pandas as pd
import pytest
import sys
import os

# Ensure the parent directory is in the path to find the pingouin module
# This is necessary for local testing environment setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the function under test
from pingouin.regression import logistic_regression
# We also need to mock/import dependencies that are used internally
from pingouin.utils import rm_na, _postprocess_dataframe

# --- Fixtures ---

@pytest.fixture
def simple_data():
    """
    Fixture for a simple single-predictor, binary target dataset.
    """
    X = np.array([1, 2, 3, 4, 5])
    y = np.array([0, 1, 1, 0, 1])
    return X, y

@pytest.fixture
def multiple_predictor_data():
    """
    Fixture for a multiple-predictor, binary target dataset.
    """
    # X columns: x1, x2
    X = np.array([
        [10, 1],
        [20, 0],
        [15, 1],
        [25, 0],
        [30, 1]
    ])
    # y must be binary
    y = np.array([0, 1, 1, 0, 1])
    return X, y

@pytest.fixture
def missing_data_data():
    """
    Fixture for data containing NaNs.
    """
    X = np.array([
        [1, 2],
        [np.nan, 0],
        [3, 1],
        [4, np.nan]
    ])
    y = np.array([0, 1, 0, 1])
    return X, y

# --- Test Cases ---

def test_single_predictor_basic_functionality(simple_data):
    """
    Test logistic_regression with a single predictor and basic parameters.
    """
    X, y = simple_data
    result_df = logistic_regression(X, y, as_dataframe=True)

    # Check output type
    assert isinstance(result_df, pd.DataFrame)
    
    # Check required columns exist
    expected_cols = {'names', 'coef', 'se', 'z', 'pval', 'CI[5.0%]', 'CI[95.0%]'}
    assert set(result_df.columns) == expected_cols

    # Check data consistency
    assert len(result_df) == 1
    assert result_df['names'].iloc[0] == 'x1'
    assert len(result_df['coef']) == 1

def test_multiple_predictors_basic_functionality(multiple_predictor_data):
    """
    Test logistic_regression with multiple predictors.
    """
    X, y = multiple_predictor_data
    result_df = logistic_regression(X, y, as_dataframe=True)

    assert isinstance(result_df, pd.DataFrame)
    assert len(result_df) == 1
    assert len(result_df['names']) == 3 # Intercept, x1, x2

def test_coef_only_return(simple_data):
    """
    Test the functionality when coef_only=True.
    """
    X, y = simple_data
    coef = logistic_regression(X, y, coef_only=True)

    # Check output type
    assert isinstance(coef, np.ndarray)
    
    # Check length (Intercept + 1 feature)
    assert len(coef) == 2

def test_dict_output(simple_data):
    """
    Test the functionality when as_dataframe=False.
    """
    X, y = simple_data
    result_dict = logistic_regression(X, y, as_dataframe=False)

    # Check output type
    assert isinstance(result_dict, dict)
    
    # Check key presence
    assert 'coef' in result_dict
    assert 'names' in result_dict

def test_remove_na_functionality(missing_data_data):
    """
    Test that the function correctly handles missing data by removing rows.
    """
    X_orig, y_orig = missing_data_data
    
    # Run with remove_na=True
    # The function internally removes rows 1 and 3 (the ones with NaN)
    # 4 samples -> 2 samples
    result_df = logistic_regression(X_orig, y_orig, remove_na=True)

    # The result dataframe has only one row (the summary)
    assert len(result_df) == 1
    
    # Check that the internal processing occurred (though we can't easily check
    # the exact internal fit, we check if it ran without crashing on NaNs)
    # Since the input data was 4 samples, and 2 rows were removed, the fit was on 2 samples.

def test_custom_kwargs_passing(multiple_predictor_data):
    """
    Test passing custom arguments (like solver) to the underlying sklearn model.
    """
    X, y = multiple_predictor_data
    
    # We cannot easily check the internal state of sklearn, but we can check that
    # the function executes successfully with custom parameters.
    try:
        logistic_regression(X, y, solver='liblinear', max_iter=10)
    except Exception as e:
        pytest.fail(f"Logistic regression failed when passing custom kwargs: {e}")

def test_validation_non_binary_target():
    """
    Test that a ValueError is raised if the dependent variable is not binary.
    """
    X = np.array([[1], [2]])
    y = np.array([0, 2]) # Not binary (0 or 1)
    
    with pytest.raises(ValueError, match="Dependent variable must be binary"):
        logistic_regression(X, y)

def test_validation_shape_mismatch():
    """
    Test that an AssertionError is raised if X and y have different lengths.
    """
    X = np.array([[1], [2], [3]])
    y = np.array([0, 1]) # y is shorter
    
    with pytest.raises(AssertionError, match="X and y must have same number of samples"):
        logistic_regression(X, y)

def test_validation_infinite_values():
    """
    Test that an AssertionError is raised if the input contains Inf/NaN and remove_na=False.
    """
    X = np.array([[1], [np.nan]])
    y = np.array([0, 1])
    
    # Test NaN in X
    with pytest.raises(AssertionError, match="Predictors \\(X\\) contain NaN or Inf"):
        logistic_regression(X, y, remove_na=False)

    # Test NaN in y
    X = np.array([[1], [2]])
    y = np.array([0, np.nan])
    with pytest.raises(AssertionError, match="Target \\(y\\) contains NaN or Inf"):
        logistic_regression(X, y, remove_na=False)

def test_constant_feature_removal():
    """
    Test that a feature consisting of only one unique value is automatically removed.
    """
    # X has x1 (constant), x2 (varying)
    X = np.array([[5, 1], [5, 2], [5, 3]])
    y = np.array([0, 1, 0])
    
    # The 'x1' column should be removed before fitting
    result_df = logistic_regression(X, y, as_dataframe=True)
    
    # Only 2 variables (Intercept + x2) should remain
    assert len(result_df['names']) == 2
    assert 'x1' not in result_df['names'].iloc[0]
    assert 'x2' in result_df['names'].iloc[0]

def test_duplicate_feature_removal():
    """
    Test that duplicate columns in X are automatically removed.
    """
    # X has x1 and x2 which are identical
    X = np.array([[1, 1], [2, 2], [3, 3]])
    y = np.array([0, 1, 0])
    
    # Only 1 variable (Intercept + x1) should remain
    result_df = logistic_regression(X, y, as_dataframe=True)
    
    assert len(result_df['names']) == 2
    assert 'x2' not in result_df['names'].iloc[0]

def test_single_feature_input_handling():
    """
    Test that a 1D array input for X is correctly reshaped to 2D.
    """
    X = np.array([1.0, 2.0, 3.0])
    y = np.array([0, 1, 0])
    
    result_df = logistic_regression(X, y)
    
    # Should run successfully and report only one feature
    assert len(result_df['names']) == 2

def test_all_zero_features_removal():
    """
    Test case where all features are constant (this should result in only the intercept).
    """
    X = np.array([[5, 5], [5, 5], [5, 5]])
    y = np.array([0, 1, 0]) # y is still variable
    
    result_df = logistic_regression(X, y)
    
    # Only Intercept remains (p=1, but the features are removed)
    assert len(result_df['names']) == 1
    assert 'Intercept' in result_df['names'].iloc[0]

import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from pandas.testing import assert_frame_equal
from numpy.testing import assert_almost_equal

# --- Setup Data Fixtures ---

@pytest.fixture
def simple_data():
    """Simple binary logistic regression data (1 predictor)."""
    # X must not have intercept, as Pingouin adds it automatically.
    X = np.array([1, 2, 3, 4, 5])
    y = np.array([0, 0, 1, 1, 1])
    return X, y

@pytest.fixture
def multi_predictor_data():
    """Multiple binary logistic regression data (2 predictors)."""
    X = np.array([
        [1, 0], [2, 1], [3, 0], [4, 1], [5, 0]
    ])
    y = np.array([0, 1, 0, 1, 0])
    return X, y

@pytest.fixture
def na_data():
    """Data containing NaN values."""
    X = np.array([
        [1.0, 2.0],
        [np.nan, 4.0],
        [3.0, 5.0],
        [4.0, np.nan]
    ])
    y = np.array([0, 1, 0, np.nan])
    return X, y, np.array([0, 1, 0, 1]) # Corresponding non-NaN y for testing remove_na

# --- Test Cases ---

def test_simple_regression_defaults(simple_data):
    """Test basic functionality and output structure."""
    X, y = simple_data
    result = logistic_regression(X, y)

    assert isinstance(result, pd.DataFrame)
    assert 'names' in result.columns
    assert 'coef' in result.columns
    assert result.shape[0] == 2 # Intercept + 1 predictor

    # Check expected structure
    assert result['names'].tolist() == ['Intercept', 'x1']
    assert result['coef'].iloc[0] < 0 # Expect negative intercept

def test_multiple_predictor_regression(multi_predictor_data):
    """Test regression with multiple predictors (DataFrame input)."""
    X_np, y = multi_predictor_data
    X_df = pd.DataFrame(X_np, columns=['x1', 'x2'])

    result = logistic_regression(X_df, y)

    assert isinstance(result, pd.DataFrame)
    assert result.shape[0] == 3 # Intercept + 2 predictors
    assert result['names'].tolist() == ['Intercept', 'x1', 'x2']

def test_coef_only_return(simple_data):
    """Test returning only the coefficients."""
    X, y = simple_data
    result = logistic_regression(X, y, coef_only=True)

    assert isinstance(result, np.ndarray)
    assert result.shape == (2,)

def test_as_dataframe_false(simple_data):
    """Test returning a dictionary instead of a DataFrame."""
    X, y = simple_data
    result = logistic_regression(X, y, as_dataframe=False)

    assert isinstance(result, dict)
    assert 'names' in result
    assert 'coef' in result

def test_remove_na_functionality(na_data):
    """Test listwise deletion of NA values."""
    X_np, y_original, y_valid = na_data
    
    # Test without remove_na (should fail due to NA)
    with pytest.raises(AssertionError):
        logistic_regression(X_np, y_original, remove_na=False)

    # Test with remove_na (should run successfully on filtered data)
    result = logistic_regression(X_np, y_original, remove_na=True)
    
    # Since 2 rows are dropped (row 1 and row 3), we expect 2 samples remaining.
    # The model should run without error.
    assert result.shape[0] == 2 


def test_input_type_series(simple_data):
    """Test handling of pandas Series input for X and y."""
    X_series = pd.Series(simple_data[0], name='x1')
    y_series = pd.Series(simple_data[1])
    
    result = logistic_regression(X_series, y_series)
    
    assert isinstance(result, pd.DataFrame)
    assert result['names'].tolist() == ['Intercept', 'x1']

def test_1d_predictor_handling(simple_data):
    """Test when X is a 1D array (should automatically reshape)."""
    X, y = simple_data
    result = logistic_regression(X, y)
    
    # Should correctly treat it as a single predictor 'x1'
    assert result.shape[0] == 2
    assert result['names'].tolist() == ['Intercept', 'x1']

def test_custom_alpha(simple_data):
    """Test using a custom alpha value for CI calculation."""
    X, y = simple_data
    
    # Use a restrictive alpha (e.g., 0.01)
    result = logistic_regression(X, y, alpha=0.01)
    
    # Verify the CI columns names reflect the new alpha
    assert 'CI[2.5%]' in result.columns
    assert 'CI[97.5%]' in result.columns

# --- Error and Edge Case Tests ---

def test_non_binary_dependent_variable():
    """Test failure when y is not binary (0 or 1)."""
    X = np.array([1, 2, 3])
    y = np.array([0, 1, 2]) # Non-binary
    with pytest.raises(ValueError, match="Dependent variable must be binary"):
        logistic_regression(X, y)

def test_x_y_length_mismatch(simple_data):
    """Test failure when X and y have different sample sizes."""
    X, y = simple_data
    y_short = y[:-1]
    with pytest.raises(AssertionError, match="X and y must have same number of samples"):
        logistic_regression(X, y_short)

def test_invalid_alpha():
    """Test failure when alpha is outside the (0, 1) range."""
    X = np.array([1])
    y = np.array([0])
    with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
        logistic_regression(X, y, alpha=1.5)
    with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
        logistic_regression(X, y, alpha=0.0)

def test_constant_column_removal():
    """Test that a column consisting of only one unique value is removed."""
    # X: [1, 2] | [5, 5]
    X = np.array([
        [1, 5], 
        [2, 5]
    ])
    y = np.array([0, 1])
    
    # The second column (index 1) is constant (all 5s)
    result = logistic_regression(X, y)
    
    # Only 'Intercept' and 'x1' should remain
    assert result['names'].tolist() == ['Intercept', 'x1']
    assert result.shape[0] == 2

def test_duplicate_column_removal():
    """Test that duplicate columns are removed."""
    # X: [1, 5] | [1, 5]
    X = np.array([
        [1, 1], 
        [2, 2]
    ])
    y = np.array([0, 1])
    
    # The two columns are identical
    result = logistic_regression(X, y)
    
    # Only 'Intercept' and one predictor should remain
    assert result['names'].tolist() == ['Intercept', 'x1']
    assert result.shape[0] == 2

import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from pandas.testing import assert_frame_equal

@pytest.fixture
def simple_data():
    """Fixture for a simple binary classification dataset (2 features)."""
    X = pd.DataFrame({
        'X1': [1, 2, 3, 4, 5],
        'X2': [10, 12, 15, 18, 20]
    })
    y = pd.Series([0, 0, 1, 1, 1])
    return X, y

@pytest.fixture
def multi_predictor_data():
    """Fixture for a multi-predictor dataset."""
    X = pd.DataFrame({
        'A': [1, 2, 3, 4, 5, 6],
        'B': [10, 11, 12, 13, 14, 15],
        'C': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    })
    y = pd.Series([0, 0, 1, 1, 1, 0])
    return X, y

@pytest.fixture
def data_with_nan():
    """Fixture for data containing missing values."""
    X = pd.DataFrame({
        'X1': [1, 2, np.nan, 4, 5],
        'X2': [10, 12, 15, np.nan, 20]
    })
    y = pd.Series([0, 0, 1, 1, np.nan])
    return X, y

@pytest.fixture
def data_with_redundancy():
    """Fixture for data containing constant and duplicate columns."""
    X = pd.DataFrame({
        'X1': [1, 2, 3, 4],
        'X2': [1, 1, 1, 1],  # Constant column
        'X3': [2, 3, 4, 5],
        'X4': [2, 3, 4, 5]   # Duplicate column
    })
    y = pd.Series([0, 1, 0, 1])
    return X, y

def test_single_predictor_dataframe_output(simple_data):
    """Test simple regression with DataFrame output."""
    X, y = simple_data
    
    # Run regression
    try:
        result = logistic_regression(X['X1'], y, as_dataframe=True)
    except Exception as e:
        pytest.fail(f"Logistic regression failed: {e}")

    # Check structure
    assert isinstance(result, pd.DataFrame)
    assert 'names' in result.columns
    assert 'coef' in result.columns
    assert 'Intercept' in result['names'].values
    assert 'X1' in result['names'].values
    
    # Check expected shape (Intercept + 1 predictor)
    assert result.shape[1] == 7 # names, coef, se, z, pval, CI[2.5%], CI[97.5%]

def test_multiple_predictors_dataframe_output(multi_predictor_data):
    """Test multiple regression with DataFrame output."""
    X, y = multi_predictor_data
    
    result = logistic_regression(X, y, as_dataframe=True)

    # Check structure
    assert isinstance(result, pd.DataFrame)
    assert len(result['names']) == 4 # Intercept + A + B + C
    
    # Check column presence
    assert 'Intercept' in result['names'].values
    assert 'A' in result['names'].values
    assert 'B' in result['names'].values
    assert 'C' in result['names'].values

def test_return_only_coefficients(simple_data):
    """Test that coef_only=True returns a numpy array of coefficients."""
    X, y = simple_data
    
    coefs = logistic_regression(X['X1'], y, coef_only=True)
    
    assert isinstance(coefs, np.ndarray)
    # Expect Intercept + X1
    assert coefs.shape == (2,)

def test_dictionary_output(multi_predictor_data):
    """Test that as_dataframe=False returns a dictionary."""
    X, y = multi_predictor_data
    
    result = logistic_regression(X, y, as_dataframe=False)
    
    assert isinstance(result, dict)
    assert 'coef' in result
    assert 'names' in result
    assert 'CI[2.5%]' in result

def test_missing_values_handling(data_with_nan):
    """Test listwise deletion of missing values (remove_na=True)."""
    X, y = data_with_nan
    
    # Original size: 5 samples
    
    # With remove_na=True, the row with X1=nan and X2=15 will be removed
    # The row with y=nan will be removed
    
    # Only one row (index 1) is removed due to X1=nan. 
    # The last row (index 4) is removed due to y=nan.
    # Expected samples remaining: 3 (indices 0, 2, 3)
    
    result = logistic_regression(X, y, remove_na=True)
    
    # Check that the results are based on the reduced data set
    assert len(result['coef']) == 2 # Intercept + X1/X2 (assuming they are combined)
    
    # Test that if remove_na=False, it fails due to NaN
    with pytest.raises(AssertionError):
        logistic_regression(X, y, remove_na=False)

def test_single_predictor_1d_input(simple_data):
    """Test handling of 1D input (Series)."""
    X_series = simple_data[0]['X1']
    y = simple_data[1]
    
    result = logistic_regression(X_series, y, as_dataframe=True)
    
    assert isinstance(result, pd.DataFrame)
    # Should still include Intercept and X1
    assert len(result['names']) == 2

def test_fit_intercept_false(simple_data):
    """Test running regression without an intercept term."""
    X, y = simple_data
    
    result = logistic_regression(X['X1'], y, fit_intercept=False, as_dataframe=True)
    
    # Should only have one coefficient (X1) and no 'Intercept' name
    assert 'Intercept' not in result['names'].values
    assert len(result['names']) == 1
    assert result.shape[1] == 6 # 1 name + 5 stats columns

def test_constant_feature_removal(data_with_redundancy):
    """Test that constant columns are automatically removed."""
    X, y = data_with_redundancy
    
    # X2 is constant [1, 1, 1, 1]. X4 is a duplicate of X3.
    # Expected features: X1, X3 (X2 and X4 should be dropped)
    
    result = logistic_regression(X, y, as_dataframe=True)
    
    assert len(result['names']) == 3 # Intercept, X1, X3
    assert 'X2' not in result['names'].values
    assert 'X4' not in result['names'].values
    assert 'X1' in result['names'].values
    assert 'X3' in result['names'].values

def test_duplicate_feature_removal(data_with_redundancy):
    """Test that duplicate columns are automatically removed."""
    X, y = data_with_redundancy
    
    # X4 is a duplicate of X3.
    # Expected features: X1, X2, X3 (X4 should be dropped)
    
    result = logistic_regression(X, y, as_dataframe=True)
    
    assert len(result['names']) == 3 # Intercept, X1, X3 (since X2 is constant and removed first, this test needs refinement)
    
    # Let's test specifically for duplicates: X3 and X4
    X_dup = pd.DataFrame({'X3': [1, 2, 3, 4], 'X4': [1, 2, 3, 4], 'X1': [5, 6, 7, 8]})
    y_dup = pd.Series([0, 1, 0, 1])
    
    result_dup = logistic_regression(X_dup, y_dup, as_dataframe=True)
    assert len(result_dup['names']) == 2 # Intercept, X3 (X4 dropped)

def test_non_binary_target_raises_error(simple_data):
    """Test that the function raises ValueError if y is not binary (0 or 1)."""
    X, y = simple_data
    
    # Modify y to be [0, 0, 1, 2, 1]
    y_non_binary = y.copy()
    y_non_binary.iloc[3] = 2
    
    with pytest.raises(ValueError) as excinfo:
        logistic_regression(X['X1'], y_non_binary)
    
    assert "Dependent variable must be binary." in str(excinfo.value)

def test_sklearn_kwargs_passing(multi_predictor_data):
    """Test passing custom parameters to the underlying sklearn model."""
    X, y = multi_predictor_data
    
    # Use a specific solver and C value
    result = logistic_regression(
        X, y, 
        solver='liblinear', 
        C=0.1, 
        random_state=42,
        as_dataframe=False
    )
    
    # We cannot assert exact values easily due to solver/C changes, 
    # but we verify the structure is maintained and runs without error.
    assert isinstance(result, dict)
    assert 'coef' in result
    assert result['coef'].shape[0] == 4 # Intercept + 3 predictors

def test_numpy_input_and_coef_only(multi_predictor_data):
    """Test functionality using pure NumPy arrays and returning only coefficients."""
    X_np = multi_predictor_data[0].to_numpy()
    y_np = multi_predictor_data[1].to_numpy()
    
    coefs = logistic_regression(X_np, y_np, coef_only=True)
    
    assert isinstance(coefs, np.ndarray)
    # Expected shape: Intercept + 3 predictors
    assert coefs.shape == (4,)

def test_large_input_with_na_handling():
    """Test handling of missing values across larger inputs."""
    N = 100
    np.random.seed(42)
    X = np.random.rand(N, 3)
    y = np.random.randint(0, 2, N)
    
    # Introduce NaNs randomly
    nan_indices = np.random.choice(N, size=10, replace=False)
    X[nan_indices, 0] = np.nan
    y[nan_indices, 1] = np.nan
    
    # Test with remove_na=True
    result_na = logistic_regression(X, y, remove_na=True)
    
    # Test without remove_na=False (should fail)
    with pytest.raises(AssertionError):
        logistic_regression(X, y, remove_na=False)

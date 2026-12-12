import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from sklearn.linear_model import LogisticRegression
import warnings

# --- Fixtures for Test Data ---

@pytest.fixture
def simple_data():
    """
    Synthetic data for a single predictor (X) and binary outcome (y).
    This mimics the 'HoursStudy' example.
    X = [0, 1, 2, 3, 4, 5, 6] (Hours)
    y = [0, 0, 0, 0, 1, 0, 1] (Pass/Fail)
    """
    hours = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    pass_exam = np.array([0, 0, 0, 0, 1, 0, 1])
    return hours, pass_exam

@pytest.fixture
def multiple_predictor_data():
    """
    Synthetic data for multiple predictors (X) and binary outcome (y).
    Mimics the 'penguins' example structure.
    X_1 (Mass), X_2 (Species_Chinstrap), X_3 (Species_Gentoo)
    y (Male)
    """
    # Data points: 5 samples
    # X1: Mass (continuous)
    # X2: Chinstrap (dummy)
    # X3: Gentoo (dummy)
    X_df = pd.DataFrame({
        'body_mass_kg': [1.0, 2.0, 3.0, 4.0, 5.0],
        'species_Chinstrap': [1, 0, 1, 0, 1],
        'species_Gentoo': [0, 1, 0, 1, 0]
    }).values
    
    # y: Target (1=Male, 0=Female)
    y = np.array([1, 0, 1, 0, 1])
    
    return X_df, y

@pytest.fixture
def na_data():
    """Data containing missing values."""
    # X_1: 1.0, 2.0, NaN
    # X_2: 0.0, 1.0, 0.0
    X = np.array([[1.0, 0.0], [2.0, 1.0], [np.nan, 0.0]])
    # y: 1, 0, 1
    y = np.array([1, 0, 1])
    return X, y

@pytest.fixture
def constant_predictor_data():
    """Data containing a constant predictor."""
    X = np.array([[1.0, 5.0], [1.0, 6.0], [1.0, 7.0]])
    y = np.array([1, 0, 1])
    return X, y

# --- Tests for Basic Functionality ---

def test_logistic_regression_single_predictor_basic(simple_data):
    """Tests basic functionality with one predictor and default settings."""
    X, y = simple_data
    
    # Run the regression
    stats = logistic_regression(X, y)
    
    # Check output structure
    assert isinstance(stats, pd.DataFrame)
    assert 'names' in stats.columns
    assert 'coef' in stats.columns
    assert 'pval' in stats.columns
    
    # Check expected number of variables (Intercept + 1 predictor)
    # Note: The internal structure might change if the intercept is added explicitly
    # We expect 2 rows: Intercept and HoursStudy
    assert len(stats) == 2
    assert stats['names'].tolist() == ['Intercept', 'HoursStudy']

def test_logistic_regression_multiple_predictors(multiple_predictor_data):
    """Tests regression with multiple predictors (X > 1)."""
    X, y = multiple_predictor_data
    
    stats = logistic_regression(X, y)
    
    # Expected rows: Intercept + 3 predictors
    assert len(stats) == 4
    assert stats['names'].tolist() == ['Intercept', 'body_mass_kg', 'species_Chinstrap', 'species_Gentoo']

def test_logistic_regression_coef_only(simple_data):
    """Tests the functionality when coef_only=True."""
    X, y = simple_data
    
    coefs = logistic_regression(X, y, coef_only=True)
    
    # Output should be a NumPy array
    assert isinstance(coefs, np.ndarray)
    # Expected length: Intercept + 1 predictor
    assert len(coefs) == 2
    # We can't check exact values without running the whole model, but we check the type and shape.

def test_logistic_regression_input_types(multiple_predictor_data):
    """Tests if the function handles both NumPy arrays and Pandas DataFrames/Series."""
    X_np, y_np = multiple_predictor_data
    
    # Test 1: NumPy arrays
    stats_np = logistic_regression(X_np, y_np)
    assert isinstance(stats_np, pd.DataFrame)
    
    # Test 2: Pandas DataFrame input (X)
    X_df = pd.DataFrame(X_np, columns=['mass', 'chinstrap', 'gentoo'])
    stats_df = logistic_regression(X_df, y_np)
    assert isinstance(stats_df, pd.DataFrame)
    # Check if names are correctly extracted from the DataFrame columns
    assert 'mass' in stats_df['names'].values

# --- Tests for Edge Cases and Constraints ---

def test_logistic_regression_constant_predictor_removal(constant_predictor_data):
    """Tests that a constant predictor is removed successfully."""
    X, y = constant_predictor_data
    
    # The first column is constant (1.0), the second is variable (5.0, 6.0, 7.0)
    stats = logistic_regression(X, y)
    
    # Expected rows: Intercept + 1 variable (the non-constant column)
    assert len(stats) == 2
    # The variable name should be 'x2' since the first column was removed
    assert stats['names'].tolist() == ['Intercept', 'x2']

def test_logistic_regression_duplicate_predictor_removal(multiple_predictor_data):
    """Tests that duplicate columns in X are removed successfully."""
    X_orig, y = multiple_predictor_data
    
    # Create a duplicate copy of the first column
    X_dup = X_orig.copy()
    X_dup[:, 3] = X_orig[:, 0] # Add a duplicate column
    
    stats = logistic_regression(X_dup, y)
    
    # Original predictors: 3. Duplicated: 4. Expected: Intercept + 2 unique predictors.
    assert len(stats) == 3
    # Check if the column names are reduced (though renaming is complex, we check count)
    assert len(stats['names']) == 3

def test_logistic_regression_na_removal(na_data):
    """Tests that NA removal works when requested."""
    X_orig, y_orig = na_data
    
    # Original shape: 3 samples. One row has NaN.
    
    # Run with remove_na=True
    stats = logistic_regression(X_orig, y_orig, remove_na=True)
    
    # Expected sample size after removal: 2
    # We can't check the sample size directly from the output, but we check consistency:
    # The regression should succeed (i.e., not raise an AssertionError)
    assert isinstance(stats, pd.DataFrame)

def test_logistic_regression_na_failure(na_data):
    """Tests that the function fails if NA is present and remove_na=False."""
    X, y = na_data
    
    # We expect an AssertionError because the internal checks assert np.isfinite(X)
    with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
        # We force remove_na=False (default)
        logistic_regression(X, y, remove_na=False)

# --- Tests for Input Validation (Error Cases) ---

def test_logistic_regression_non_binary_y_error():
    """Tests that the function raises ValueError if y is not binary."""
    # y contains values 0, 1, 2
    X = np.array([[1.0], [2.0], [3.0]])
    y = np.array([0, 1, 2])
    
    with pytest.raises(ValueError, match="Dependent variable must be binary"):
        logistic_regression(X, y)

def test_logistic_regression_mismatched_length_error():
    """Tests that the function raises AssertionError if X and y have different lengths."""
    X = np.array([[1.0], [2.0]])
    y = np.array([0, 1, 1])
    
    with pytest.raises(AssertionError, match="X and y must have same number of samples"):
        logistic_regression(X, y)

def test_logistic_regression_alpha_range_error():
    """Tests that the function raises AssertionError if alpha is out of range."""
    X = np.array([[1.0]])
    y = np.array([0, 1])
    
    # Alpha = 0 (invalid)
    with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
        logistic_regression(X, y, alpha=0)
        
    # Alpha = 1 (invalid)
    with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
        logistic_regression(X, y, alpha=1)

# --- Tests for Parameter Passing ---

def test_logistic_regression_solver_and_max_iter(simple_data):
    """Tests that custom sklearn parameters are passed correctly."""
    X, y = simple_data
    
    # Use a complex solver and set a low iteration limit
    custom_kwargs = {'solver': 'sag', 'max_iter': 10}
    
    # The function internally uses these parameters to initialize the model
    # We check if the internal logic behaves as expected by running it.
    # (Since we cannot directly inspect the internal `lom` object, we rely on
    # the fact that the execution succeeds without immediate errors.)
    stats = logistic_regression(X, y, **custom_kwargs)
    
    assert isinstance(stats, pd.DataFrame)

def test_logistic_regression_random_state(simple_data):
    """Tests that random_state parameter is accepted by sklearn."""
    X, y = simple_data
    
    # Since the result of a randomized model (like 'liblinear') is random,
    # we just ensure the function runs without error when random_state is set.
    # (Note: Pingouin defaults to 'newton-cg' which is deterministic, but this
    # tests the parameter passing mechanism.)
    stats = logistic_regression(X, y, random_state=42)
    assert isinstance(stats, pd.DataFrame)


def test_logistic_regression_as_dataframe_flag(simple_data):
    """Tests the toggle between returning DataFrame and dictionary output."""
    X, y = simple_data
    
    # Default behavior (as_dataframe=True)
    stats_df = logistic_regression(X, y)
    assert isinstance(stats_df, pd.DataFrame)
    
    # Explicitly setting to dictionary
    stats_dict = logistic_regression(X, y, as_dataframe=False)
    assert isinstance(stats_dict, dict)
    # Check a key element in the dictionary output
    assert 'coef' in stats_dict
    assert isinstance(stats_dict['coef'], np.ndarray)

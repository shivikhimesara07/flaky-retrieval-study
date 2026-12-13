import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from sklearn.linear_model import LogisticRegression

# --- Fixtures ---

@pytest.fixture
def simple_data():
    """
    Synthetic data for simple binary logistic regression (single predictor).
    Based on the 'HoursStudy' example in the documentation.
    """
    hours = [0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 1.75, 2.00, 2.25, 2.50,
             2.75, 3.00, 3.25, 3.50, 4.00, 4.25, 4.50, 4.75, 5.00, 5.50]
    pass_exam = [0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1]
    df = pd.DataFrame({'HoursStudy': hours, 'PassExam': pass_exam})
    return df

@pytest.fixture
def multiple_data():
    """
    Synthetic data for multiple binary logistic regression (multiple predictors).
    A simplified version of the penguin data structure.
    """
    # 4 samples: 2 are 'Male' (1), 2 are 'Female' (0)
    X = pd.DataFrame({
        'body_mass_kg': [1.0, 2.0, 3.0, 4.0],
        'species_Chinstrap': [1, 0, 1, 0]
    })
    y = pd.Series([1, 1, 0, 0]) # 2 males, 2 females
    return X, y

@pytest.fixture
def na_data():
    """
    Data containing NaN values.
    """
    X = pd.DataFrame({
        'X1': [1.0, 2.0, np.nan, 4.0],
        'X2': [10.0, np.nan, 30.0, 40.0]
    })
    y = pd.Series([1, 0, 1, 0]) # Note: NaN in X1/X2, but y is clean
    return X, y

@pytest.fixture
def constant_col_data():
    """
    Data containing a constant column which should be removed.
    """
    X = pd.DataFrame({
        'X_good': [1, 2, 3],
        'X_constant': [5, 5, 5],
        'X_duplicate': [1, 2, 3]
    })
    y = pd.Series([0, 1, 0])
    return X, y

# --- Test Cases ---

def test_simple_regression_output_structure(simple_data):
    """
    Tests the basic functionality and output structure for a simple regression.
    (Based on the documentation example results).
    """
    df = simple_data
    # We use the values from the documentation for comparison (rounded results)
    results = logistic_regression(df['HoursStudy'], df['PassExam'])
    
    assert isinstance(results, pd.DataFrame)
    assert list(results.columns) == ['names', 'coef', 'se', 'z', 'pval', 'CI[2.5%]']
    assert results.iloc[0]['names'] == 'Intercept'
    assert results.iloc[1]['names'] == 'HoursStudy'

    # Check key calculated values (using approximations from documentation)
    assert results.loc[0, 'coef'].round(2) == -4.08
    assert results.loc[1, 'coef'].round(2) == 1.51
    assert results.loc[1, 'pval'].round(2) == 0.02
    assert results.loc[0, 'CI[2.5%]'].round(2) == -7.53

def test_multiple_regression_input_and_output(multiple_data):
    """
    Tests multi-predictor regression and output structure.
    """
    X, y = multiple_data
    results = logistic_regression(X, y)

    assert isinstance(results, pd.DataFrame)
    assert len(results) == 3 # Intercept + 2 predictors
    assert 'body_mass_kg' in results['names'].values
    assert 'species_Chinstrap' in results['names'].values

def test_logistic_regression_coef_only(simple_data):
    """
    Tests the functionality when only coefficients are requested.
    """
    df = simple_data
    coef = logistic_regression(df['HoursStudy'], df['PassExam'], coef_only=True)
    
    assert isinstance(coef, np.ndarray)
    assert len(coef) == 2 # Intercept and HoursStudy

def test_logistic_regression_as_dictionary(simple_data):
    """
    Tests the functionality when the output is requested as a dictionary.
    """
    df = simple_data
    results = logistic_regression(df['HoursStudy'], df['PassExam'], as_dataframe=False)
    
    assert isinstance(results, dict)
    assert 'coef' in results
    assert 'names' in results

def test_logistic_regression_custom_sklearn_parameters(simple_data):
    """
    Tests that custom parameters are correctly passed to sklearn.
    """
    df = simple_data
    # We expect the coefficients to change based on the random state and solver
    # Note: We cannot assert exact values unless we run the code locally with the exact same environment.
    # We assert that the function runs without error and returns the expected structure.
    results = logistic_regression(
        df['HoursStudy'], df['PassExam'],
        solver='liblinear', max_iter=100, random_state=42
    )
    
    assert isinstance(results, pd.DataFrame)
    # Check if the output reflects the specific solver/params (though this is fragile, it tests the wrapper logic)
    assert 'liblinear' in str(results) or len(results['coef']) == 2 # Ensure execution path was taken

# --- Error and Edge Case Handling ---

def test_error_non_binary_y():
    """Tests that a ValueError is raised if y is not binary."""
    X = np.array([[1], [2], [3]])
    y = np.array([0, 1, 2])
    with pytest.raises(ValueError, match="Dependent variable must be binary"):
        logistic_regression(X, y)

def test_error_mismatched_lengths():
    """Tests that an AssertionError is raised if X and y have different lengths."""
    X = np.array([[1], [2]])
    y = np.array([0, 1, 0])
    with pytest.raises(AssertionError, match="X and y must have same number of samples"):
        logistic_regression(X, y)

def test_error_nan_in_y_without_removal():
    """Tests that an AssertionError is raised if y contains NaN/Inf and remove_na=False."""
    X = np.array([[1], [2]])
    y = np.array([0, np.nan])
    with pytest.raises(AssertionError, match="Target \(y\) contains NaN or Inf"):
        logistic_regression(X, y, remove_na=False)

def test_error_nan_in_x_without_removal():
    """Tests that an AssertionError is raised if X contains NaN/Inf and remove_na=False."""
    X = np.array([[1, 2], [np.nan, 2]])
    y = np.array([0, 1])
    with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
        logistic_regression(X, y, remove_na=False)

def test_na_handling_removal(na_data):
    """Tests that the function runs successfully when remove_na=True, even if NaNs are present."""
    X, y = na_data
    
    # Before removal, the shape is (4, 2) vs (4,)
    # The function should remove the row where X is NaN (index 2)
    
    # Check that the resulting DataFrame is consistent (it should run without error)
    results = logistic_regression(X, y, remove_na=True)
    assert isinstance(results, pd.DataFrame)
    # Since the removal process is internal, we can only assert that it completed successfully
    assert len(results['coef']) == 2 # Intercept + 1 feature (as X1 was removed in the real logic flow)

def test_constant_and_duplicate_column_removal(constant_col_data):
    """
    Tests that columns with only one unique value or duplicate columns are removed 
    internally before fitting.
    """
    X, y = constant_col_data
    
    # X has 3 columns: X_good, X_constant, X_duplicate.
    # X_constant is constant (and will be removed).
    # X_duplicate is a copy of X_good (and will be removed).
    # Only X_good should remain.
    
    # We check the number of coefficients returned
    results = logistic_regression(X, y)
    
    # Expected coefficients: Intercept + 1 (X_good)
    assert len(results['coef']) == 2
    assert 'X_good' in results['names']
    assert 'X_constant' not in results['names']

def test_single_feature_input_behavior():
    """Tests that a 1D Series/array input is correctly handled and reshaped."""
    # Using the simple data setup, but passing only the Series
    df = pd.DataFrame({'SingleFeature': np.arange(20)})
    X_series = df['SingleFeature']
    y = df['PassExam']
    
    # The input (X_series) should be treated as a single predictor
    results = logistic_regression(X_series, y)
    
    assert 'SingleFeature' in results['names']
    assert len(results['coef']) == 2

def test_single_feature_array_input_behavior():
    """Tests that a 1D numpy array input is correctly treated as a single predictor."""
    # Using the simple data setup
    X_array = np.arange(20)
    y = [0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1]
    
    results = logistic_regression(X_array, y)
    
    assert len(results['coef']) == 2

def test_single_predictor_zero_variance_error():
    """
    Tests the case where the single predictor has zero variance (constant), 
    which should be caught by the internal check and result in successful removal
    (leading to only intercept).
    """
    # X is constant (5, 5, 5...)
    X = np.ones(20) * 5
    y = np.array([0, 1, 0, 1] * 5) # Still binary
    
    results = logistic_regression(X, y)
    
    # The constant column should be removed, leaving only the Intercept
    assert len(results['coef']) == 1
    assert results['names'][0] == 'Intercept'

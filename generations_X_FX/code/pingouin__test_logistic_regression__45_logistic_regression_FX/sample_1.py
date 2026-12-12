import pytest
import numpy as np
import pandas as pd
from pingouin import read_dataset
from pingouin.regression import logistic_regression
from pandas.testing import assert_frame_equal

# --- Data Setup ---

# 1. Mediation Dataset (for structural/edge case testing)
df_mediation = read_dataset("mediation")
df_mediation["Zero"] = 0
df_mediation["One"] = 1
df_mediation["Two"] = 2
X_med = df_mediation[["X", "M"]].copy()
y_med = df_mediation["Ybin"].copy()

# 2. Penguin Dataset (for robust statistical testing)
df_penguins = read_dataset("penguins").dropna()
df_penguins["male"] = (df_penguins["sex"] == "male").astype(int)
df_penguins["body_mass_kg"] = df_penguins["body_mass_g"] / 1000
X_penguins = df_penguins[["body_mass_kg"]].copy()
y_penguins = df_penguins["male"].copy()

# 3. Missing Data Setup
df_nan = df_mediation.copy()
df_nan.loc[1, "M"] = np.nan
df_nan.loc[10, "X"] = np.nan
df_nan.loc[12, ["Y", "Ybin"]] = np.nan

# --- Fixtures ---

@pytest.fixture
def simple_med_data():
    # Simple regression data (X vs Ybin)
    return X_med["X"].values, y_med.values

@pytest.fixture
def multi_med_data():
    # Multiple predictor data (X, M vs Ybin)
    return X_med.values, y_med.values

@pytest.fixture
def simple_penguins_data():
    # Simple regression data (body_mass_kg vs male)
    return X_penguins["body_mass_kg"].values, y_penguins.values

@pytest.fixture
def multi_penguins_data():
    # Multiple predictor data (body_mass_kg, species_Chinstrap, species_Gentoo vs male)
    df_dum = pd.get_dummies(df_penguins, columns=["species"], drop_first=True)
    X = df_dum[["body_mass_kg", "species_Chinstrap", "species_Gentoo"]].values
    y = df_dum["male"].values
    return X, y

# --- Test Cases ---

def test_simple_regression_numpy_output(simple_med_data):
    """Tests simple regression with NumPy input and dictionary output."""
    X, y = simple_med_data
    lom = logistic_regression(X, y, as_dataframe=False)
    
    # Assertions based on expected R comparison values
    assert isinstance(lom, dict)
    assert "coef" in lom
    assert np.allclose(lom["coef"], [1.3191, -0.1995], atol=1e-4)
    assert np.allclose(lom["pval"], [0.0819, 0.0994], atol=1e-4)
    assert np.allclose(lom["CI[2.5%]"], [-0.1669, -0.4367], atol=1e-4)

def test_multi_regression_numpy_output(multi_med_data):
    """Tests multiple predictor regression with NumPy input and DataFrame output."""
    X, y = multi_med_data
    lom = logistic_regression(X, y, as_dataframe=False)
    
    # Assertions based on expected R comparison values
    assert isinstance(lom, dict)
    assert len(lom["coef"]) == 3
    assert np.allclose(lom["coef"], [1.3275, -0.1960, -0.0060], atol=1e-4)
    assert np.allclose(lom["z"], [1.7055, -1.3926, -0.0475], atol=1e-3)
    assert np.allclose(lom["pval"], [0.0881, 0.1637, 0.9621], atol=1e-3)

def test_coef_only_output(multi_med_data):
    """Tests returning only the coefficients."""
    X, y = multi_med_data
    c = logistic_regression(X, y, coef_only=True)
    assert isinstance(c, np.ndarray)
    assert np.allclose(c, [1.3275, -0.1960, -0.0060], atol=1e-4)

def test_dataframe_output_structure(multi_med_data):
    """Tests if the output is a pandas DataFrame and has correct columns."""
    X, y = multi_med_data
    lom_df = logistic_regression(X, y, as_dataframe=True)
    
    assert isinstance(lom_df, pd.DataFrame)
    expected_cols = ["names", "coef", "se", "z", "pval", "CI[2.5%]"]
    assert all(col in lom_df.columns for col in expected_cols)
    assert "CI[97.5%]" in lom_df.columns

def test_simple_regression_with_dataframe_input(simple_penguins_data):
    """Tests logistic regression using Pandas Series/DataFrame input."""
    X = pd.Series(simple_penguins_data[0], name="body_mass_kg")
    y = pd.Series(simple_penguins_data[1])
    
    # Use the scaling from the example: body_mass_kg
    lom = logistic_regression(X, y, as_dataframe=False)
    
    # Assertions based on expected results for body_mass_kg
    assert isinstance(lom, dict)
    assert 'body_mass_kg' in lom['names']
    assert np.allclose(lom["coef"], [-5.162542, 1.239819], atol=1e-5)

def test_remove_na_functionality(multi_med_data):
    """Tests that remove_na works correctly when missing values are present."""
    # Use the NaN setup data
    X_nan = df_nan[["X", "M"]].values
    y_nan = df_nan["Ybin"].values
    
    # This should run without error and return a result
    lom = logistic_regression(X_nan, y_nan, remove_na=True)
    assert isinstance(lom, dict)
    assert "coef" in lom
    
def test_fit_intercept_false(simple_penguins_data):
    """Tests running regression without fitting an intercept."""
    X, y = simple_penguins_data
    lom = logistic_regression(X, y, fit_intercept=False, as_dataframe=False)
    
    # Assertions based on expected results
    assert isinstance(lom, dict)
    assert np.isclose(lom["coef"][0], 0.04150582, atol=1e-5)
    assert np.isclose(lom["se"][0], 0.02570, atol=1e-4)
    assert np.isclose(lom["pval"][0], 0.106, atol=1e-3)

def test_categorical_predictors(multi_penguins_data):
    """Tests multiple predictor regression with dummy variables."""
    X, y = multi_penguins_data
    lom = logistic_regression(X, y, as_dataframe=False)
    
    # Assertions based on expected R comparison values
    assert isinstance(lom, dict)
    assert len(lom["coef"]) == 4
    expected_coef = [-27.1318593, 7.3728436, -0.2559251, -10.1778083]
    assert np.allclose(lom["coef"], expected_coef, atol=1e-7)
    assert np.allclose(lom["se"], [2.9984, 0.8141, 0.4293, 1.1946], atol=1e-4)

def test_handling_redundant_columns(multi_med_data):
    """Tests that single-value columns and duplicate columns are automatically removed."""
    # Data: X, M, One (constant column), X (duplicate column)
    X_redundant = np.array([
        [1, 0, 0],
        [2, 1, 0],
        [3, 0, 0]
    ])
    y_redundant = np.array([0, 1, 0])
    
    # Expected names should be only Intercept, X, M
    lom = logistic_regression(X_redundant, y_redundant)
    
    # Check that the columns were correctly filtered
    expected_names = ["Intercept", "X", "M"]
    assert list(lom['names']) == expected_names
    assert len(lom['coef']) == 3

def test_handling_duplicate_columns(multi_med_data):
    """Tests that duplicate columns are correctly handled."""
    # Data: X, M, X (duplicate)
    X_duplicate = np.array([
        [1, 0, 1],
        [2, 1, 2],
        [3, 0, 3]
    ])
    y_duplicate = np.array([0, 1, 0])
    
    # Expected names should be only Intercept, X, M
    lom = logistic_regression(X_duplicate, y_duplicate)
    
    expected_names = ["Intercept", "X", "M"]
    assert list(lom['names']) == expected_names
    assert len(lom['coef']) == 3

# --- Error/Edge Case Tests ---

def test_error_non_binary_y():
    """Tests that a ValueError is raised if y is not binary (0 or 1)."""
    X = np.array([[1], [2]])
    y = np.array([0, 2]) # Non-binary
    
    with pytest.raises(ValueError) as excinfo:
        logistic_regression(X, y)
    assert "Dependent variable must be binary" in str(excinfo.value)

def test_error_non_finite_y_no_remove_na():
    """Tests that an assertion error is raised if y contains NaN/Inf and remove_na=False."""
    X = np.array([[1], [2]])
    y = np.array([0, np.nan])
    
    with pytest.raises(AssertionError) as excinfo:
        logistic_regression(X, y, remove_na=False)
    assert "Target (y) contains NaN or Inf" in str(excinfo.value)

def test_error_non_finite_X_no_remove_na():
    """Tests that an assertion error is raised if X contains NaN/Inf and remove_na=False."""
    X = np.array([[1], [np.nan]])
    y = np.array([0, 1])
    
    with pytest.raises(AssertionError) as excinfo:
        logistic_regression(X, y, remove_na=False)
    assert "Predictors (X) contain NaN or Inf" in str(excinfo.value)

def test_alpha_range():
    """Tests that alpha must be between 0 and 1."""
    X = np.array([[1], [2]])
    y = np.array([0, 1])
    
    # Test alpha = 0
    with pytest.raises(AssertionError):
        logistic_regression(X, y, alpha=0.0)
        
    # Test alpha = 1
    with pytest.raises(AssertionError):
        logistic_regression(X, y, alpha=1.0)

# --- Parameter Testing ---

def test_custom_sklearn_kwargs_solver(multi_med_data):
    """Tests passing custom solver kwargs to sklearn."""
    X, y = multi_med_data
    
    # Use a known solver (sag) and check it runs without error
    lom = logistic_regression(X, y, solver="sag", C=0.1, random_state=42)
    assert isinstance(lom, dict)
    assert "coef" in lom

def test_custom_sklearn_kwargs_penalty(multi_med_data):
    """Tests passing custom penalty kwargs to sklearn."""
    X, y = multi_med_data
    
    # Use a known penalty (l1) and check it runs without error
    lom = logistic_regression(X, y, penalty="l1", C=1.0, random_state=42)
    assert isinstance(lom, dict)
    assert "coef" in lom

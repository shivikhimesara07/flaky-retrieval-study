import pytest
import numpy as np
import pandas as pd
from pingouin import read_dataset
from pingouin.regression import logistic_regression
from numpy.testing import assert_almost_equal
from pandas.testing import assert_frame_equal

# --- Data Setup ---

# Mediation dataset setup
@pytest.fixture(scope="module")
def mediation_data():
    """Load and prepare the mediation dataset."""
    df = read_dataset("mediation")
    df["Zero"] = 0
    df["One"] = 1
    df["Two"] = 2
    return df

# NaN data setup
@pytest.fixture(scope="module")
def nan_data(mediation_data):
    """Create a copy of the mediation data with NaNs."""
    df_nan = mediation_data.copy()
    df_nan.loc[1, "M"] = np.nan
    df_nan.loc[10, "X"] = np.nan
    df_nan.loc[12, ["Y", "Ybin"]] = np.nan
    return df_nan

# Penguin dataset setup
@pytest.fixture(scope="module")
def penguin_data():
    """Load and prepare the penguin dataset."""
    data = read_dataset("penguins").dropna()
    data["male"] = (data["sex"] == "male").astype(int)
    data["body_mass_kg"] = data["body_mass_g"] / 1000
    return data

# --- Test Functions ---

def test_logistic_regression_simple_predictor(mediation_data):
    """Test simple logistic regression (X -> Ybin)."""
    df = mediation_data
    lom = logistic_regression(df["X"], df["Ybin"], as_dataframe=False)

    # Expected values derived from R/statistical software
    expected_coef = np.array([1.3191, -0.1995])
    expected_se = np.array([0.7582, 0.1211])
    expected_z = np.array([1.7399, -1.6476])
    expected_pval = np.array([0.0819, 0.0994])
    expected_ci_2_5 = np.array([-0.1669, -0.4367])
    expected_ci_97_5 = np.array([2.8050, 0.0378])

    assert_almost_equal(lom["coef"], expected_coef, decimal=4)
    assert_almost_equal(lom["se"], expected_se, decimal=4)
    assert_almost_equal(lom["z"], expected_z, decimal=4)
    assert_almost_equal(lom["pval"], expected_pval, decimal=4)
    assert_almost_equal(lom["CI[2.5%]"], expected_ci_2_5, decimal=4)
    assert_almost_equal(lom["CI[97.5%]"], expected_ci_97_5, decimal=4)


def test_logistic_regression_multiple_predictors(mediation_data):
    """Test multiple logistic regression (X, M -> Ybin)."""
    df = mediation_data
    X = df[["X", "M"]].to_numpy()
    y = df["Ybin"].to_numpy()
    lom = logistic_regression(X, y, as_dataframe=False)

    # Expected values derived from R/statistical software
    expected_coef = np.array([1.3275, -0.1960, -0.0060])
    expected_se = np.array([0.7784, 0.1408, 0.1253])
    expected_z = np.array([1.7055, -1.3926, -0.0475])
    expected_pval = np.array([0.0881, 0.1637, 0.9621])
    expected_ci_2_5 = np.array([-0.1981, -0.4719, -0.2516])
    expected_ci_97_5 = np.array([2.8531, 0.0799, 0.2397])

    assert_almost_equal(lom["coef"], expected_coef, decimal=4)
    assert_almost_equal(lom["se"], expected_se, decimal=4)
    assert_almost_equal(lom["z"], expected_z, decimal=4)
    assert_almost_equal(lom["pval"], expected_pval, decimal=4)
    assert_almost_equal(lom["CI[2.5%]"], expected_ci_2_5, decimal=4)
    assert_almost_equal(lom["CI[97.5%]"], expected_ci_97_5, decimal=4)

def test_logistic_regression_coef_only(mediation_data):
    """Test returning only coefficients."""
    df = mediation_data
    X = df[["X", "M"]].to_numpy()
    y = df["Ybin"].to_numpy()
    c = logistic_regression(X, y, coef_only=True)

    expected_coef = np.array([1.3275, -0.1960, -0.0060])
    assert_almost_equal(c, expected_coef, decimal=4)

def test_logistic_regression_with_nan_removal(mediation_data, nan_data):
    """Test handling of missing values using remove_na=True."""
    # The function should run without error when remove_na=True
    try:
        logistic_regression(nan_data[["X", "M"]], nan_data["Ybin"], remove_na=True)
    except Exception as e:
        pytest.fail(f"Logistic regression failed when remove_na=True: {e}")

def test_logistic_regression_kwargs_advanced_settings(mediation_data):
    """Test passing custom parameters to sklearn (e.g., solver, C, fit_intercept)."""
    df = mediation_data
    X = df[["X", "M"]].to_numpy()
    y = df["Ybin"].to_numpy()

    # Test custom solver/max_iter
    lom_sag = logistic_regression(X, y, solver="sag", max_iter=10000)
    assert isinstance(lom_sag, pd.DataFrame)
    assert "coef" in lom_sag.columns

    # Test fit_intercept=False
    lom_no_intercept = logistic_regression(
        X, y, fit_intercept=False, as_dataframe=False
    )
    # The expected coefficient for the single predictor 'X' (with intercept=False)
    # should be close to 0.04150582 (from the original test logic)
    assert np.isclose(lom_no_intercept["coef"][0], 0.04150582)
    assert np.isclose(lom_no_intercept["se"][0], 0.02570)


def test_logistic_regression_feature_selection(mediation_data):
    """Test removal of constant and duplicate columns."""
    df = mediation_data

    # 1. Test constant column removal
    # df[["One", "X"]]: "One" is constant, should be removed
    c = logistic_regression(df[["One", "X"]], df["Ybin"])
    assert c.loc[:, "names"].to_numpy().tolist() == ["Intercept", "X"]

    # 2. Test multiple constant columns removal
    # df[["X", "One", "M", "Zero"]]: "One" and "Zero" are constant, should be removed
    c = logistic_regression(df[["X", "One", "M", "Zero"]], df["Ybin"])
    assert c.loc[:, "names"].to_numpy().tolist() == ["Intercept", "X", "M"]

    # 3. Test duplicate columns removal
    # df[["X", "M", "X"]]: last "X" is duplicate, should be removed
    c = logistic_regression(df[["X", "M", "X"]], df["Ybin"])
    assert c.loc[:, "names"].to_numpy().tolist() == ["Intercept", "X", "M"]

    # 4. Test all duplicate columns
    c = logistic_regression(df[["X", "X", "X"]], df["Ybin"])
    assert c.loc[:, "names"].to_numpy().tolist() == ["Intercept", "X"]


def test_logistic_regression_error_handling(mediation_data):
    """Test error cases (non-binary y, NaNs without remove_na)."""
    df = mediation_data
    X = df["X"]
    y = df["Ybin"]

    # 1. Non-binary dependent variable
    y_bad = y.copy()
    y_bad[3] = 2
    with pytest.raises(ValueError, match="Dependent variable must be binary"):
        logistic_regression(X, y_bad)

    # 2. Predictors containing NaNs without remove_na=True
    df_nan = read_dataset("mediation")
    df_nan.loc[10, "X"] = np.nan
    X_nan = df_nan["X"]
    y_nan = df_nan["Ybin"]
    with pytest.raises(AssertionError, match="Predictors .* contain NaN or Inf"):
        logistic_regression(X_nan, y_nan, remove_na=False)

    # 3. Target containing NaNs without remove_na=True
    df_nan = read_dataset("mediation")
    df_nan.loc[12, "Ybin"] = np.nan
    X_nan = df_nan["X"]
    y_nan = df_nan["Ybin"]
    with pytest.raises(AssertionError, match="Target .* contains NaN or Inf"):
        logistic_regression(X_nan, y_nan, remove_na=False)


def test_logistic_regression_penguin_simple_predictor(penguin_data):
    """Test the penguin data (single predictor, g -> male)."""
    data = penguin_data
    lom = logistic_regression(data["body_mass_g"], data["male"], as_dataframe=False)

    # Expected values for original scale
    expected_coef = np.array([-5.162541644, 0.001239819])
    expected_se = np.array([0.72439, 0.00017])
    expected_z = np.array([-7.127, 7.177])
    expected_pval = np.array([1.03e-12, 7.10e-13])
    expected_ci_2_5 = np.array([-6.582, 0.001])
    expected_ci_97_5 = np.array([-3.743, 0.002])

    assert_almost_equal(lom["coef"], expected_coef)
    assert_almost_equal(lom["se"], expected_se, decimal=5)
    assert_almost_equal(lom["z"], expected_z, decimal=3)
    assert_almost_equal(lom["pval"], expected_pval)
    assert_almost_equal(lom["CI[2.5%]"], expected_ci_2_5, decimal=3)
    assert_almost_equal(lom["CI[97.5%]"], expected_ci_97_5, decimal=3)


def test_logistic_regression_penguin_scaled_predictor(penguin_data):
    """Test the penguin data (single predictor, kg -> male)."""
    data = penguin_data
    lom = logistic_regression(data["body_mass_kg"], data["male"], as_dataframe=False)

    # Expected values for scaled
    expected_coef = np.array([-5.162542, 1.239819])
    expected_se = np.array([0.7244, 0.1727])
    expected_z = np.array([-7.127, 7.177])
    expected_pval = np.array([1.03e-12, 7.10e-13])
    expected_ci_2_5 = np.array([-6.582, 0.901])
    expected_ci_97_5 = np.array([-3.743, 1.578])

    assert_almost_equal(lom["coef"], expected_coef)
    assert_almost_equal(lom["se"], expected_se, decimal=4)
    assert_almost_equal(lom["z"], expected_z, decimal=3)
    assert_almost_equal(lom["pval"], expected_pval)
    assert_almost_equal(lom["CI[2.5%]"], expected_ci_2_5, decimal=3)
    assert_almost_equal(lom["CI[97.5%]"], expected_ci_97_5, decimal=3)


def test_logistic_regression_categorical_predictors(penguin_data):
    """Test multiple predictors including categorical features."""
    data = penguin_data
    data_dum = pd.get_dummies(data, columns=["species"], drop_first=True)
    X = data_dum[["body_mass_kg", "species_Chinstrap", "species_Gentoo"]]
    y = data_dum["male"]
    lom = logistic_regression(X, y, as_dataframe=False)

    # Expected values for the final model
    expected_coef = np.array([-27.1318593, 7.3728436, -0.2559251, -10.1778083])
    expected_se = np.array([2.9984, 0.8141, 0.4293, 1.1946])
    expected_z = np.array([-9.049, 9.056, -0.596, -8.520])
    expected_ci_2_5 = np.array([-33.009, 5.777, -1.097, -12.519])
    expected_ci_97_5 = np.

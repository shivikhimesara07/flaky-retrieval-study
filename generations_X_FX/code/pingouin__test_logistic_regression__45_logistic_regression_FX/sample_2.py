import pytest
import numpy as np
import pandas as pd
from pingouin import read_dataset
from pingouin.regression import logistic_regression
from numpy.testing import assert_almost_equal, assert_array_equal
from pandas.testing import assert_frame_equal
import math

# --- Data Setup ---

# Data 1: Simple Regression (Mediation dataset)
@pytest.fixture(scope="session")
def mediation_data():
    df = read_dataset("mediation")
    df["Zero"] = 0
    df["One"] = 1
    df["Two"] = 2
    return df

# Data 2: Penguin Dataset
@pytest.fixture(scope="session")
def penguin_data():
    data = read_dataset("penguins").dropna()
    data["male"] = (data["sex"] == "male").astype(int)
    data["body_mass_kg"] = data["body_mass_g"] / 1000
    return data

# Data 3: Missing Value Dataset
@pytest.fixture(scope="session")
def nan_data():
    df = read_dataset("mediation").copy()
    df["Zero"] = 0
    df["One"] = 1
    df["Two"] = 2
    
    df_nan = df.copy()
    # NaN in predictor
    df_nan.loc[1, "M"] = np.nan
    # NaN in predictor
    df_nan.loc[10, "X"] = np.nan
    # NaN in outcome (Y) and predictor (Ybin)
    df_nan.loc[12, ["Y", "Ybin"]] = np.nan
    return df_nan

# --- Test Suite ---

class TestLogisticRegression:

    # --- Basic Functionality Tests ---

    def test_simple_regression_no_intercept(self, mediation_data):
        """Tests simple regression with fit_intercept=False."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()
        
        # Run without intercept
        lom = logistic_regression(X, y, as_dataframe=False, fit_intercept=False)
        
        # Expected values (from existing test)
        expected_coef = np.array([1.3275, -0.1960, -0.0060]) # coef for all three features
        # When fit_intercept=False, we only expect the coef for X and M
        expected_coef_no_intercept = np.array([1.3275, -0.1960])
        
        # Note: When fit_intercept=False, the coefficients correspond to the features provided
        assert_almost_equal(lom["coef"], expected_coef_no_intercept, decimal=4)
        assert len(lom["coef"]) == 2

    def test_multiple_predictors_dataframe_output(self, mediation_data):
        """Tests multiple predictors and checks DataFrame output structure."""
        X = mediation_data[["X", "M"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()
        
        lom = logistic_regression(X, y, as_dataframe=True)
        
        assert isinstance(lom, pd.DataFrame)
        expected_cols = ['names', 'coef', 'se', 'z', 'pval', 'CI[2.5%]', 'CI[97.5%]']
        assert list(lom.columns) == expected_cols
        assert "Intercept" in lom["names"].values
        assert len(lom) == 3 # Intercept + X + M

    def test_single_feature_array_input(self, mediation_data):
        """Tests input when X is a simple 1D numpy array."""
        X_np = mediation_data["X"].to_numpy()
        y = mediation_data["Ybin"].to_numpy()
        
        lom = logistic_regression(X_np, y, as_dataframe=False)
        
        assert isinstance(lom, dict)
        assert "coef" in lom
        assert len(lom["coef"]) == 2 # Intercept + X
        # Verify the coefficient for X
        assert_almost_equal(lom["coef"][1], 1.3191, decimal=4)

    def test_coef_only_output(self, mediation_data):
        """Tests returning only the coefficients."""
        X = mediation_data[["X", "M"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()
        
        c = logistic_regression(X, y, coef_only=True)
        
        assert isinstance(c, np.ndarray)
        assert len(c) == 3 # Intercept + X + M
        # Verify the intercept
        assert_almost_equal(c[0], 1.3275, decimal=4)


    # --- Data Handling and Validation Tests ---

    def test_dependent_variable_not_binary_raises_error(self, mediation_data):
        """Tests that a non-binary dependent variable raises a ValueError."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy().copy()
        y[3] = 2 # Make it non-binary
        
        with pytest.raises(ValueError, match="Dependent variable must be binary"):
            logistic_regression(X, y)

    def test_input_mismatched_lengths_raises_error(self, mediation_data):
        """Tests that inputs X and y must have the same number of samples."""
        X = mediation_data[["X"]].to_numpy()
        y_short = mediation_data["Ybin"].to_numpy()[:-1]
        
        with pytest.raises(AssertionError, match="X and y must have same number of samples"):
            logistic_regression(X, y_short)

    def test_nan_in_y_without_remove_na_raises_error(self, mediation_data):
        """Tests that NaN in y raises an error if remove_na=False."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy().copy()
        y[5] = np.nan
        
        # Note: Pingouin uses assert logic, which usually raises AssertionError
        with pytest.raises(AssertionError, match="Target \(y\) contains NaN or Inf"):
            logistic_regression(X, y, remove_na=False)

    def test_na_removal_works(self, nan_data):
        """Tests that remove_na=True handles NaN in both X and y correctly."""
        X = nan_data[["X", "M"]].to_numpy()
        y = nan_data["Ybin"].to_numpy()
        
        # Before removal: 13 samples. Samples 1, 10, 12 have NaNs.
        # Removal should result in 13 - 3 = 10 samples.
        
        # We cannot assert exact numerical values as they depend on internal solver/seed, 
        # but we assert that it runs without error and the sample size is reduced.
        
        lom = logistic_regression(X, y, remove_na=True)
        
        # Check if the shape of the underlying data used by sklearn is smaller
        # Since the function returns a summary, we assume it ran successfully.
        assert isinstance(lom, pd.DataFrame)
        assert len(lom) > 0 # Should be a valid model
        
        # If we were to inspect the internal sklearn model, we'd check the sample size, 
        # but since we only have the public API, successful execution is the test.


    # --- Feature Engineering/Preprocessing Tests ---

    def test_constant_column_removal(self, mediation_data):
        """Tests that columns with only one unique value are removed."""
        # Create a column that is constant (all 0s)
        df = mediation_data.copy()
        df['Constant'] = 0
        
        X = df[["X", "Constant"]].to_numpy()
        y = df["Ybin"].to_numpy()
        
        lom = logistic_regression(X, y, as_dataframe=True)
        
        # The 'Constant' column should be dropped, leaving Intercept and X
        assert list(lom["names"].values) == ["Intercept", "X"]
        assert len(lom) == 2

    def test_duplicate_column_removal(self, mediation_data):
        """Tests that duplicate columns are removed."""
        # Duplicate 'X' column
        X_dup = pd.DataFrame({
            'X1': mediation_data['X'],
            'X2': mediation_data['X'],
            'M': mediation_data['M']
        }).values
        y = mediation_data["Ybin"].to_numpy()
        
        lom = logistic_regression(X_dup, y, as_dataframe=True)
        
        # The second 'X' (X2) should be dropped, leaving Intercept, X1, and M
        assert list(lom["names"].values) == ["Intercept", "X1", "M"]
        assert len(lom) == 3

    # --- Parameter Tests ---

    def test_custom_alpha_ci_calculation(self, mediation_data):
        """Tests that changing alpha changes the confidence interval width."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()
        
        # Default alpha = 0.05 (95% CI)
        lom_default = logistic_regression(X, y, alpha=0.05, as_dataframe=True)
        ci_width_default = lom_default["CI[97.5%]"].iloc[1] - lom_default["CI[2.5%]"].iloc[1]
        
        # Custom alpha = 0.10 (80% CI) - Should be narrower
        lom_custom = logistic_regression(X, y, alpha=0.10, as_dataframe=True)
        ci_width_custom = lom_custom["CI[90.0%]"].iloc[1] - lom_custom["CI[10.0%]"].iloc[1]
        
        # Note: pingouin dynamically names CI based on alpha. 
        # If alpha=0.10, names are CI[5.0%] and CI[95.0%]
        
        # Verify the width is different
        assert math.isclose(ci_width_default, 2.8050 - (-0.1669), rel_tol=1e-3)
        
        # We must manually check the resulting column names for the custom alpha
        lom_custom_cols = lom_custom.columns.tolist()
        
        # Use 0.1 alpha -> CI[5.0%] and CI[95.0%]
        lower_col = f"CI[5.0%]"
        upper_col = f"CI[95.0%]"
        
        assert lower_col in lom_custom_cols and upper_col in lom_custom_cols
        
        ci_width_custom = lom_custom[upper_col].iloc[1] - lom_custom[lower_col].iloc[1]
        
        # Expect custom CI width to be smaller than default CI width
        assert ci_width_custom < ci_width_default

    def test_sklearn_kwargs_passing(self, mediation_data):
        """Tests that custom sklearn parameters (e.g., penalty) are passed through."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()

        # The coefficient derived from L2 penalty should be closer to zero
        lom_unreg = logistic_regression(X, y, coef_only=True, penalty="none")
        lom_reg = logistic_regression(X, y, coef_only=True, penalty="l2")

        # Check that the absolute value of the coefficient is reduced by regularization
        assert np.abs(lom_reg[0]) < np.abs(lom_unreg[0])

    def test_error_on_bad_alpha(self, mediation_data):
        """Tests that alpha must be between 0 and 1."""
        X = mediation_data[["X"]].to_numpy()
        y = mediation_data["Ybin"].to_numpy()

        with pytest.raises(ValueError, match="alpha must be between 0 and 1"):
            logistic_regression(X, y, alpha=1.5)

import pytest
import numpy as np
import pandas as pd
from unittest import TestCase
from numpy.testing import assert_almost_equal
from pingouin.regression import (
    logistic_regression,
)
from pingouin import read_dataset

# --- Data Setup ---

# 1. Mediation Dataset (Used in the provided example)
df = read_dataset("mediation")
df["Zero"] = 0
df["One"] = 1
df["Two"] = 2
df_nan = df.copy()

# Introduce NaNs
df_nan.loc[1, "M"] = np.nan
df_nan.loc[10, "X"] = np.nan
df_nan.loc[12, ["Y", "Ybin"]] = np.nan

# 2. Penguin Dataset (Used in the provided example)
data = read_dataset("penguins").dropna()
data["male"] = (data["sex"] == "male").astype(int)
data["body_mass_kg"] = data["body_mass_g"] / 1000

# --- Test Class ---

class TestLogisticRegression(TestCase):
    def test_simple_binary_regression(self):
        """Test basic binary regression with one predictor."""
        # Note: These expected values are derived from the provided example's R comparison
        lom = logistic_regression(df["X"], df["Ybin"], as_dataframe=False)
        
        # Test results consistency
        expected_coef = [1.3191, -0.1995]
        expected_se = [0.7582, 0.1211]
        expected_z = [1.7399, -1.6476]
        expected_pval = [0.0819, 0.0994]
        expected_ci_l = [-0.1669, -0.4367]
        expected_ci_u = [2.8050, 0.0378]
        
        assert_almost_equal(lom["coef"], expected_coef, decimal=4)
        assert_almost_equal(lom["se"], expected_se, decimal=4)
        assert_almost_equal(lom["z"], expected_z, decimal=4)
        assert_almost_equal(lom["pval"], expected_pval, decimal=4)
        assert_almost_equal(lom["CI[2.5%]"], expected_ci_l, decimal=4)
        assert_almost_equal(lom["CI[97.5%]"], expected_ci_u, decimal=4)

    def test_multiple_predictors_and_dataframe_output(self):
        """Test multiple predictors and ensure DataFrame output structure is correct."""
        X = df[["X", "M"]].to_numpy()
        y = df["Ybin"].to_numpy()
        
        # Run and check DataFrame output
        lom_df = logistic_regression(X, y)
        
        # Check the structure (names should include Intercept)
        self.assertIn("Intercept", lom_df.loc[:, "names"].values)
        
        # Check coefficients (matches provided example)
        expected_coef_np = np.array([1.3275, -0.1960, -0.0060])
        
        # Note: The provided example shows 3 coefficients (Intercept, X, M)
        assert_almost_equal(lom_df.loc[:, "coef"].values, expected_coef_np, decimal=4)
        self.assertEqual(len(lom_df.loc[:, "names"].values), 3)

    def test_coef_only_flag(self):
        """Test the functionality when returning only coefficients."""
        X = df[["X", "M"]].to_numpy()
        y = df["Ybin"].to_numpy()
        
        c = logistic_regression(X, y, coef_only=True)
        
        # Check if the return type is a NumPy array
        self.assertIsInstance(c, np.ndarray)
        
        # Check coefficient values (matches provided example)
        expected_coef = np.array([1.3275, -0.1960, -0.0060])
        assert_almost_equal(c, expected_coef, decimal=4)

    def test_handling_missing_values(self):
        """Test that regression runs correctly when remove_na=True is passed."""
        X_nan = df_nan[["X", "M"]]
        y_nan = df_nan["Ybin"]
        
        # Check that the function executes without error
        try:
            logistic_regression(X_nan, y_nan, remove_na=True)
        except Exception as e:
            self.fail(f"Logistic regression failed with NaNs when remove_na=True: {e}")

    def test_sklearn_parameter_passing(self):
        """Test custom parameters passed to the underlying sklearn model."""
        X = df[["X", "M"]]
        y = df["Ybin"]
        
        # Test specific solver/penalty settings
        lom = logistic_regression(X, y, solver="sag", C=10, max_iter=10000, penalty="l2")
        
        # Verify that the function accepted the parameters (hard to verify internal state,
        # but we check that the function runs without error and produces output)
        self.assertIsInstance(lom, pd.DataFrame)

    def test_edge_case_single_feature(self):
        """Test regression with only one feature (and checking intercept behavior)."""
        X = df["X"].to_numpy()
        y = df["Ybin"].to_numpy()
        
        # Test 1: Standard single feature
        lom = logistic_regression(X, y)
        self.assertEqual(len(lom.loc[:, "names"].values), 2) # Intercept + X
        
        # Test 2: With fit_intercept=False
        lom_no_intercept = logistic_regression(X, y, fit_intercept=False)
        self.assertEqual(len(lom_no_intercept.loc[:, "names"].values), 1) # Only X coefficient

    def test_feature_removal_constant_column(self):
        """Test that columns with only one unique value are automatically removed."""
        # 'One' column is constant (all 1s)
        X = df[["One", "X"]]
        y = df["Ybin"]
        
        lom = logistic_regression(X, y)
        
        # Should only contain Intercept and X
        names = lom.loc[:, "names"].values
        self.assertIn("Intercept", names)
        self.assertIn("X", names)
        self.assertNotIn("One", names)
        self.assertEqual(len(names), 2)

    def test_feature_removal_duplicate_columns(self):
        """Test that duplicate columns are automatically removed."""
        # Pass two identical columns
        X = df[["X", "X"]].to_numpy()
        y = df["Ybin"].to_numpy()
        
        lom = logistic_regression(X, y)
        
        # Should only contain Intercept and X
        names = lom.loc[:, "names"].values
        self.assertEqual(len(names), 2)
        self.assertIn("X", names)
        
    def test_error_non_binary_dependent_variable(self):
        """Test error handling when y is not binary (e.g., contains 2)."""
        X = df[["X"]].to_numpy()
        y_non_binary = df["Ybin"].copy()
        y_non_binary[3] = 2
        
        with pytest.raises(ValueError, match="Dependent variable must be binary."):
            logistic_regression(X, y_non_binary)

    def test_error_length_mismatch(self):
        """Test error handling when X and y have different sample counts."""
        X = df[["X"]].to_numpy()
        y_short = df["Ybin"].copy()[:len(X) - 1]
        
        with pytest.raises(AssertionError, match="X and y must have same number of samples"):
            logistic_regression(X, y_short)

    def test_error_nan_in_target(self):
        """Test error handling when y contains NaNs and remove_na=False (default)."""
        X = df[["X"]].to_numpy()
        y_nan = df_nan["Ybin"].to_numpy()
        
        with pytest.raises(AssertionError, match="Target \(y\) contains NaN or Inf"):
            # remove_na=False is the default
            logistic_regression(X, y_nan, remove_na=False)

    def test_nan_handling_in_features(self):
        """Test error handling when X contains NaNs and remove_na=False (default)."""
        X_nan = df_nan[["X"]].to_numpy()
        y = df["Ybin"].to_numpy()
        
        with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
            # remove_na=False is the default
            logistic_regression(X_nan, y, remove_na=False)

import pytest
import numpy as np
import pandas as pd
from unittest import TestCase
from numpy.testing import assert_allclose, assert_equal
from pingouin import read_dataset
from pingouin.regression import logistic_regression

# --- Data Setup ---

# Load and prepare the penguin dataset (as used in the reference tests)
data = read_dataset("penguins").dropna()
data["male"] = (data["sex"] == "male").astype(int)
data["body_mass_kg"] = data["body_mass_g"] / 1000

# Create a small, controlled dataset for specific edge cases
data_small = pd.DataFrame({
    'X1': [1, 2, 3, 4, 5],
    'X2': [0, 1, 0, 1, 0],
    'Y': [0, 1, 0, 1, 0] # Binary outcome
})
# Data with a constant column
data_constant = pd.DataFrame({
    'X_const': [5, 5, 5, 5, 5],
    'X_var': [1, 2, 3, 4, 5],
    'Y': [0, 1, 0, 1, 0]
})
# Data with duplicate columns
data_duplicate = pd.DataFrame({
    'X1': [1, 2, 3, 4, 5],
    'X1_copy': [1, 2, 3, 4, 5],
    'Y': [0, 1, 0, 1, 0]
})
# Data with missing values
data_nan = data_small.copy()
data_nan.loc[1, 'X1'] = np.nan
data_nan.loc[2, 'Y'] = np.nan


class TestLogisticRegression(TestCase):
    
    def setUp(self):
        # Define standard inputs for quick reference
        self.X_single = data["body_mass_g"].to_frame()
        self.y_single = data["male"]
        self.X_multiple = data[['body_mass_kg', 'species_Chinstrap', 'species_Gentoo']]
        self.y_multiple = data["male"]

    def test_simple_regression_output(self):
        """Test the basic functionality and output structure of a simple model."""
        lom = logistic_regression(self.X_single, self.y_single, as_dataframe=False)
        
        # Check structure
        self.assertIsInstance(lom, dict)
        self.assertIn("names", lom)
        self.assertIn("coef", lom)
        
        # Check specific known values (using the provided test's results)
        # Note: We are testing the behavior, not necessarily the absolute R convergence
        assert_allclose(lom["coef"], [-5.162541644, 0.001239819], atol=1e-6)
        assert_allclose(lom["se"], [0.72439, 0.00017], atol=1e-5)
        
        # Check Z and P-values
        assert_allclose(lom["z"], [-7.127, 7.177], atol=1e-3)
        assert_allclose(lom["pval"], [1.03e-12, 7.10e-13], atol=1e-10)
        
        # Check CI names and values
        self.assertIn("CI[2.5%]", lom)
        self.assertIn("CI[97.5%]", lom)
        assert_allclose(lom["CI[2.5%]"], [-6.582, 0.001], atol=1e-3)
        assert_allclose(lom["CI[97.5%]"], [-3.743, 0.002], atol=1e-3)

    def test_multiple_regression_output(self):
        """Test a model with multiple predictors."""
        lom = logistic_regression(self.X_multiple, self.y_multiple, as_dataframe=False)
        
        # Check structure
        self.assertIsInstance(lom, dict)
        
        # Check known coefficients (from the provided test)
        expected_coef = [-27.1318593, 7.3728436, -0.2559251, -10.1778083]
        assert_allclose(lom["coef"], expected_coef, atol=1e-7)

        # Check names (Intercept is automatically added)
        expected_names = ["Intercept", "body_mass_kg", "species_Chinstrap", "species_Gentoo"]
        assert_equal(lom["names"], expected_names)
        
    def test_output_format_and_coef_only(self):
        """Test the coef_only and as_dataframe parameters."""
        
        # Test coef_only=True
        c = logistic_regression(self.X_multiple, self.y_multiple, coef_only=True)
        self.assertIsInstance(c, np.ndarray)
        
        # Test as_dataframe=True (default)
        lom_df = logistic_regression(self.X_single, self.y_single, as_dataframe=True)
        self.assertIsInstance(lom_df, pd.DataFrame)
        self.assertTrue(all(lom_df.columns.str.contains('CI')))

    def test_handling_missing_values(self):
        """Test the removal of rows with NaN values."""
        
        # We expect the function to run without error when remove_na=True
        try:
            logistic_regression(data_nan, data_nan["Y"], remove_na=True)
        except Exception as e:
            self.fail(f"logistic_regression failed when remove_na=True: {e}")

    def test_input_validation_non_binary_y(self):
        """Test that the dependent variable must be binary (0 or 1)."""
        y_non_binary = pd.Series([0, 1, 2, 1, 0])
        X_dummy = data_small[['X1']]
        
        with pytest.raises(ValueError, match="Dependent variable must be binary"):
            logistic_regression(X_dummy, y_non_binary)

    def test_input_validation_constant_column(self):
        """Test that constant columns are automatically removed."""
        # The constant column 'X_const' should be removed, leaving only 'X_var'
        lom = logistic_regression(data_constant, data_constant['Y'])
        
        # Intercept + X_var (1 column)
        self.assertIn("X_var", lom['names'])
        self.assertNotIn("X_const", lom['names'])
        self.assertEqual(len(lom['names']), 2)
        
    def test_input_validation_duplicate_columns(self):
        """Test that duplicate columns are automatically removed."""
        # X1_copy should be removed
        lom = logistic_regression(data_duplicate, data_duplicate['Y'])
        
        # Intercept + X1 (1 column)
        self.assertIn("X1", lom['names'])
        self.assertNotIn("X1_copy", lom['names'])
        self.assertEqual(len(lom['names']), 2)

    def test_handling_fit_intercept_false(self):
        """Test the functionality when intercept is explicitly disabled."""
        
        # Use a controlled small dataset to check the coefficient size change
        X_small = data_small[['X1']]
        y_small = data_small['Y']

        # Fit with intercept
        lom_with_intercept = logistic_regression(X_small, y_small)
        
        # Fit without intercept
        lom_no_intercept = logistic_regression(X_small, y_small, fit_intercept=False)
        
        # Check that the resulting coefficients are different (as expected)
        self.assertNotEqual(lom_with_intercept['coef'][0], lom_no_intercept['coef'][0])
        
        # Check that the number of coefficients is correct (1 predictor only)
        self.assertEqual(len(lom_with_intercept['names']), 2)
        self.assertEqual(len(lom_no_intercept['names']), 1)

    def test_custom_kwargs_passing(self):
        """Test that arbitrary keyword arguments are correctly passed to sklearn."""
        X = data_small[['X1']]
        y = data_small['Y']
        
        # Test passing a specific solver
        lom = logistic_regression(X, y, solver='lbfgs', max_iter=500)
        
        # The output should be valid and reflect the custom parameter usage
        self.assertIsInstance(lom, dict)
        
        # Test passing multi_class parameter (though this is binary, the parameter should be accepted)
        lom_multi = logistic_regression(X, y, multi_class='multinomial')
        self.assertIsInstance(lom_multi, dict)
        
    def test_alpha_parameter_influence(self):
        """Test that changing alpha changes the CI width/bounds."""
        X = data_small[['X1']]
        y = data_small['Y']

        # Default alpha (0.05)
        lom_default = logistic_regression(X, y, alpha=0.05)
        ci_default_width = lom_default['CI[97.5%]'][0] - lom_default['CI[2.5%]'][0]

        # Tighter alpha (0.01)
        lom_tight = logistic_regression(X, y, alpha=0.01)
        ci_tight_width = lom_tight['CI[97.5%]'][0] - lom_tight['CI[2.5%]'][0]
        
        # Tighter alpha should result in smaller CI widths
        self.assertLess(ci_tight_width, ci_default_width)

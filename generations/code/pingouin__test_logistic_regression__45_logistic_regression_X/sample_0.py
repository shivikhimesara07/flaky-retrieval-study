import pytest
import numpy as np
import pandas as pd
from pingouin.regression import logistic_regression
from numpy.testing import assert_allclose, assert_almost_equal
from pandas.testing import assert_frame_equal

# --- Setup Data ---

# Use the penguins dataset for regression tests
# We load the dataset and preprocess it similar to the examples
@pytest.fixture(scope="session")
def penguins_data():
    """Fixture to load and prepare the penguins dataset."""
    # Note: We use pg.read_dataset here, assuming it's available in the test environment
    from pingouin import read_dataset
    df = read_dataset("penguins")
    
    # Convert target variable to binary (male: 1, female: 0)
    df['male'] = (df['sex'] == 'male').astype(int)
    
    # Scale body mass for stability and comparison
    df['body_mass_kg'] = df['body_mass_g'] / 1000
    
    return df

# --- Test Suite ---

class TestLogisticRegression:
    
    def test_simple_regression_dataframe_output(self, penguins_data):
        """Tests simple binary logistic regression with DataFrame output."""
        X = penguins_data['body_mass_kg']
        y = penguins_data['male']
        
        # Run regression
        lom = logistic_regression(X, y, as_dataframe=True)
        
        # Basic structure checks
        assert isinstance(lom, pd.DataFrame)
        assert list(lom.columns) == ['names', 'coef', 'se', 'z', 'pval', 'CI[2.5%]', 'CI[97.5%]']
        assert len(lom) == 2 # Intercept + 1 predictor
        
        # Verify coefficients against known values (using the documented example's values)
        # Note: Values might vary slightly based on internal solver implementation, 
        # but they should be very close to the provided example results.
        expected_coef = np.array([-5.162541644, 1.239819])
        actual_coef = lom['coef'].to_numpy()
        assert_allclose(actual_coef, expected_coef, atol=1e-5)

    def test_simple_regression_numpy_output(self, penguins_data):
        """Tests simple binary logistic regression returning only numpy arrays (dictionary)."""
        X = penguins_data['body_mass_kg'].to_numpy()
        y = penguins_data['male'].to_numpy()
        
        # Run regression, requesting dict output
        lom = logistic_regression(X, y, as_dataframe=False)
        
        assert isinstance(lom, dict)
        assert 'coef' in lom
        assert 'se' in lom
        assert 'pval' in lom
        
        expected_coef = np.array([-5.162541644, 1.239819])
        actual_coef = lom['coef']
        assert_allclose(actual_coef, expected_coef, atol=1e-5)
        
    def test_multiple_predictors(self, penguins_data):
        """Tests multiple binary logistic regression with categorical predictors."""
        df = penguins_data.copy()
        # Dummy-code species, dropping the first level (Adelie)
        df_dum = pd.get_dummies(df, columns=["species"], drop_first=True)
        
        X = df_dum[["body_mass_kg", "species_Chinstrap", "species_Gentoo"]].values
        y = df_dum["male"].values
        
        # Run regression
        lom = logistic_regression(X, y, as_dataframe=False)
        
        # Verify the structure and coefficient count (Intercept + 3 predictors = 4)
        assert len(lom['coef']) == 4
        
        # Verify coefficients against known values (from provided example)
        expected_coef = np.array([-27.1318593, 7.3728436, -0.2559251, -10.1778083])
        actual_coef = lom['coef']
        assert_allclose(actual_coef, expected_coef, atol=1e-6)

    def test_coef_only_flag(self, penguins_data):
        """Tests that the function returns only coefficients when coef_only=True."""
        X = penguins_data['body_mass_kg']
        y = penguins_data['male']
        
        result = logistic_regression(X, y, coef_only=True)
        
        assert isinstance(result, np.ndarray)
        assert len(result) == 2
        assert_allclose(result, [-5.162541644, 1.239819], atol=1e-5)

    def test_remove_na_handling(self, penguins_data):
        """Tests handling of missing values using remove_na=True."""
        df = penguins_data.copy()
        
        # Introduce NaNs in predictor (X) and target (y)
        df.loc[1, "body_mass_kg"] = np.nan
        df.loc[10, "male"] = np.nan
        
        X_nan = df['body_mass_kg']
        y_nan = df['male']
        
        # Regression should run successfully with NaNs removed
        try:
            lom = logistic_regression(X_nan, y_nan, remove_na=True)
            assert isinstance(lom, pd.DataFrame)
        except Exception as e:
            pytest.fail(f"Logistic regression failed when remove_na=True: {e}")

    def test_no_na_failure(self, penguins_data):
        """Tests that regression fails if NaNs are present and remove_na=False (default)."""
        df = penguins_data.copy()
        
        # Introduce NaNs in predictor (X)
        df.loc[1, "body_mass_kg"] = np.nan
        
        X_nan = df['body_mass_kg']
        y = df['male']
        
        # Expect a failure (likely an assertion error or exception related to NaN/Inf check)
        with pytest.raises(AssertionError):
            logistic_regression(X_nan, y, remove_na=False)

    def test_input_type_series_vs_dataframe(self, penguins_data):
        """Tests flexibility in input types (Pandas Series vs DataFrame)."""
        
        # Test 1: Pandas Series (Single predictor)
        X_series = penguins_data['body_mass_kg']
        y = penguins_data['male']
        lom_s = logistic_regression(X_series, y, as_dataframe=False)
        assert isinstance(lom_s, dict)
        
        # Test 2: Pandas DataFrame (Multiple predictors)
        df_dum = pd.get_dummies(penguins_data, columns=["species"], drop_first=True)
        X_df = df_dum[["body_mass_kg", "species_Chinstrap", "species_Gentoo"]]
        y = df_dum["male"]
        lom_d = logistic_regression(X_df, y, as_dataframe=False)
        assert isinstance(lom_d, dict)
        
    def test_column_cleanup_constant_and_duplicate(self, penguins_data):
        """Tests that the function correctly handles constant and duplicate columns."""
        
        # X1 is a constant column (all ones)
        X1 = pd.Series([1] * 10)
        # X2 is the actual predictor
        X2 = penguins_data['body_mass_kg']
        # X3 is a duplicate of X2
        X3 = X2.copy()
        
        # Input X: [Constant, Predictor, Duplicate]
        X_input = pd.DataFrame({'C': X1, 'P': X2, 'D': X3})
        y = penguins_data['male']
        
        # Run regression
        lom = logistic_regression(X_input, y, as_dataframe=True)
        
        # Expected names: Intercept, Predictor (C and D should be dropped)
        # The structure expects names before intercept
        expected_names = ["Intercept", "P"]
        actual_names = lom['names'].to_numpy()
        
        # Check that only Intercept and the unique predictor remain
        assert_allclose(actual_names, expected_names)
        assert len(lom) == 2

    def test_kwargs_solver_and_penalty(self, penguins_data):
        """Tests passing custom sklearn kwargs (solver and penalty)."""
        X = penguins_data['body_mass_kg']
        y = penguins_data['male']
        
        # Use a specific solver and regularization strength
        lom = logistic_regression(X, y, solver='sag', penalty='l2', C=0.1)
        
        # Check that the calculation completes without error
        assert isinstance(lom, pd.DataFrame)
        assert len(lom) == 2

    def test_fit_intercept_false(self, penguins_data):
        """Tests the functionality when intercept is explicitly disabled."""
        X = penguins_data['body_mass_kg']
        y = penguins_data['male']
        
        # Run regression without intercept
        lom = logistic_regression(X, y, fit_intercept=False, as_dataframe=False)
        
        # Expect coefficients and SEs to be present
        assert 'coef' in lom
        assert len(lom['coef']) == 1 # No intercept
        
        # Verify the magnitude difference (the intercept was forced to 0)
        # The coefficient should be significantly different from the one found with intercept
        lom_with_int = logistic_regression(X, y, as_dataframe=False)
        
        # Check that the coefficient is much closer to 0 than the standard model's intercept
        assert np.abs(lom['coef'][0]) < np.abs(lom_with_int['coef'][0])

    def test_error_dependent_variable_not_binary(self, penguins_data):
        """Tests that a ValueError is raised if the dependent variable is not binary."""
        X = penguins_data['body_mass_kg']
        y_non_binary = penguins_data['male'].copy()
        
        # Set a value outside {0, 1}
        y_non_binary.iloc[0] = 2 
        
        with pytest.raises(ValueError) as excinfo:
            logistic_regression(X, y_non_binary)
        
        assert "Dependent variable must be binary" in str(excinfo.value)

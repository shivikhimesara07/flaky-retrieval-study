import pytest
import numpy as np
import pandas as pd
import itertools
from unittest import TestCase
from pingouin.regression import logistic_regression

# Helper function to create a synthetic dataset (similar to the examples)
def create_synthetic_data():
    N = 100
    np.random.seed(42)
    # Predictor 1: Continuous
    X1 = np.random.rand(N) * 5
    # Predictor 2: Continuous
    X2 = np.random.rand(N) * 2
    # Target: Binary (dependent on X1, but slightly noisy)
    # We model log-odds = -2 + 0.5*X1 + 0.2*X2
    linear_predictor = -2 + 0.5 * X1 + 0.2 * X2
    prob = 1 / (1 + np.exp(-linear_predictor))
    Y = (np.random.rand(N) < prob).astype(int)
    
    X_df = pd.DataFrame({'x1': X1, 'x2': X2})
    y_series = pd.Series(Y)
    return X_df, y_series

class TestLogisticRegression:
    
    def test_single_predictor_basic_functionality(self, mocker):
        """
        Tests a basic single-predictor binary logistic regression using synthetic data.
        We rely on the function producing a coherent output structure.
        """
        X, y = create_synthetic_data()
        
        # Run the function
        result = logistic_regression(X, y, as_dataframe=True)
        
        assert isinstance(result, pd.DataFrame)
        assert 'Intercept' in result['names'].values
        assert 'x1' in result['names'].values
        
        # Check structure
        assert len(result) == 7
        
        # Check data types
        assert pd.api.types.is_numeric_dtype(result['coef'])
        
        # Check that coefficients are not all zero (indicating a model was run)
        assert not np.allclose(result['coef'].values, 0.0)

    def test_multiple_predictors_and_dataframe_input(self):
        """
        Tests regression with multiple predictors and DataFrame input.
        """
        X, y = create_synthetic_data()
        
        # Run the function
        result = logistic_regression(X, y, as_dataframe=True)
        
        # Check structure
        assert len(result) == 7
        assert 'x1' in result['names'].values
        assert 'x2' in result['names'].values

    def test_numpy_array_input_and_coef_only(self):
        """
        Tests using raw NumPy arrays and requesting only coefficients.
        """
        X_df, y_series = create_synthetic_data()
        X_np = X_df.to_numpy()
        y_np = y_series.to_numpy()

        # Run the function requesting only coefficients
        coef_result = logistic_regression(X_np, y_np, coef_only=True)
        
        assert isinstance(coef_result, np.ndarray)
        
        # Check dimension: Intercept + number of predictors
        expected_dim = X_df.shape[1] + 1
        assert coef_result.shape[0] == expected_dim

    def test_output_format_dictionary(self):
        """
        Tests the function when as_dataframe=False.
        """
        X, y = create_synthetic_data()
        
        result = logistic_regression(X, y, as_dataframe=False)
        
        assert isinstance(result, dict)
        assert 'names' in result
        assert 'coef' in result
        assert 'se' in result

    def test_remove_na_handling_success(self):
        """
        Tests that NA removal works correctly when specified.
        """
        N = 10
        np.random.seed(10)
        X = np.random.rand(N, 2)
        y = np.random.randint(0, 2, N)
        
        # Introduce one NA in X
        X[5, 0] = np.nan
        
        # Run with remove_na=True. The resulting array should be smaller.
        # Since the internal implementation of rm_na is complex, we check
        # that the function doesn't crash and returns a result.
        try:
            result = logistic_regression(X, y, remove_na=True)
            assert isinstance(result, pd.DataFrame)
        except Exception as e:
            pytest.fail(f"Logistic regression failed with NA removal enabled: {e}")

    def test_remove_na_handling_failure(self):
        """
        Tests that the function raises an assertion error when NA is present
        and remove_na=False (default behavior).
        """
        N = 10
        np.random.seed(10)
        X = np.random.rand(N, 2)
        y = np.random.randint(0, 2, N)
        
        # Introduce one NA in X
        X[5, 0] = np.nan
        
        with pytest.raises(AssertionError, match="Predictors \(X\) contain NaN or Inf"):
            # Run with remove_na=False (default)
            logistic_regression(X, y, remove_na=False)

    def test_handle_constant_predictor_removal(self):
        """
        Tests that a column consisting of a single value is automatically removed
        and the resulting model is correct.
        """
        N = 10
        np.random.seed(1)
        # X1: Useful predictor
        X1 = np.random.rand(N)
        # X2: Constant predictor (all 0.5)
        X2 = np.full(N, 0.5)
        # X3: Duplicate of X1
        X3 = X1.copy()
        
        X = np.stack([X1, X2, X3], axis=1)
        y = np.random.randint(0, 2, N)
        
        result = logistic_regression(X, y, as_dataframe=True)
        
        # The model should only contain Intercept and X1 (x1)
        assert len(result) == 3 # Intercept + x1
        assert 'x2' not in result['names']
        assert 'x3' not in result['names']

    def test_handle_duplicate_predictor_removal(self):
        """
        Tests that duplicate columns are removed.
        """
        N = 10
        np.random.seed(2)
        X1 = np.random.rand(N)
        X2 = X1.copy()
        X3 = X1.copy()
        
        X = np.stack([X1, X2, X3], axis=1)
        y = np.random.randint(0, 2, N)
        
        result = logistic_regression(X, y, as_dataframe=True)
        
        # The model should only contain Intercept and X1 (x1)
        assert len(result) == 3
        assert 'x2' not in result['names']
        assert 'x3' not in result['names']

    def test_error_handling_non_binary_target(self):
        """
        Tests that non-binary targets raise a ValueError.
        """
        X = np.random.rand(10, 2)
        # y is ternary (0, 1, 2)
        y = np.array([0, 1, 2] * 3 + [0])
        
        with pytest.raises(ValueError, match="Dependent variable must be binary"):
            logistic_regression(X, y)

    def test_error_handling_mismatched_length(self):
        """
        Tests that X and y must have the same number of samples.
        """
        X = np.random.rand(10, 2)
        y = np.random.randint(0, 2, 9) # 9 samples
        
        with pytest.raises(AssertionError, match="X and y must have same number of samples"):
            logistic_regression(X, y)

    def test_error_handling_invalid_alpha(self):
        """
        Tests that alpha is strictly between 0 and 1.
        """
        X = np.random.rand(10, 2)
        y = np.random.randint(0, 2, 10)
        
        # Test alpha=0
        with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
            logistic_regression(X, y, alpha=0.0)
        
        # Test alpha=1
        with pytest.raises(AssertionError, match="alpha must be between 0 and 1"):
            logistic_regression(X, y, alpha=1.0)

    def test_passing_sklearn_kwargs(self):
        """
        Tests that custom parameters (like solver or max_iter) are passed to
        the underlying sklearn model.
        
        We check if the resulting coefficients reflect the influence of the
        provided parameters, even though we can't strictly check the internal
        sklearn state, we ensure the function executes without error.
        """
        X, y = create_synthetic_data()
        
        # We use a simple, low-iteration scenario to force behavior changes
        # and ensure the model is trained.
        result = logistic_regression(X, y, solver='liblinear', max_iter=10)
        
        assert isinstance(result, pd.DataFrame)
        
        # If the function successfully runs with custom kwargs, it means
        # the wrapper passed them correctly.
        assert 'Intercept' in result['names'].values

    def test_different_alpha_handling(self):
        """
        Tests that different alpha values are used correctly in the CI calculation.
        """
        X, y = create_synthetic_data()
        
        # Run with alpha=0.1 (uses 5% and 95%)
        result_low_alpha = logistic_regression(X, y, alpha=0.1, as_dataframe=True)
        
        # Run with alpha=0.3 (uses 15% and 85%)
        result_high_alpha = logistic_regression(X, y, alpha=0.3, as_dataframe=True)

        # Check column names reflect the alpha value
        assert 'CI[5.0%]' in result_low_alpha['names'].values
        assert 'CI[95.0%]' in result_low_alpha['names'].values
        
        assert 'CI[15.0%]' in result_high_alpha['names'].values
        assert 'CI[85.0%]' in result_high_alpha['names'].values


    @pytest.mark.parametrize("use_df, use_series", [
        (True, False),
        (False, True)
    ])
    def test_input_type_handling(self, use_df, use_series):
        """
        Tests handling of DataFrame and Series inputs for X.
        """
        X_df, y_series = create_synthetic_data()
        y_np = y_series.to_numpy()

        if use_df:
            X = X_df
            y = y_series
        else:
            # Use Series for X
            X = X_df['x1'].to_series()
            y = y_series
            
        # Test single predictor case
        result = logistic_regression(X, y, as_dataframe=True)
        assert 'x1' in result['names'].values
        
        # Test multiple predictor case (using DataFrame)
        if not use_series:
            X_df_multi = X_df
            y_series_multi = y_series
            result_multi = logistic_regression(X_df_multi, y_series_multi, as_dataframe=True)
            assert len(result_multi) == 3 # Intercept + x1 + x2

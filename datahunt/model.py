import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.utils import resample

def train_and_evaluate():
    """
    R7 Requirement: Train a baseline model with a time-based split and 
    report a metric (RMSE) with a bootstrapped confidence interval.
    """
    print("Loading processed data...")
    df = pd.read_parquet("data/processed/structured_dataset.parquet")
    
    # Ensure data is sorted chronologically for a proper time-based split
    df = df.sort_values(["time", "geo"])
    
    # Define our features (X) and target variable (y)
    X_cols = ["beds_per_100k", "life_expectancy"]
    y_col = "mortality_rate"
    
    # Time-based split: Train on data before 2020, Test on 2020 and later
    train_mask = df["time"] < 2020
    test_mask = df["time"] >= 2020
    
    X_train, y_train = df.loc[train_mask, X_cols], df.loc[train_mask, y_col]
    X_test, y_test = df.loc[test_mask, X_cols], df.loc[test_mask, y_col]
    
    print(f"Training on {len(X_train)} rows (pre-2020)")
    print(f"Testing on {len(X_test)} rows (2020 and later)\n")
    
    # Train the baseline regression model
    model = Ridge(alpha=1.0)
    model.fit(X_train, y_train)
    
    # Generate predictions on the test set
    y_pred = model.predict(X_test)
    
    # Calculate baseline RMSE (Root Mean Squared Error) using np.sqrt
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    print(f"Baseline RMSE: {rmse:.2f} deaths per 100k inhabitants")
    
    # ---------------------------------------------------------
    # Bootstrapping for 95% Confidence Interval
    # ---------------------------------------------------------
    n_iterations = 1000
    bootstrapped_scores = []
    
    # Reset indices to align arrays for resampling
    y_test_array = y_test.values
    
    for i in range(n_iterations):
        # Resample the actuals and predictions together
        y_test_resampled, y_pred_resampled = resample(y_test_array, y_pred, random_state=i)
        score = np.sqrt(mean_squared_error(y_test_resampled, y_pred_resampled))
        bootstrapped_scores.append(score)
        
    # Calculate the 2.5th and 97.5th percentiles for the 95% CI
    lower_ci = np.percentile(bootstrapped_scores, 2.5)
    upper_ci = np.percentile(bootstrapped_scores, 97.5)
    
    print(f"95% Confidence Interval for RMSE: [{lower_ci:.2f}, {upper_ci:.2f}]")

if __name__ == "__main__":
    train_and_evaluate()
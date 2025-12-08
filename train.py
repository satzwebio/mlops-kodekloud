#!/usr/bin/env python3
"""
Camp Fitbitz — Training Script with MLflow
"""

import argparse
import sys
import os
import pandas as pd
import numpy as np
from joblib import dump
from sklearn.ensemble import IsolationForest
# MLflow imports
import mlflow
import mlflow.sklearn


def parse_args(argv=None):
    """Parse command-line arguments for the Camp Fitbitz training script."""
    parser = argparse.ArgumentParser(description="Camp Fitbitz: Log Model Artifact with MLflow")
    parser.add_argument("--data-path", default="fitness_data.csv")
    parser.add_argument("--n-estimators", type=int, default=100)
    parser.add_argument("--contamination", type=float, default=0.05)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--experiment-name", type=str, default=None)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    print("Camp Fitbitz — Training Script")

    # Reproducibility Control
    np.random.seed(args.random_state)

    # Reading the dataset
    df = pd.read_csv(args.data_path)
    if df.empty:
        print("Warning: The dataset is empty.")
    else:
        print("Dataset preview:")
        print(df.head(3))
    
    # Prepare data for training   
    num_cols = sorted(df.select_dtypes(include="number").columns)
    X = df[num_cols].dropna()
    print(f'Features selected: {len(num_cols)}')
    print(f'Training matrix shape: {X.shape[0]} rows × {X.shape[1]} columns')

    # Set experiment name
    if args.experiment_name:
        mlflow.set_experiment(args.experiment_name)

    # Log parameters with MLflow
    mlflow.log_param("n_estimators", args.n_estimators)
    mlflow.log_param("contamination", args.contamination)
    mlflow.log_param("random_state", args.random_state)

    # Model Training
    model = IsolationForest(
        n_estimators=args.n_estimators,
        contamination=args.contamination,
        random_state=args.random_state
    )
    model.fit(X)
    labels = model.predict(X)
    anomaly_rate = (labels == -1).mean()
    print(f"Anomaly rate: {anomaly_rate:.3f}")

    # Log metrics with MLflow
    mlflow.log_metric("anomaly_rate", anomaly_rate)

    # Log trained model to MLflow (stored in MinIO)
    mlflow.sklearn.log_model(model, name="model")
    print("Model logged to MLflow")

if __name__ == "__main__":
    sys.exit(main())

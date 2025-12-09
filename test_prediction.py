#!/usr/bin/env python3
"""
Camp Fitbitz - Test Model Predictions

This script sends prediction requests to a deployed MLflow model server
and displays the results.
"""

import argparse
import sys
import json
import requests


def parse_args(argv=None):
    """Parse command-line arguments"""
    parser = argparse.ArgumentParser(
        description="Test predictions from MLflow model server"
    )
    parser.add_argument(
        "--endpoint",
        default="http://localhost:30501/invocations",
        help="Model server endpoint URL (default: http://localhost:30501/invocations)"
    )
    parser.add_argument(
        "--data-file",
        default="sample_request.json",
        help="JSON file with request data (default: sample_request.json)"
    )
    return parser.parse_args(argv)


def load_request_data(file_path):
    """Load request data from JSON file"""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"ERROR: Data file not found: {file_path}")
        return None
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in file: {e}")
        return None


def send_prediction_request(endpoint, data):
    """Send prediction request to model server"""
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(
            endpoint,
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None
        else:
            error_msg = f"Server returned status {response.status_code}"
            try:
                error_details = response.json()
                error_msg += f": {error_details}"
            except:
                error_msg += f": {response.text}"
            return None, error_msg

    except requests.exceptions.ConnectionError:
        return None, f"Connection failed. Is the server running at {endpoint}?"
    except requests.exceptions.Timeout:
        return None, "Request timed out after 30 seconds"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"


def interpret_predictions(predictions):
    """Interpret IsolationForest predictions"""
    interpretations = []

    if isinstance(predictions, dict):
        pred_list = predictions.get('predictions', [])
    elif isinstance(predictions, list):
        pred_list = predictions
    else:
        pred_list = [predictions]

    for i, pred in enumerate(pred_list, 1):
        if pred == 1:
            interpretation = "NORMAL"
            meaning = "The fitness data follows typical patterns"
        elif pred == -1:
            interpretation = "ANOMALY"
            meaning = "The fitness data has unusual values - review recommended"
        else:
            interpretation = "UNKNOWN"
            meaning = f"Unexpected prediction value: {pred}"

        interpretations.append({
            'record': i,
            'prediction': pred,
            'interpretation': interpretation,
            'meaning': meaning
        })

    return interpretations


def main(argv=None):
    args = parse_args(argv)

    print("Camp Fitbitz - Model Prediction Tester")
    print("=" * 50)
    print(f"Endpoint: {args.endpoint}")
    print(f"Data file: {args.data_file}")
    print()

    # Load request data
    print("Loading request data...")
    data = load_request_data(args.data_file)
    if data is None:
        return 1

    # Count records
    if 'dataframe_split' in data:
        num_records = len(data['dataframe_split']['data'])
        print(f"Found {num_records} record(s) to predict")
    print()

    # Send prediction request
    print("Sending prediction request...")
    predictions, error = send_prediction_request(args.endpoint, data)

    if error:
        print(f"FAILED: {error}")
        return 1

    print("SUCCESS: Received predictions")
    print()

    # Display results
    print("Prediction Results:")
    print("-" * 50)

    interpretations = interpret_predictions(predictions)

    for result in interpretations:
        print(f"Record {result['record']}:")
        print(f"  Prediction: {result['prediction']} ({result['interpretation']})")
        print(f"  Meaning: {result['meaning']}")
        print()

    # Summary
    anomaly_count = sum(1 for r in interpretations if r['prediction'] == -1)
    normal_count = sum(1 for r in interpretations if r['prediction'] == 1)

    print("Summary:")
    print(f"  Total records: {len(interpretations)}")
    print(f"  Normal: {normal_count}")
    print(f"  Anomalies: {anomaly_count}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

# Dockerfile for Camp Fitbitz Model Serving
# This Dockerfile packages the AI Chef's anomaly detection model for deployment

# TODO 1: Choose the base Python image
# Hint: Use python:3.12-slim for a lightweight image
FROM ___

# Set the working directory inside the container
WORKDIR /app

# TODO 2: Install required Python packages
# Hint: Install mlflow, scikit-learn, pandas, and boto3
RUN pip install --no-cache-dir \
    ___ \
    ___ \
    ___ \
    ___

# TODO 3: Set environment variables for MLflow connection
# Hint: MLFLOW_TRACKING_URI should point to the mlflow-service in Kubernetes (http://mlflow-service:5000)
# Hint: MLFLOW_S3_ENDPOINT_URL should point to the minio-service (http://minio-service:9000)
ENV MLFLOW_TRACKING_URI=___
ENV MLFLOW_S3_ENDPOINT_URL=___
ENV AWS_ACCESS_KEY_ID=minioadmin
ENV AWS_SECRET_ACCESS_KEY=minioadmin

# TODO 4: Expose the port that the model server will listen on
# Hint: Use port 5001
EXPOSE ___

# TODO 5: Define the command to start the MLflow model server
# Hint: Use mlflow models serve with the following flags:
#   -m models:/camp-fitbitz-anomaly-detector/1  (model URI from registry)
#   -h 0.0.0.0  (bind to all network interfaces)
#   -p 5001  (port to listen on)
#   --env-manager=local  (use local environment, not conda)
CMD ["mlflow", "models", "serve", \
     "-m", "___", \
     "-h", "___", \
     "-p", "___", \
     "___"]

# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies needed for psycopg2 (Postgres) and other libs
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
# We use .dockerignore to skip datasets and bulky files
COPY . .

# Expose the port the app runs on
EXPOSE 8080

# Define environment variables (These should ideally be set in GCP Cloud Run)
ENV PORT=8080
ENV DATABASE_URL="postgresql://user:password@host:port/dbname"
ENV OPENAI_API_KEY="your_key"

# Command to run the application using uvicorn
# We use market_engine.main:app because of your package structure
CMD ["uvicorn", "market_engine.main:app", "--host", "0.0.0.0", "--port", "8080"]

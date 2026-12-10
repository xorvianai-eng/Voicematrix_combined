FROM python:3.11-slim

WORKDIR /app

# Install system dependencies, especially ffmpeg for librosa
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the backend code
COPY . .

# Hugging Face Spaces expects the app to be on port 7860
ENV PORT=7860
EXPOSE 7860

# Command to run the FastAPI app
CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT}"]
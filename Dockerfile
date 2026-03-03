FROM python:3.14-slim

# Install system dependencies for HEIC and Fonts
RUN apt-get update && apt-get install -y \
    libheif-dev \
    libde265-dev \
    fonts-liberation \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest
COPY app/ .

# Gradio default port
EXPOSE 7860

# Run the app
CMD ["python", "main.py"]

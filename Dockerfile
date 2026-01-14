# Build Stage for Frontend
FROM node:20 as frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Final Stage for Backend + Serving Frontend
FROM python:3.9-slim

# Install system dependencies
# ffmpeg is critical for Audio processing
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install CPU-only Torch first to save massive space (essential for AWS Free Tier)
RUN pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Copy Backend Requirements
COPY backend/requirements.txt .

# Install remaining Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy Backend Code
COPY backend/ .

# Copy Frontend Build Result to 'static/dist' folder in backend
# main.py checks 'static/dist' or 'static'
COPY --from=frontend-build /app/frontend/dist /app/static/dist

# Create necessary directories
RUN mkdir -p uploads outputs

# Expose port
EXPOSE 8000

# Command to run
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

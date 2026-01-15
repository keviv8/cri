# Base image
FROM python:3.9-slim

# Set working directory inside the container
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code
COPY . .

# Expose the FastAPI port
EXPOSE 8001

# Launch the app using correct module path
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
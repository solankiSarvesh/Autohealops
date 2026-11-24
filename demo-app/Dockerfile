FROM python:3.12-slim

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ .

EXPOSE 8000

# Hardcoded port 8000 in CMD. We will break this in failure scenarios.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

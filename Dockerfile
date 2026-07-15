FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy configuration files
COPY config.py .
COPY app.py .

# Copy application packages
COPY core/ ./core/
COPY api/ ./api/
COPY services/ ./services/
COPY utils/ ./utils/

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "app.py"]

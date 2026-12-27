
# 1. Use an official Python image
FROM python:3.12-slim

# 2. Set the working directory
WORKDIR /app

# 3. Copy dependency list
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application files
COPY . .

# 6. Document the application port
EXPOSE 5000

# 7. Start the Flask application
CMD ["python", "app.py"]

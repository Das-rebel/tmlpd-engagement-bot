FROM python:3.12-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY tmlpd_bot.py .

# Make the script executable
RUN chmod +x tmlpd_bot.py

# Set Python to use unbuffered output
ENV PYTHONUNBUFFERED=1

# Run the bot
CMD ["python", "tmlpd_bot.py"]

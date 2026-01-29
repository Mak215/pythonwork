# Use the official Python 3.13 image
FROM python:3.13-slim

# Set environment variables to prevent Python from writing .pyc files and to ensure stdout/stderr is unbuffered
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set the working directory in the container
WORKDIR /app

# Copy requirements file and install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the scraper script into the container
COPY scraper.py /app/

# Define the command to run the scraper
CMD ["python", "scraper.py"]
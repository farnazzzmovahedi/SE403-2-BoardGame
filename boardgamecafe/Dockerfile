# Use official Python base image
FROM python:3.13-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set working directory
WORKDIR /app

# Install system dependencies (if needed)
RUN apt-get update && apt-get install -y netcat-openbsd gcc

# Install Python dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy project code
COPY . /app/

# # Collect static files (if using)
# RUN python manage.py collectstatic --noinput

# Run the app (you may override this in docker-compose for worker, beat, etc)
CMD ["gunicorn", "boardgamecafe.wsgi:application", "--bind", "0.0.0.0:8000"]

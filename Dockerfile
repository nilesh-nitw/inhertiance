# Use Python 3.9 base image
FROM python:3.9

# Set working directory
WORKDIR /app

# Copy all project files into the container
COPY . .

# Ensure cryptography is installed (for signature verification)
RUN pip install --no-cache-dir -r requirements.txt cryptography

# Copy public key for KMS signature verification
# Make sure public_key.pem is in your project folder
COPY public_key.pem /app/public_key.pem

# Expose port 8080 and run the app with gunicorn
CMD ["gunicorn", "-b", ":8080", "app:app"]


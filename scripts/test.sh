set -e

echo "Running tests..."

# Activate virtual environment
source venv/bin/activate

# Run tests with coverage
python -m pytest test_app.py -v \
    --cov=app \
    --cov-report=xml \
    --cov-report=html \
    --cov-report=term \
    --junitxml=test-results.xml

echo "Tests completed!"

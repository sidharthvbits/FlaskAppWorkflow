set -e

echo "Starting build process..."

# Get version
VERSION=${BUILD_VERSION:-"0.0.0"}
BUILD_NUM=${BUILD_NUMBER:-"0"}

echo "Version: $VERSION"
echo "Build Number: $BUILD_NUM"

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Run tests
python -m pytest test_app.py -v

# Build package
python setup.py sdist bdist_wheel

echo "Build completed successfully!"

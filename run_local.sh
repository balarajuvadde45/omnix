#!/bin/bash
# Linux/Mac script to run Omnix Agent locally
# Usage: ./run_local.sh

set -e

echo "============================================"
echo "  Omnix Agent - Local Development Server"
echo "============================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.9+ from https://www.python.org"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d venv ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements-dev.txt

# Start the server
echo
echo "============================================"
echo "  Starting Omnix Agent..."
echo "  Server: http://127.0.0.1:8000"
echo "  Docs:   http://127.0.0.1:8000/docs"
echo "============================================"
echo

python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

echo
echo "Server stopped."

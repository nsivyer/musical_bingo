#!/bin/bash

# Musical Bingo Runner - Sets up environment and runs the app

set -e

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    
    echo "📚 Installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Run the musical bingo generator with all passed arguments
python musical_bingo.py "$@"

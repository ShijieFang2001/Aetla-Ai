#!/bin/bash
# Script to run the DF-Tactical Hub application

echo "Starting DF-Tactical Hub Application..."

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Initialize the database
echo "Initializing database..."
cd database
python init_db.py
cd ..

# Start the application
echo "Starting Flask application..."
cd main
python app.py
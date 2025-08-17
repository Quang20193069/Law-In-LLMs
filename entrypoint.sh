#!/bin/bash

# Exit on any error
set -e

echo "Starting crawl4ai application..."

# Wait for MongoDB to be ready
echo "Waiting for MongoDB to be ready..."
until python -c "
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
try:
    client = MongoClient('mongodb://admin:password123@mongodb:27017/', serverSelectionTimeoutMS=2000)
    client.admin.command('ping')
    print('MongoDB is ready!')
    sys.exit(0)
except ConnectionFailure:
    print('MongoDB is not ready yet...')
    sys.exit(1)
"; do
    echo "MongoDB is unavailable - sleeping"
    sleep 2
done

# Test MongoDB connection
echo "Testing MongoDB connection..."
python -c "
from mongodb.mongodb import connection
from core.config import settings
try:
    db = connection.get_database()
    print(f'Successfully connected to MongoDB database: {settings.MONGO_DATABASE_NAME}')
except Exception as e:
    print(f'Failed to connect to MongoDB: {e}')
    exit(1)
"

# Execute the command passed to the container
echo "Executing command: $@"
exec "$@"

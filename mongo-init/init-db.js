// MongoDB initialization script
// This script runs when the MongoDB container starts for the first time

// Switch to the law-crawling database
db = db.getSiblingDB('law-crawling');

// Create the lawsQA_items collection with some basic indexes
db.createCollection('lawsQA_items');

// Create indexes for better query performance
db.lawsQA_items.createIndex({ "category": 1 });
db.lawsQA_items.createIndex({ "link": 1 }, { unique: true });
db.lawsQA_items.createIndex({ "page": 1 });
db.lawsQA_items.createIndex({ "question": "text", "answers": "text" });

print("Database 'law-crawling' initialized with collection 'lawsQA_items' and indexes");

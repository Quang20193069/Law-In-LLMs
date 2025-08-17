# Crawl4AI Legal Data Harvester

A high-performance, asynchronous web crawler specifically designed for extracting legal Q&A content from Vietnamese legal databases. This system combines the power of **Crawl4AI** with **MongoDB** to create a comprehensive legal data collection pipeline optimized for LLM training and legal research applications.

## 🚀 Features

### Core Capabilities
- **High-Performance Crawling**: Asynchronous web crawling with configurable concurrency limits
- **Legal Content Focus**: Specialized parsers for Vietnamese legal Q&A websites (thuvienphapluat.vn)
- **MongoDB Integration**: Persistent storage with optimized indexing for legal content
- **Docker Support**: Fully containerized deployment with Docker Compose
- **Rate Limiting**: Built-in rate limiting to respect target websites
- **Error Handling**: Robust error handling and retry mechanisms
- **Performance Monitoring**: Built-in performance tracking and logging

### Technical Highlights
- **Async/Await Architecture**: Leverages Python's asyncio for maximum performance
- **Concurrent Processing**: Processes multiple pages and detail links simultaneously
- **Memory Efficient**: Batch processing for large datasets
- **Browser Automation**: Uses Playwright through Crawl4AI for JavaScript-heavy sites
- **Data Deduplication**: Automatic removal of duplicate content
- **Configurable Settings**: Environment-based configuration system

## 🏗️ Architecture

```
crawl4ai-test/
├── core/                   # Core configuration and utilities
│   ├── config.py          # Application settings and MongoDB config
│   └── logger_utils.py    # Structured logging setup
├── crawling/              # Main crawling logic
│   ├── crawler.py         # Primary crawler implementation
│   └── test.py           # Testing utilities
├── mongodb/               # Database layer
│   ├── mongodb.py         # MongoDB connection and operations
│   └── testConnect.py     # Connection testing
├── mongo-init/            # Database initialization
│   └── init-db.js        # MongoDB setup script
├── docker-compose.yml     # Container orchestration
├── Dockerfile            # Application container definition
├── entrypoint.sh         # Container startup script
└── requirements.txt      # Python dependencies
```

## 🛠️ Technology Stack

- **Python 3.11**: Core runtime environment
- **Crawl4AI**: Advanced web crawling framework with JavaScript support
- **MongoDB 7.0**: Document database for storing legal Q&A data
- **Playwright**: Browser automation for dynamic content
- **BeautifulSoup4**: HTML parsing and content extraction
- **PyMongo**: MongoDB driver for Python
- **Pydantic**: Settings management and data validation
- **Structlog**: Structured logging
- **Docker**: Containerization and deployment

## 📦 Installation

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for local development)
- 4GB+ RAM recommended for browser automation

### Quick Start with Docker

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd crawl4ai-test
   ```

2. **Start the application**:
   ```bash
   docker-compose up -d
   ```

3. **Monitor the crawling process**:
   ```bash
   docker-compose logs -f crawl4ai-app
   ```

4. **Access MongoDB**:
   ```bash
   # Connect to MongoDB
   docker exec -it crawl4ai-mongodb mongosh -u admin -p password123
   
   # Switch to the law database
   use law-crawling
   
   # View collected data
   db.lawsQA_items.find().limit(5)
   ```

### Local Development Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start MongoDB locally**:
   ```bash
   docker run -d -p 27017:27017 --name mongodb mongo:7.0
   ```

3. **Configure environment**:
   ```bash
   # Update core/config.py for localhost
   # The application will auto-detect local development
   ```

4. **Run the crawler**:
   ```bash
   python -m crawling.crawler --pages 5
   ```

## 🚀 Usage

### Basic Crawling
```bash
# Crawl 10 pages per category (default)
python -m crawling.crawler

# Crawl specific number of pages
python -m crawling.crawler --pages 20

# Performance testing
python test_performance.py
```

### Docker Commands
```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f crawl4ai-app

# Restart crawler with different parameters
docker-compose run crawl4ai-app python -m crawling.crawler --pages 15

# Stop services
docker-compose down

# Full cleanup (including data)
docker-compose down -v
```

### Configuration

The application uses environment-based configuration through `core/config.py`:

```python
# MongoDB Configuration
MONGO_DATABASE_HOST = "mongodb://mongodb:27017/"  # Docker
MONGO_DATABASE_NAME = "law-crawling"

# For local development
settings.patch_localhost()  # Updates to localhost
```

## 📊 Data Structure

Each crawled item is stored in MongoDB with the following structure:

```json
{
  "_id": "ObjectId",
  "question": "Legal question text",
  "answers": ["Array of answer texts"],
  "link": "https://source-url.com",
  "category": "https://category-url.com",
  "page": 1
}
```

### MongoDB Collections
- **lawsQA_items**: Main collection for legal Q&A data
- **Indexes**: Optimized for category, link (unique), page, and text search

## ⚡ Performance Features

### Optimization Strategies
- **Concurrent Processing**: Multiple categories and pages processed simultaneously
- **Rate Limiting**: Configurable request limits (default: 5 concurrent requests)
- **Browser Optimization**: Lightweight browser configuration
- **Batch Operations**: MongoDB insertions in batches of 100
- **Memory Management**: Efficient data processing to handle large datasets

### Performance Metrics
- **~80-90% faster** than sequential processing
- **5 concurrent requests** with rate limiting
- **Batch size of 100** for database operations
- **15-second timeout** per page request

## 🧪 Testing

### Performance Testing
```bash
# Quick performance test
python test_performance.py

# Test MongoDB connection
python mongodb/testConnect.py

# Test basic crawling functionality
python crawling/test.py
```

### Health Checks
```bash
# Check MongoDB health
docker-compose ps

# Test application connectivity
docker-compose exec crawl4ai-app python -c "from mongodb.mongodb import connection; print('Connected:', connection.get_database())"
```

## 🔧 Customization

### Adding New Websites
1. Update `BASE_URLS` in `crawling/crawler.py`
2. Modify parsing functions (`parse_news_cards`, `parse_answers_from_detail`)
3. Adjust CSS selectors for the target website structure

### Scaling Configuration
```python
# In crawler.py
MAX_CONCURRENT_REQUESTS = 10  # Increase for faster crawling
batch_size = 200              # Larger batch sizes for MongoDB
pages = 50                    # More pages per category
```

## 🐳 Docker Configuration

### Environment Variables
- `MONGO_DATABASE_HOST`: MongoDB connection string
- `MONGO_DATABASE_NAME`: Database name for legal data
- `PYTHONDONTWRITEBYTECODE`: Disable .pyc files
- `PYTHONUNBUFFERED`: Enable real-time logging

### Volume Mounts
- `./output:/app/output`: Output directory for local files
- `mongodb_data:/data/db`: Persistent MongoDB storage

## 📝 Logging

The application uses structured logging with different levels:
- **INFO**: General application flow and successful operations
- **ERROR**: Error conditions and exceptions
- **DEBUG**: Detailed diagnostic information

Logs include contextual information such as:
- Processing timestamps
- Item counts and performance metrics
- Database operations status
- Error details with stack traces

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes and test thoroughly
4. Submit a pull request with a clear description

## 📄 License

This project is designed for educational and research purposes in the legal technology domain.

## 🆘 Troubleshooting

### Common Issues

**MongoDB Connection Issues**:
```bash
# Check if MongoDB is running
docker-compose ps

# Restart MongoDB
docker-compose restart mongodb
```

**Browser Automation Issues**:
```bash
# Ensure sufficient memory
docker stats

# Check browser installation
docker-compose exec crawl4ai-app python -c "import playwright; print('Playwright installed')"
```

**Performance Issues**:
- Reduce `MAX_CONCURRENT_REQUESTS` in `crawler.py`
- Decrease `pages` parameter
- Monitor system resources during crawling

### Support
For issues and questions, please check the logs first:
```bash
docker-compose logs crawl4ai-app
```

# Docker Setup for Crawl4AI and MongoDB

This document explains how to run the crawl4ai application and MongoDB using Docker.

## Prerequisites

- Docker and Docker Compose installed on your system
- At least 4GB of available RAM (recommended 8GB for optimal performance)

## Quick Start

### 1. Build and Run with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Run in background (detached mode)
docker-compose up -d --build

# View logs
docker-compose logs -f crawl4ai-app
docker-compose logs -f mongodb
```

### 2. Stop the Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (this will delete MongoDB data)
docker-compose down -v
```

## Configuration

### Environment Variables

You can override the default configuration by setting environment variables:

- `MONGO_DATABASE_HOST`: MongoDB connection string (default: `mongodb://mongodb:27017/`)
- `MONGO_DATABASE_NAME`: Database name (default: `law-crawling`)

### Customizing Crawl Parameters

Edit the `docker-compose.yml` file to modify crawler parameters:

```yaml
command: ["python", "-m", "crawling.crawler", "--pages", "10"]
```

## Services

### MongoDB Service
- **Container name**: `crawl4ai-mongodb`
- **Port**: `27017` (exposed to host)
- **Data persistence**: Uses Docker volume `mongodb_data`
- **Default credentials**: 
  - Username: `admin`
  - Password: `password123`

### Crawl4AI Application
- **Container name**: `crawl4ai-crawler`
- **Dependencies**: Waits for MongoDB to be healthy
- **Browser**: Uses Chromium with Playwright
- **Output**: Saves data to MongoDB

## Monitoring and Troubleshooting

### Check Service Status
```bash
docker-compose ps
```

### View Application Logs
```bash
docker-compose logs crawl4ai-app
```

### Access MongoDB
```bash
# Connect to MongoDB container
docker exec -it crawl4ai-mongodb mongosh

# Or connect from host
mongosh mongodb://admin:password123@localhost:27017/law-crawling
```

### Restart Services
```bash
# Restart specific service
docker-compose restart crawl4ai-app

# Restart all services
docker-compose restart
```

## Development Mode

For development, you can mount your local code into the container:

```yaml
# Add this to the crawl4ai-app service in docker-compose.yml
volumes:
  - .:/app
  - ./output:/app/output
```

## Data Persistence

- MongoDB data is persisted in a Docker volume named `mongodb_data`
- The volume survives container restarts
- To completely remove data, use: `docker-compose down -v`

## Performance Tuning

### For Better Performance:
1. Allocate more memory to Docker (8GB recommended)
2. Adjust concurrent requests in `crawler.py`
3. Reduce pages per crawl for testing

### Resource Limits:
Add resource limits to services in `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 4G
    reservations:
      memory: 2G
```

## Troubleshooting Common Issues

### Issue: Container fails to start
- Check Docker logs: `docker-compose logs`
- Ensure sufficient disk space and memory
- Verify all required ports are available

### Issue: MongoDB connection failed
- Wait for MongoDB health check to pass
- Check network connectivity between services
- Verify MongoDB credentials

### Issue: Browser automation fails
- Ensure Docker has enough memory allocated
- Check if running in headless mode
- Verify Chromium installation in logs

### Issue: Slow crawling performance
- Reduce concurrent requests
- Lower the number of pages to crawl
- Allocate more CPU/memory resources

## Building Individual Images

### Build only the application image:
```bash
docker build -t crawl4ai-app .
```

### Run application with external MongoDB:
```bash
docker run --rm \
  -e MONGO_DATABASE_HOST=mongodb://your-mongo-host:27017/ \
  crawl4ai-app
```

## Security Notes

- Change MongoDB default passwords in production
- Use Docker secrets for sensitive data
- Run containers with non-root users (already configured)
- Keep Docker images updated

## Scaling

To scale the crawler application:

```bash
# Run multiple crawler instances
docker-compose up --scale crawl4ai-app=3
```

Note: Ensure your MongoDB can handle multiple concurrent connections.

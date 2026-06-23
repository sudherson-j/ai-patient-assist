# Redis Cache Setup Guide

## Overview

Redis is used as a high-speed caching layer for conversation history, search results, and user sessions. The system automatically falls back to SQLite database if Redis is unavailable.

## Installation

### macOS (using Homebrew)

```bash
brew install redis
```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get install redis-server
```

### Windows (using Chocolatey)

```bash
choco install redis-64
```

### Docker

```bash
docker run -d -p 6379:6379 redis:latest
```

## Starting Redis

### macOS

```bash
# Start Redis server
redis-server

# Or start as a service
brew services start redis
```

### Linux

```bash
# Start Redis server
redis-server

# Or start as a service
sudo systemctl start redis-server
sudo systemctl enable redis-server  # Enable at startup
```

### Windows

```bash
# Navigate to Redis directory and run
redis-server.exe
```

### Docker

```bash
docker run -d -p 6379:6379 --name redis redis:latest
```

## Verify Redis is Running

```bash
# Test connection
redis-cli ping
# Output: PONG
```

## Python Setup

1. **Install Redis Python client:**

   ```bash
   pip install redis
   ```

2. **Or install from requirements.txt:**
   ```bash
   cd /Users/sudhersonjeyakodi/Projects/python/ai-patient-assist
   pip install -r requirements.txt
   ```

## How It Works

### Caching Strategy

1. **Conversation History**
   - On first load: Fetch from database, cache in Redis (24hr TTL)
   - On subsequent loads: Fetch from Redis cache
   - On save: Update both Redis and database

2. **Search Results**
   - Cache search queries for 6 hours
   - Reduces database queries for repeated searches

3. **User Sessions**
   - Cache user data for 24 hours
   - Fast lookup without database queries

### Fallback Mechanism

If Redis is unavailable:

- System logs a warning
- All operations fall back to SQLite database
- No data loss, just slower performance

## API Endpoints

### Cache Statistics

```bash
GET /api/cache/stats
# Returns: Redis memory usage, connected clients, commands processed
```

### User Cache Info

```bash
GET /api/cache/user/{user_id}
# Returns: Number of cached messages for user
```

### Clear User Cache

```bash
POST /api/cache/clear/{user_id}
# Clears all cached messages for user
```

### Flush All Cache

```bash
POST /api/cache/flush
# ⚠️ WARNING: Clears entire Redis database
```

## Configuration

### Connection Parameters (in `patient_assist/cache.py`)

```python
RedisCache(
    host='localhost',      # Redis server hostname
    port=6379,            # Redis server port
    db=0,                 # Database number (0-15)
    password=None         # Redis password (if set)
)
```

### Modify for Remote Redis

```python
# In api.py, update:
_cache = get_redis_cache(
    host='your-redis-host.com',
    port=6379,
    password='your-password'
)
```

## Monitoring

### View Redis Memory Usage

```bash
redis-cli INFO memory
```

### View All Keys

```bash
redis-cli KEYS '*'
```

### View Specific User's Cache

```bash
redis-cli LRANGE messages:{user_id} 0 -1
```

### Clear All Cache

```bash
redis-cli FLUSHDB
```

## Performance Metrics

### Cache Hit Scenarios

- ✅ Load conversation history: ~50-100ms (from cache vs 200-500ms from database)
- ✅ Search conversations: ~10-50ms (from cache vs 100-300ms from database)

### Cache Miss (First Load)

- ⏱️ Slower first load from database
- 📦 Cached for subsequent requests

## Troubleshooting

### "Redis connection failed"

```
⚠️ Redis cache connected
```

- Redis is offline but system works via database
- Start Redis server: `redis-server`

### "Connection refused" (port 6379)

- Redis not running
- Check with: `redis-cli ping`

### Out of Memory

```bash
# Check memory usage
redis-cli INFO memory

# Increase memory limit in Redis config
# Or reduce TTL (time-to-live) values
```

## Best Practices

1. **Monitor Cache Size**
   - Regularly check `/api/cache/stats`
   - Clear old cache entries

2. **Set Appropriate TTLs**
   - Conversations: 24 hours
   - Search results: 6 hours
   - Sessions: 24 hours

3. **Handle Failures Gracefully**
   - System works without Redis (slower)
   - No data loss if Redis goes down
   - Can restart Redis anytime

4. **Regular Maintenance**
   - Monitor memory usage
   - Clear cache during maintenance windows
   - Backup critical data to database

## Architecture Diagram

```
Frontend (React)
    ↓ POST /api/chat
Backend API (FastAPI)
    ├→ Redis Cache (FAST - 50ms)
    │   └→ Hit: Return cached data
    │   └→ Miss: Query database
    │
    └→ SQLite Database (PERSISTENT)
        └→ Cache result in Redis
        └→ Return to frontend
```

## Summary

- **Redis**: Fast, in-memory cache (optional but recommended)
- **SQLite**: Persistent database (always required)
- **Hybrid**: Best performance with data safety
- **Fallback**: Works fine without Redis, just slower

For production, consider:

- Redis Cluster for high availability
- Sentinel for automatic failover
- Managed Redis services (AWS ElastiCache, Azure Cache)

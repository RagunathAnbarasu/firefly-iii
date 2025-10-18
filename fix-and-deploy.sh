#!/bin/bash

# Fix and Deploy Script for Firefly III Statement Upload Feature
# This script updates docker-compose.yml to mount local code and redeploys

set -e

echo "================================================"
echo "Firefly III Statement Upload - Full Deployment"
echo "================================================"
echo ""

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker compose down

# Remove the version line that's causing warnings
echo "🔧 Updating docker-compose.yml..."
sed -i '/^version:/d' docker-compose.yml

# Check if volume mounts are already added
if ! grep -q "./app:/var/www/html/app" docker-compose.yml; then
    echo "📁 Adding volume mounts for custom code..."
    
    # Create a temp file with the updated compose
    cat > docker-compose-updated.yml << 'COMPOSE_EOF'
# Firefly III Docker Compose Configuration
# This configuration includes the ML Statement Parser service

services:
  # Firefly III Application
  app:
    image: fireflyiii/core:latest
    container_name: firefly_iii_app
    restart: unless-stopped
    ports:
      - "80:8080"
    volumes:
      - firefly_iii_upload:/var/www/html/storage/upload
      - firefly_iii_export:/var/www/html/storage/export
      # Mount custom code
      - ./app:/var/www/html/app:ro
      - ./resources:/var/www/html/resources:ro
      - ./routes:/var/www/html/routes:ro
      - ./config:/var/www/html/config:ro
    env_file:
      - .env
    environment:
      - APP_ENV=local
      - APP_DEBUG=false
      - SITE_OWNER=mail@example.com
      - APP_KEY=${APP_KEY}
      - DEFAULT_LANGUAGE=en_US
      - DEFAULT_LOCALE=equal
      - TZ=America/New_York
      - TRUSTED_PROXIES=**
      - LOG_CHANNEL=stack
      - APP_LOG_LEVEL=info
      - AUDIT_LOG_LEVEL=info
      - DB_CONNECTION=mysql
      - DB_HOST=db
      - DB_PORT=3306
      - DB_DATABASE=firefly
      - DB_USERNAME=firefly
      - DB_PASSWORD=${DB_PASSWORD:-firefly_password}
      - CACHE_DRIVER=redis
      - SESSION_DRIVER=redis
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - REDIS_DB=0
      - REDIS_CACHE_DB=1
      - MAIL_MAILER=log
      - ML_SERVICE_URL=http://ml_service:5000
    depends_on:
      - db
      - redis
      - ml_service
    networks:
      - firefly_iii

  # MariaDB Database
  db:
    image: mariadb:10.11
    container_name: firefly_iii_db
    restart: unless-stopped
    environment:
      - MYSQL_RANDOM_ROOT_PASSWORD=yes
      - MYSQL_USER=firefly
      - MYSQL_PASSWORD=${DB_PASSWORD:-firefly_password}
      - MYSQL_DATABASE=firefly
    volumes:
      - firefly_iii_db:/var/lib/mysql
    networks:
      - firefly_iii

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: firefly_iii_redis
    restart: unless-stopped
    command: redis-server --requirepass ${REDIS_PASSWORD:-redis_password}
    volumes:
      - firefly_iii_redis:/data
    networks:
      - firefly_iii

  # ML Statement Parser Service (Python)
  ml_service:
    build:
      context: ./MLService
      dockerfile: Dockerfile
    container_name: firefly_iii_ml
    restart: unless-stopped
    environment:
      - ML_SERVICE_HOST=0.0.0.0
      - ML_SERVICE_PORT=5000
      - ML_SERVICE_DEBUG=false
      - PYTHONUNBUFFERED=1
    volumes:
      - ml_service_data:/app/data
      - ml_service_models:/app/models
    ports:
      - "5000:5000"
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:5000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s
    networks:
      - firefly_iii

  # Cron Jobs
  cron:
    image: fireflyiii/core:latest
    container_name: firefly_iii_cron
    restart: unless-stopped
    command: ["/usr/local/bin/entrypoint.sh", "cron"]
    env_file:
      - .env
    environment:
      - APP_ENV=local
      - APP_KEY=${APP_KEY}
      - DB_CONNECTION=mysql
      - DB_HOST=db
      - DB_PORT=3306
      - DB_DATABASE=firefly
      - DB_USERNAME=firefly
      - DB_PASSWORD=${DB_PASSWORD:-firefly_password}
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      - db
      - redis
    networks:
      - firefly_iii

networks:
  firefly_iii:
    name: firefly_iii_network
    driver: bridge

volumes:
  firefly_iii_upload:
    name: firefly_iii_upload
  firefly_iii_export:
    name: firefly_iii_export
  firefly_iii_db:
    name: firefly_iii_db
  firefly_iii_redis:
    name: firefly_iii_redis
  ml_service_data:
    name: firefly_iii_ml_data
  ml_service_models:
    name: firefly_iii_ml_models
COMPOSE_EOF

    # Backup old compose file
    cp docker-compose.yml docker-compose.yml.backup
    mv docker-compose-updated.yml docker-compose.yml
    echo "✅ docker-compose.yml updated (backup saved as docker-compose.yml.backup)"
else
    echo "✅ Volume mounts already configured"
fi

# Start containers
echo ""
echo "🚀 Starting containers..."
docker compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 15

echo ""
echo "🧹 Clearing Laravel caches..."
docker exec firefly_iii_app php artisan route:clear
docker exec firefly_iii_app php artisan config:clear
docker exec firefly_iii_app php artisan cache:clear
docker exec firefly_iii_app php artisan view:clear

echo ""
echo "🔄 Caching for performance..."
docker exec firefly_iii_app php artisan config:cache
docker exec firefly_iii_app php artisan route:cache || echo "⚠️  Route caching failed (expected if there are route errors)"
docker exec firefly_iii_app php artisan view:cache

echo ""
echo "🏥 Checking service health..."
echo ""
echo "  ML Service:"
curl -s http://localhost:5000/health | python3 -m json.tool || echo "    ⚠️  ML Service not responding"

echo ""
echo "  Firefly III App:"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/)
if [ "$HTTP_CODE" -eq "302" ] || [ "$HTTP_CODE" -eq "200" ]; then
    echo "    ✅ HTTP $HTTP_CODE - Application is running"
else
    echo "    ⚠️  HTTP $HTTP_CODE - Check logs"
fi

echo ""
echo "✅ Deployment complete!"
echo ""
echo "================================================"
echo "Access your application:"
echo "  - Firefly III: http://localhost"
echo "  - ML Service: http://localhost:5000"
echo "  - ML API Docs: http://localhost:5000/docs"
echo ""
echo "Statement Upload Feature:"
echo "  - After logging in, navigate to:"
echo "    http://localhost/import/statements"
echo ""
echo "Useful commands:"
echo "  - View logs: docker compose logs -f app"
echo "  - Check routes: docker exec firefly_iii_app php artisan route:list | grep statement"
echo "  - Restart: docker compose restart app"
echo "================================================"

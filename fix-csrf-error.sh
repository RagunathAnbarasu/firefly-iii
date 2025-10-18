#!/bin/bash

# Fix 419 CSRF Error Script
# This script addresses session and CSRF token issues

echo "🔧 Fixing 419 CSRF Token Error..."
echo ""

# Restart containers to pick up new .env settings
echo "1. Restarting containers..."
docker compose restart app redis

echo ""
echo "2. Waiting for services to be ready..."
sleep 10

# Clear all caches
echo "3. Clearing all caches..."
docker exec firefly_iii_app php artisan config:clear
docker exec firefly_iii_app php artisan cache:clear
docker exec firefly_iii_app php artisan route:clear
docker exec firefly_iii_app php artisan view:clear

# Recache configuration
echo "4. Caching configuration..."
docker exec firefly_iii_app php artisan config:cache

# Clear Redis cache
echo "5. Flushing Redis cache..."
docker exec firefly_iii_redis redis-cli -a redis_password FLUSHALL

echo ""
echo "✅ Fix applied!"
echo ""
echo "Next steps:"
echo "1. Clear your browser cache and cookies for localhost"
echo "2. Close all browser tabs for localhost"
echo "3. Open a new incognito/private window"
echo "4. Navigate to http://localhost"
echo "5. Try registering again"
echo ""
echo "If the issue persists:"
echo "- Make sure you're using http://localhost (not 127.0.0.1)"
echo "- Try a different browser"
echo "- Check docker logs: docker logs firefly_iii_app"

#!/bin/bash

set -e

echo "================================================"
echo "Firefly III Statement Upload Feature Deployment"
echo "================================================"
echo ""

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

echo "📝 Creating .env file from template..."
if [ ! -f .env ]; then
    cp .env.docker.example .env
    echo "✅ Created .env file from template"
fi

echo "🔧 Generating application key..."
# Generate a valid base64 encoded 32-byte key
GENERATED_KEY="base64:$(openssl rand -base64 32)"
sed -i "s|APP_KEY=|APP_KEY=$GENERATED_KEY|g" .env
echo "✅ Generated APP_KEY"

# Set default passwords if not already set
if grep -q "DB_PASSWORD=$" .env; then
    DB_PASS=$(openssl rand -base64 16)
    sed -i "s|DB_PASSWORD=|DB_PASSWORD=$DB_PASS|g" .env
    sed -i "s|MYSQL_PASSWORD=|MYSQL_PASSWORD=$DB_PASS|g" .env
    echo "✅ Generated DB_PASSWORD"
fi

if grep -q "REDIS_PASSWORD=$" .env; then
    REDIS_PASS=$(openssl rand -base64 16)
    sed -i "s|REDIS_PASSWORD=|REDIS_PASSWORD=$REDIS_PASS|g" .env
    echo "✅ Generated REDIS_PASSWORD"
fi

echo ""
echo "🐳 Building and starting Docker containers..."
docker compose up -d --build

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

echo ""
echo "🔄 Running database migrations..."
docker compose exec -T app php artisan migrate --force

echo ""
echo "🔑 Installing Laravel Passport..."
docker compose exec -T app php artisan passport:install --force

echo ""
echo "🧹 Clearing caches..."
docker compose exec -T app php artisan cache:clear
docker compose exec -T app php artisan config:clear
docker compose exec -T app php artisan route:clear
docker compose exec -T app php artisan view:clear

echo ""
echo "🔄 Optimizing application..."
docker compose exec -T app php artisan config:cache
docker compose exec -T app php artisan route:cache
docker compose exec -T app php artisan view:cache

echo ""
echo "🏥 Checking service health..."
echo "Checking ML Service..."
curl -f http://localhost:5000/health || echo "⚠️  ML Service not ready yet"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "================================================"
echo "Access your application:"
echo "  - Firefly III: http://localhost"
echo "  - ML Service: http://localhost:5000"
echo "  - ML Service Docs: http://localhost:5000/docs"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Open http://localhost in your browser"
echo "2. Register a new user account"
echo "3. Create an asset account"
echo "4. Navigate to Transactions → Import Statements"
echo "5. Upload a PDF bank statement"
echo ""
echo "For more details, see:"
echo "  - README_STATEMENTS.md"
echo "  - IMPLEMENTATION_SUMMARY.md"
echo "================================================"

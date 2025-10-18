# Firefly III Statement Upload - Quick Reference

## 🚀 Deployment

```bash
# One-command deployment
./deploy.sh

# Or manually:
cp .env.docker.example .env
docker-compose up -d
docker-compose exec app php artisan migrate --seed
```

## 📍 URLs

- **Firefly III**: http://localhost
- **ML Service API Docs**: http://localhost:5000/docs
- **Statement Upload**: http://localhost/import/statements

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f
docker-compose logs -f ml_service

# Restart services
docker-compose restart

# Check service status
docker-compose ps

# Execute commands in containers
docker-compose exec app php artisan tinker
docker-compose exec ml_service python
```

## 🔧 Common Tasks

### Generate Application Key
```bash
docker-compose exec app php artisan key:generate
```

### Run Migrations
```bash
docker-compose exec app php artisan migrate
```

### Clear Caches
```bash
docker-compose exec app php artisan cache:clear
docker-compose exec app php artisan config:clear
```

### Create Admin User
```bash
docker-compose exec app php artisan firefly-iii:create-user
```

### Train ML Model
```bash
# Export transactions from Firefly III
# Then train the model:
curl -X POST http://localhost:5000/train \
  -F "transactions_file=@transactions.csv"
```

### Sync Categories
```bash
curl -X POST http://localhost:5000/sync-categories \
  -H "Content-Type: application/json" \
  -d '{"categories": ["Groceries", "Dining", "Transport"]}'
```

## 📂 Key Files

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Service orchestration |
| `.env` | Environment configuration |
| `MLService/main.py` | ML service entry point |
| `app/Http/Controllers/Import/Statement/` | Laravel controllers |
| `resources/views/import/statements/` | Frontend views |
| `routes/web.php` | Route definitions |

## 🔍 Troubleshooting

### ML Service Not Available
```bash
docker-compose restart ml_service
docker-compose logs ml_service
```

### Database Connection Failed
```bash
docker-compose restart db
docker-compose exec app php artisan db:show
```

### Permissions Issues
```bash
docker-compose exec app chmod -R 775 storage bootstrap/cache
docker-compose exec app chown -R www-data:www-data storage bootstrap/cache
```

### Reset Everything
```bash
docker-compose down -v
rm -rf storage/logs/*
./deploy.sh
```

## 📊 Service Ports

| Service | Port | Description |
|---------|------|-------------|
| Firefly III | 80 | Web interface |
| ML Service | 5000 | Python API |
| Database | 3306 | MariaDB (internal) |
| Redis | 6379 | Cache (internal) |

## 🔐 Default Credentials

Set in `.env`:
- `DB_PASSWORD`: Database password
- `REDIS_PASSWORD`: Redis password
- First user: Created via web interface

## 📝 Usage Flow

1. **Upload** → Navigate to Import Statements
2. **Select** → Choose account type (checking/savings/credit card)
3. **Upload** → Select PDF statement file
4. **Review** → Check parsed transactions and categories
5. **Select** → Choose destination Firefly III account
6. **Import** → Confirm and import transactions

## 🎯 Tips

- Train ML model with your historical data for better accuracy
- Review confidence scores (>80% = reliable)
- Use text-based PDFs, not scanned images
- Maximum file size: 10MB
- Sync categories regularly for best results

## 📚 Documentation

- `DESIGN_DOC.md` - Architecture details
- `DEVELOPER_GUIDE.md` - Development setup
- `USER_GUIDE.md` - End-user instructions
- `README_STATEMENTS.md` - Feature documentation
- `IMPLEMENTATION_SUMMARY.md` - Complete overview

## 🆘 Support

- Issues: https://github.com/firefly-iii/firefly-iii/issues
- Docs: https://docs.firefly-iii.org/
- Community: https://gitter.im/firefly-iii/firefly-iii

---

**Quick Start**: `./deploy.sh` → Visit http://localhost → Import Statements 🚀

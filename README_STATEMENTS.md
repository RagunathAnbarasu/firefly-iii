# Statement Upload Feature - Firefly III

## Overview

The **Statement Upload** feature allows you to automatically import bank and credit card transactions from PDF statements. It uses a Python-based microservice with machine learning to:

1. **Parse PDF statements** - Extract transaction data from PDF files
2. **Classify transactions** - Automatically categorize transactions using ML
3. **Suggest categories** - Predict categories based on transaction descriptions
4. **Create new categories** - Automatically add new categories as needed

## Architecture

```
┌──────────────┐      ┌──────────────┐      ┌─────────────────┐
│   Browser    │─────▶│  Firefly III │─────▶│   ML Service    │
│   (Upload)   │      │   (Laravel)  │      │    (Python)     │
└──────────────┘      └──────────────┘      └─────────────────┘
                             │                        │
                             ▼                        ▼
                      ┌─────────────┐         ┌──────────────┐
                      │   MariaDB   │         │  PDF Parser  │
                      │  Database   │         │ + Classifier │
                      └─────────────┘         └──────────────┘
```

## Features

- **PDF Parsing**: Extracts transactions, dates, amounts, and balances
- **ML Classification**: Predicts transaction categories with confidence scores
- **Category Management**: Syncs with existing Firefly III categories
- **Transaction Confirmation**: Review and edit before importing
- **Multi-Account Support**: Works with checking, savings, and credit card statements
- **New Category Detection**: Identifies and creates new categories automatically

## Installation

### Prerequisites

- Docker and Docker Compose
- Firefly III installation (see main README)
- PDF statements from your bank

### Quick Start

1. **Clone or navigate to Firefly III directory**

```bash
cd firefly-iii
```

2. **Copy environment file**

```bash
cp .env.docker.example .env
```

3. **Edit `.env` and set required values**

```env
APP_KEY=base64:YOUR_APP_KEY_HERE
DB_PASSWORD=your_secure_password
REDIS_PASSWORD=your_redis_password
ML_SERVICE_URL=http://ml_service:5000
```

4. **Start services with Docker Compose**

```bash
docker-compose up -d
```

5. **Wait for services to initialize**

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f app
docker-compose logs -f ml_service
```

6. **Run initial migrations**

```bash
docker-compose exec app php artisan migrate --seed
docker-compose exec app php artisan key:generate
docker-compose exec app php artisan firefly-iii:laravel-passport-keys
```

7. **Access Firefly III**

Open your browser and navigate to: `http://localhost`

## Usage

### Uploading a Statement

1. **Navigate to Statement Import**
   - Click **Transactions** in the menu
   - Select **Import Statements** (or go to `/import/statements`)

2. **Select Account Type**
   - Choose between:
     - Checking Account
     - Savings Account
     - Credit Card

3. **Upload PDF Statement**
   - Click **Choose File**
   - Select your PDF statement
   - Click **Upload and Parse**

4. **Processing**
   - The ML service will:
     - Parse the PDF
     - Extract all transactions
     - Classify each transaction
     - Identify new categories

5. **Review Transactions**
   - You'll see a confirmation page with:
     - Transaction list
     - Predicted categories
     - Confidence scores
     - New categories to be created

6. **Select Destination Account**
   - Choose which Firefly III account to import into

7. **Select Transactions**
   - Check/uncheck transactions to import
   - Use **Select All** / **Deselect All** buttons

8. **Import**
   - Click **Import Selected Transactions**
   - Transactions are created in Firefly III

### Confidence Scores

The ML classifier provides confidence scores for each prediction:

- **Green (>80%)**: High confidence - category is likely correct
- **Yellow (60-80%)**: Medium confidence - review recommended
- **Red (<60%)**: Low confidence - manual review suggested

### Training the Classifier

To improve accuracy, you can train the ML model with your existing transactions:

1. **Export your transactions**
   - Go to **Export Data**
   - Download CSV file

2. **Prepare training data**
   - CSV should have columns: `description`, `amount`, `category`
   - Ensure categories are correctly assigned

3. **Train the model**

```bash
# Copy CSV to ML service container
docker cp training_data.csv firefly_iii_ml:/app/training_data.csv

# Train the model via API
curl -X POST http://localhost:5000/train \
  -F "transactions_file=@training_data.csv"
```

4. **Check accuracy**
   - Training endpoint returns accuracy metrics
   - Model is automatically saved and used for future predictions

## API Reference

The ML service exposes a REST API at `http://ml_service:5000`:

### Endpoints

**GET /** - Service information

**GET /health** - Health check

**POST /parse-statement** - Parse PDF statement
- **Body**: `multipart/form-data`
  - `file`: PDF file
  - `account_type`: "checking", "savings", or "credit_card"
- **Returns**: Parsed transactions with predictions

**POST /sync-categories** - Sync categories from Firefly III
- **Body**: `{"categories": ["Category1", "Category2", ...]}`

**POST /train** - Train classifier
- **Body**: `multipart/form-data`
  - `transactions_file`: CSV with columns: description, amount, category

**GET /categories** - Get known categories

**GET /stats** - Service statistics

### API Documentation

Full interactive API docs available at: `http://localhost:5000/docs`

## Troubleshooting

### ML Service Not Available

**Symptom**: Warning message "ML service unavailable"

**Solutions**:
1. Check ML service is running:
   ```bash
   docker-compose ps ml_service
   ```

2. View ML service logs:
   ```bash
   docker-compose logs ml_service
   ```

3. Restart ML service:
   ```bash
   docker-compose restart ml_service
   ```

### PDF Parsing Errors

**Symptom**: "Failed to parse PDF" or no transactions found

**Common Issues**:
1. **Scanned PDFs**: ML service requires text-based PDFs, not scanned images
2. **Non-standard Format**: Some banks use custom formats
3. **Encrypted PDFs**: Password-protected PDFs are not supported

**Solutions**:
- Ensure PDF has selectable text
- Try a different statement period
- Contact bank for text-based statements

### Low Classification Accuracy

**Symptom**: Many incorrect category predictions

**Solutions**:
1. **Train the model** with your transaction history
2. **Sync categories** to ensure ML service knows your categories
3. **Manual override**: Edit categories in confirmation page

### Import Fails

**Symptom**: Transactions don't import, error message shown

**Debugging**:
1. Check Laravel logs:
   ```bash
   docker-compose logs app
   ```

2. Verify account selection:
   - Ensure you selected a valid account

3. Check database connection:
   ```bash
   docker-compose exec app php artisan db:show
   ```

## Configuration

### Environment Variables

**Laravel (.env)**:
```env
ML_SERVICE_URL=http://ml_service:5000
ML_SERVICE_TIMEOUT=60
ML_SERVICE_ENABLED=true
```

**ML Service**:
```env
ML_SERVICE_HOST=0.0.0.0
ML_SERVICE_PORT=5000
ML_SERVICE_DEBUG=false
```

### Firefly III Configuration

Add to `config/firefly.php`:

```php
'ml_service_url' => env('ML_SERVICE_URL', 'http://ml_service:5000'),
'ml_service_timeout' => env('ML_SERVICE_TIMEOUT', 60),
'ml_service_enabled' => env('ML_SERVICE_ENABLED', true),
```

## Technical Details

### ML Model

- **Algorithm**: Naive Bayes classifier
- **Features**: TF-IDF vectorization of transaction descriptions
- **Training**: Supervised learning with labeled transaction data
- **Accuracy**: Typically 75-90% with sufficient training data

### PDF Parser

- **Library**: pdfplumber
- **Extraction**: Text-based parsing using regex patterns
- **Formats Supported**: Most standard bank statement formats
- **Limitations**: 
  - Text-based PDFs only (no OCR)
  - Standard layouts preferred

### Security

- **File Upload**: Validated file types and sizes
- **Temporary Storage**: Files deleted after processing
- **Internal Network**: ML service only accessible within Docker network
- **Authentication**: Inherits Firefly III authentication

## Development

### Running Tests

```bash
# Laravel tests
docker-compose exec app php artisan test

# ML Service tests
docker-compose exec ml_service pytest
```

### Adding Support for New Banks

To add support for a new bank format:

1. Add parsing patterns to `MLService/parser.py`
2. Update regex patterns for date/amount extraction
3. Test with sample statements
4. Submit pull request with examples

### Extending Classification

To add custom classification logic:

1. Edit `MLService/classifier.py`
2. Add new features or algorithms
3. Retrain model with updated code
4. Update API if needed

## Roadmap

Future enhancements planned:

- [ ] OCR support for scanned PDFs
- [ ] Multi-language support
- [ ] Additional ML algorithms (SVM, Neural Networks)
- [ ] Automatic duplicate detection
- [ ] Rule suggestion based on patterns
- [ ] Bank-specific parsers (Chase, Wells Fargo, etc.)
- [ ] QIF/OFX format support

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit pull request with description

## Support

- **Documentation**: https://docs.firefly-iii.org/
- **Issues**: https://github.com/firefly-iii/firefly-iii/issues
- **Community**: https://gitter.im/firefly-iii/firefly-iii

## License

This feature is part of Firefly III and licensed under AGPL-3.0-or-later.

---

**Version**: 1.0.0  
**Last Updated**: October 2025  
**Firefly III Version**: 6.x+

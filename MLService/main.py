"""
Firefly III ML Statement Parser Service
Main application entry point for FastAPI service
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import os
import tempfile
import logging
from datetime import datetime

# Import custom modules
from parser import PDFStatementParser
from classifier import TransactionClassifier
from category_manager import CategoryManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Firefly III ML Statement Parser",
    description="PDF statement parsing and ML-based transaction classification service",
    version="1.0.0"
)

# Initialize services
parser = PDFStatementParser()
classifier = TransactionClassifier()
category_manager = CategoryManager()


# Pydantic models for request/response validation
class Transaction(BaseModel):
    """Individual transaction model"""
    date: str = Field(..., description="Transaction date in YYYY-MM-DD format")
    description: str = Field(..., description="Transaction description")
    amount: float = Field(..., description="Transaction amount")
    transaction_type: str = Field(..., description="debit or credit")
    category: Optional[str] = Field(None, description="Predicted category")
    confidence: Optional[float] = Field(None, description="Classification confidence score")
    balance: Optional[float] = Field(None, description="Account balance after transaction")


class ParsedStatement(BaseModel):
    """Complete parsed statement model"""
    filename: str
    account_number: Optional[str] = None
    statement_period: Optional[str] = None
    opening_balance: Optional[float] = None
    closing_balance: Optional[float] = None
    total_credits: float = 0.0
    total_debits: float = 0.0
    transaction_count: int
    transactions: List[Transaction]
    new_categories: List[str] = []
    parsing_errors: List[str] = []


class CategorySyncRequest(BaseModel):
    """Request model for syncing categories from Firefly III"""
    categories: List[str] = Field(..., description="List of existing Firefly III categories")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str


# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Firefly III ML Statement Parser API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/parse-statement", response_model=ParsedStatement)
async def parse_statement(
    file: UploadFile = File(..., description="PDF statement file to parse"),
    account_type: Optional[str] = "checking"
):
    """
    Parse a PDF bank statement and classify transactions using ML
    
    Args:
        file: Uploaded PDF file
        account_type: Type of account (checking, credit_card, savings)
    
    Returns:
        ParsedStatement with transactions and ML predictions
    """
    logger.info(f"Received statement upload: {file.filename}")
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
    
    # Save uploaded file temporarily
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        logger.info(f"Saved temporary file: {temp_path}")
        
        # Parse PDF
        logger.info("Starting PDF parsing...")
        parsed_data = parser.parse(temp_path, account_type)
        
        if not parsed_data or 'transactions' not in parsed_data:
            raise HTTPException(
                status_code=422,
                detail="Failed to parse PDF or no transactions found"
            )
        
        # Classify transactions using ML
        logger.info(f"Classifying {len(parsed_data['transactions'])} transactions...")
        classified_transactions = []
        new_categories = set()
        
        for txn_data in parsed_data['transactions']:
            # Predict category and transaction type
            category, confidence = classifier.predict_category(
                description=txn_data.get('description', ''),
                amount=txn_data.get('amount', 0.0)
            )
            
            # Check if category is new
            if not category_manager.category_exists(category):
                new_categories.add(category)
            
            # Determine transaction type (debit/credit)
            txn_type = txn_data.get('type', 'debit')
            if txn_data.get('amount', 0) > 0 and 'credit' in account_type:
                txn_type = 'credit'
            
            classified_transactions.append(Transaction(
                date=txn_data['date'],
                description=txn_data['description'],
                amount=abs(txn_data['amount']),
                transaction_type=txn_type,
                category=category,
                confidence=confidence,
                balance=txn_data.get('balance')
            ))
        
        # Calculate totals
        total_credits = sum(t.amount for t in classified_transactions if t.transaction_type == 'credit')
        total_debits = sum(t.amount for t in classified_transactions if t.transaction_type == 'debit')
        
        # Prepare response
        result = ParsedStatement(
            filename=file.filename,
            account_number=parsed_data.get('account_number'),
            statement_period=parsed_data.get('period'),
            opening_balance=parsed_data.get('opening_balance'),
            closing_balance=parsed_data.get('closing_balance'),
            total_credits=total_credits,
            total_debits=total_debits,
            transaction_count=len(classified_transactions),
            transactions=classified_transactions,
            new_categories=list(new_categories),
            parsing_errors=parsed_data.get('errors', [])
        )
        
        logger.info(f"Successfully processed statement with {result.transaction_count} transactions")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing statement: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
    finally:
        # Cleanup temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)
            logger.info("Cleaned up temporary file")


@app.post("/sync-categories", response_model=Dict[str, str])
async def sync_categories(request: CategorySyncRequest):
    """
    Sync existing Firefly III categories with ML classifier
    
    Args:
        request: CategorySyncRequest with list of categories
    
    Returns:
        Status message
    """
    logger.info(f"Syncing {len(request.categories)} categories")
    
    try:
        category_manager.sync_categories(request.categories)
        classifier.update_known_categories(request.categories)
        
        return {
            "status": "success",
            "message": f"Synced {len(request.categories)} categories",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error syncing categories: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync categories: {str(e)}"
        )


@app.post("/train", response_model=Dict[str, str])
async def train_model(
    transactions_file: UploadFile = File(..., description="CSV file with labeled transactions for training")
):
    """
    Train the ML classifier with labeled transaction data
    
    Args:
        transactions_file: CSV file with columns: description, amount, category
    
    Returns:
        Training status and metrics
    """
    logger.info("Starting model training")
    
    try:
        # Save uploaded file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as temp_file:
            content = await transactions_file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Train classifier
        metrics = classifier.train(temp_path)
        
        return {
            "status": "success",
            "message": "Model trained successfully",
            "accuracy": f"{metrics.get('accuracy', 0):.2%}",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Training failed: {str(e)}"
        )
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.get("/categories", response_model=List[str])
async def get_known_categories():
    """Get list of known categories"""
    return category_manager.get_all_categories()


@app.get("/stats", response_model=Dict[str, Any])
async def get_stats():
    """Get service statistics"""
    return {
        "known_categories": len(category_manager.get_all_categories()),
        "model_trained": classifier.is_trained(),
        "version": "1.0.0"
    }


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred"}
    )


# Run the application
if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("ML_SERVICE_HOST", "0.0.0.0")
    port = int(os.getenv("ML_SERVICE_PORT", 5000))
    debug = os.getenv("ML_SERVICE_DEBUG", "false").lower() == "true"
    
    logger.info(f"Starting ML Statement Parser Service on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )

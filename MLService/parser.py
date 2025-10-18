"""
PDF Statement Parser Module
Extracts transaction data from PDF bank statements
"""

import re
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import pdfplumber
from decimal import Decimal

logger = logging.getLogger(__name__)


class PDFStatementParser:
    """Parse PDF bank statements and extract transaction data"""
    
    def __init__(self):
        self.date_patterns = [
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}-\d{2}-\d{4}',  # DD-MM-YYYY
            r'\d{2}\s+[A-Za-z]{3}\s+\d{4}',  # DD MMM YYYY
        ]
        
        self.amount_pattern = r'[-+]?\$?\s*\d{1,3}(?:,\d{3})*(?:\.\d{2})?'
    
    def parse(self, pdf_path: str, account_type: str = 'checking') -> Dict[str, Any]:
        """
        Parse PDF statement and extract transactions
        
        Args:
            pdf_path: Path to PDF file
            account_type: Type of account (checking, credit_card, savings)
        
        Returns:
            Dictionary with parsed data
        """
        logger.info(f"Parsing PDF: {pdf_path}")
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Extract all text from PDF
                full_text = ""
                for page in pdf.pages:
                    full_text += page.extract_text() + "\n"
                
                # Parse statement metadata
                metadata = self._extract_metadata(full_text)
                
                # Extract transactions
                transactions = self._extract_transactions(full_text, account_type)
                
                # Calculate balances if not found
                if not metadata.get('opening_balance') and transactions:
                    metadata['opening_balance'] = self._calculate_opening_balance(
                        transactions, 
                        metadata.get('closing_balance')
                    )
                
                return {
                    'account_number': metadata.get('account_number'),
                    'period': metadata.get('period'),
                    'opening_balance': metadata.get('opening_balance'),
                    'closing_balance': metadata.get('closing_balance'),
                    'transactions': transactions,
                    'errors': metadata.get('errors', [])
                }
                
        except Exception as e:
            logger.error(f"Error parsing PDF: {str(e)}", exc_info=True)
            return {
                'transactions': [],
                'errors': [f"PDF parsing error: {str(e)}"]
            }
    
    def _extract_metadata(self, text: str) -> Dict[str, Any]:
        """Extract account metadata from statement text"""
        metadata = {'errors': []}
        
        # Extract account number
        account_patterns = [
            r'Account\s+(?:Number|No\.?)[\s:]+(\d+)',
            r'Account[\s:]+(\d{4,})',
        ]
        
        for pattern in account_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata['account_number'] = match.group(1)
                break
        
        # Extract statement period
        period_pattern = r'Statement\s+Period[\s:]+([A-Za-z]+\s+\d{1,2},?\s+\d{4}\s*-\s*[A-Za-z]+\s+\d{1,2},?\s+\d{4})'
        match = re.search(period_pattern, text, re.IGNORECASE)
        if match:
            metadata['period'] = match.group(1)
        
        # Extract opening balance
        opening_patterns = [
            r'(?:Opening|Beginning)\s+Balance[\s:]+\$?([\d,]+\.?\d*)',
            r'Previous\s+Balance[\s:]+\$?([\d,]+\.?\d*)',
        ]
        
        for pattern in opening_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata['opening_balance'] = self._parse_amount(match.group(1))
                break
        
        # Extract closing balance
        closing_patterns = [
            r'(?:Closing|Ending)\s+Balance[\s:]+\$?([\d,]+\.?\d*)',
            r'New\s+Balance[\s:]+\$?([\d,]+\.?\d*)',
        ]
        
        for pattern in closing_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata['closing_balance'] = self._parse_amount(match.group(1))
                break
        
        return metadata
    
    def _extract_transactions(self, text: str, account_type: str) -> List[Dict[str, Any]]:
        """Extract individual transactions from statement text"""
        transactions = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try to extract transaction from line
            transaction = self._parse_transaction_line(line, account_type)
            if transaction:
                transactions.append(transaction)
        
        # Sort by date
        transactions.sort(key=lambda x: x.get('date', ''))
        
        logger.info(f"Extracted {len(transactions)} transactions")
        return transactions
    
    def _parse_transaction_line(self, line: str, account_type: str) -> Optional[Dict[str, Any]]:
        """Parse a single transaction line"""
        
        # Look for date pattern
        date_str = None
        for pattern in self.date_patterns:
            match = re.search(pattern, line)
            if match:
                date_str = match.group(0)
                break
        
        if not date_str:
            return None
        
        # Normalize date to YYYY-MM-DD
        normalized_date = self._normalize_date(date_str)
        
        # Extract amounts
        amounts = re.findall(self.amount_pattern, line)
        if not amounts:
            return None
        
        # Parse amounts
        parsed_amounts = [self._parse_amount(amt) for amt in amounts]
        
        # Determine transaction amount and balance
        # Usually: [debit amount, credit amount, running balance]
        # Or: [amount, running balance]
        
        amount = 0.0
        balance = None
        
        if len(parsed_amounts) >= 2:
            # Last amount is usually the balance
            balance = parsed_amounts[-1]
            
            # Amount is typically one of the earlier values
            # If credit card, positive amounts are payments
            if account_type == 'credit_card':
                amount = -parsed_amounts[0] if parsed_amounts[0] > 0 else parsed_amounts[0]
            else:
                amount = parsed_amounts[0]
        elif len(parsed_amounts) == 1:
            amount = parsed_amounts[0]
        
        # Extract description (remove date and amounts)
        description = line
        description = re.sub(r'\d{2}/\d{2}/\d{4}', '', description)
        description = re.sub(r'\d{4}-\d{2}-\d{2}', '', description)
        description = re.sub(self.amount_pattern, '', description)
        description = ' '.join(description.split()).strip()
        
        if not description or len(description) < 3:
            return None
        
        return {
            'date': normalized_date,
            'description': description,
            'amount': amount,
            'balance': balance,
            'type': 'debit' if amount < 0 else 'credit'
        }
    
    def _normalize_date(self, date_str: str) -> str:
        """Convert various date formats to YYYY-MM-DD"""
        date_formats = [
            '%m/%d/%Y',
            '%Y-%m-%d',
            '%d-%m-%Y',
            '%d %b %Y',
            '%d %B %Y',
        ]
        
        for fmt in date_formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        # If no format matches, return as-is
        logger.warning(f"Could not parse date: {date_str}")
        return date_str
    
    def _parse_amount(self, amount_str: str) -> float:
        """Parse amount string to float"""
        # Remove currency symbols and spaces
        cleaned = re.sub(r'[$\s]', '', amount_str)
        # Remove commas
        cleaned = cleaned.replace(',', '')
        
        try:
            return float(cleaned)
        except ValueError:
            logger.warning(f"Could not parse amount: {amount_str}")
            return 0.0
    
    def _calculate_opening_balance(
        self, 
        transactions: List[Dict[str, Any]], 
        closing_balance: Optional[float]
    ) -> Optional[float]:
        """Calculate opening balance from transactions and closing balance"""
        if not closing_balance or not transactions:
            return None
        
        total_change = sum(txn.get('amount', 0) for txn in transactions)
        return closing_balance - total_change

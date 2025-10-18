"""
Transaction Classifier Module
ML-based transaction categorization
"""

import logging
import pickle
import os
from typing import Tuple, List, Optional
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

logger = logging.getLogger(__name__)


class TransactionClassifier:
    """ML classifier for transaction categorization"""
    
    def __init__(self, model_path: str = 'models/classifier.pkl'):
        self.model_path = model_path
        self.model: Optional[Pipeline] = None
        self.known_categories: List[str] = []
        
        # Default categories for initialization
        self.default_categories = [
            'Groceries',
            'Dining Out',
            'Transportation',
            'Utilities',
            'Entertainment',
            'Shopping',
            'Healthcare',
            'Insurance',
            'Housing',
            'Income',
            'Transfer',
            'Other'
        ]
        
        # Load existing model if available
        self._load_model()
        
        # If no model loaded, initialize with defaults
        if not self.is_trained():
            logger.info("No trained model found, using rule-based classification")
            self._initialize_rule_based()
    
    def is_trained(self) -> bool:
        """Check if model is trained"""
        return self.model is not None
    
    def _load_model(self):
        """Load pre-trained model from disk"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.model = data['model']
                    self.known_categories = data['categories']
                logger.info(f"Loaded model from {self.model_path}")
            except Exception as e:
                logger.error(f"Failed to load model: {str(e)}")
    
    def _save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        try:
            with open(self.model_path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'categories': self.known_categories
                }, f)
            logger.info(f"Saved model to {self.model_path}")
        except Exception as e:
            logger.error(f"Failed to save model: {str(e)}")
    
    def _initialize_rule_based(self):
        """Initialize rule-based classifier"""
        self.known_categories = self.default_categories.copy()
        
        # Simple keyword mappings
        self.category_keywords = {
            'Groceries': ['grocery', 'supermarket', 'walmart', 'target', 'whole foods', 
                         'trader joe', 'safeway', 'kroger', 'food', 'market'],
            'Dining Out': ['restaurant', 'cafe', 'coffee', 'starbucks', 'mcdonald', 
                          'burger', 'pizza', 'dining', 'bar', 'pub'],
            'Transportation': ['gas', 'fuel', 'uber', 'lyft', 'taxi', 'parking', 
                             'transit', 'metro', 'bus', 'train'],
            'Utilities': ['electric', 'water', 'gas company', 'internet', 'phone', 
                         'cable', 'utility', 'power'],
            'Entertainment': ['movie', 'theater', 'netflix', 'spotify', 'hulu', 
                            'gaming', 'concert', 'ticket'],
            'Shopping': ['amazon', 'ebay', 'shop', 'store', 'mall', 'clothing', 
                        'retail'],
            'Healthcare': ['doctor', 'hospital', 'pharmacy', 'medical', 'health', 
                          'dental', 'insurance', 'cvs', 'walgreens'],
            'Insurance': ['insurance', 'premium', 'policy'],
            'Housing': ['rent', 'mortgage', 'property', 'hoa', 'maintenance'],
            'Income': ['salary', 'payroll', 'deposit', 'payment received', 'income', 
                      'paycheck'],
            'Transfer': ['transfer', 'atm withdrawal', 'atm deposit'],
        }
    
    def predict_category(self, description: str, amount: float) -> Tuple[str, float]:
        """
        Predict transaction category
        
        Args:
            description: Transaction description
            amount: Transaction amount
        
        Returns:
            Tuple of (category, confidence)
        """
        if not description:
            return 'Other', 0.5
        
        description_lower = description.lower()
        
        # If model is trained, use it
        if self.is_trained() and hasattr(self.model, 'predict_proba'):
            try:
                prediction = self.model.predict([description])
                probabilities = self.model.predict_proba([description])[0]
                
                category = prediction[0]
                confidence = float(max(probabilities))
                
                return category, confidence
            except Exception as e:
                logger.error(f"Model prediction failed: {str(e)}")
                # Fall back to rule-based
        
        # Rule-based classification
        category, confidence = self._rule_based_classify(description_lower, amount)
        return category, confidence
    
    def _rule_based_classify(self, description: str, amount: float) -> Tuple[str, float]:
        """Rule-based classification using keywords"""
        
        # Check for income (positive amounts)
        if amount > 0:
            for keyword in self.category_keywords.get('Income', []):
                if keyword in description:
                    return 'Income', 0.9
        
        # Check each category's keywords
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in description:
                    return category, 0.85
        
        # Default category
        return 'Other', 0.5
    
    def train(self, training_data_path: str) -> dict:
        """
        Train the classifier with labeled data
        
        Args:
            training_data_path: Path to CSV file with columns: description, amount, category
        
        Returns:
            Training metrics
        """
        logger.info(f"Training model with data from {training_data_path}")
        
        try:
            # Load training data
            df = pd.read_csv(training_data_path)
            
            if 'description' not in df.columns or 'category' not in df.columns:
                raise ValueError("Training data must have 'description' and 'category' columns")
            
            # Prepare data
            X = df['description'].fillna('')
            y = df['category']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Create and train pipeline
            self.model = Pipeline([
                ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
                ('classifier', MultinomialNB(alpha=0.1))
            ])
            
            self.model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Update known categories
            self.known_categories = sorted(df['category'].unique().tolist())
            
            # Save model
            self._save_model()
            
            logger.info(f"Model trained successfully. Accuracy: {accuracy:.2%}")
            
            return {
                'accuracy': accuracy,
                'num_categories': len(self.known_categories),
                'num_samples': len(df)
            }
            
        except Exception as e:
            logger.error(f"Training failed: {str(e)}", exc_info=True)
            raise
    
    def update_known_categories(self, categories: List[str]):
        """Update list of known categories"""
        self.known_categories = categories
        logger.info(f"Updated known categories: {len(categories)} categories")
    
    def get_categories(self) -> List[str]:
        """Get list of known categories"""
        return self.known_categories.copy()

"""
Category Manager Module
Manages transaction categories and syncing with Firefly III
"""

import logging
from typing import List, Set
import json
import os

logger = logging.getLogger(__name__)


class CategoryManager:
    """Manage transaction categories"""
    
    def __init__(self, cache_file: str = 'data/categories.json'):
        self.cache_file = cache_file
        self.categories: Set[str] = set()
        self._load_categories()
    
    def _load_categories(self):
        """Load categories from cache file"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    data = json.load(f)
                    self.categories = set(data.get('categories', []))
                logger.info(f"Loaded {len(self.categories)} categories from cache")
            except Exception as e:
                logger.error(f"Failed to load categories: {str(e)}")
                self.categories = set()
    
    def _save_categories(self):
        """Save categories to cache file"""
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        
        try:
            with open(self.cache_file, 'w') as f:
                json.dump({'categories': sorted(list(self.categories))}, f, indent=2)
            logger.info(f"Saved {len(self.categories)} categories to cache")
        except Exception as e:
            logger.error(f"Failed to save categories: {str(e)}")
    
    def sync_categories(self, firefly_categories: List[str]):
        """
        Sync categories from Firefly III
        
        Args:
            firefly_categories: List of category names from Firefly III
        """
        self.categories = set(firefly_categories)
        self._save_categories()
        logger.info(f"Synced {len(self.categories)} categories from Firefly III")
    
    def add_category(self, category: str):
        """Add a new category"""
        if category and category not in self.categories:
            self.categories.add(category)
            self._save_categories()
            logger.info(f"Added new category: {category}")
    
    def category_exists(self, category: str) -> bool:
        """Check if category exists"""
        return category in self.categories
    
    def get_all_categories(self) -> List[str]:
        """Get all known categories"""
        return sorted(list(self.categories))
    
    def remove_category(self, category: str):
        """Remove a category"""
        if category in self.categories:
            self.categories.remove(category)
            self._save_categories()
            logger.info(f"Removed category: {category}")

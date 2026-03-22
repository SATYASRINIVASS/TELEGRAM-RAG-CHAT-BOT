import sqlite3
import hashlib
from datetime import datetime
from config.settings import CACHE_DB_PATH

class CacheDB:
    def __init__(self):
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        # Create documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE,
                hash TEXT
            )
        ''')
        
        # Create query_cache table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS query_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT UNIQUE,
                response TEXT,
                timestamp TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_cached_response(self, query):
        """Get cached response for a query"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT response FROM query_cache WHERE query = ?', (query,))
        result = cursor.fetchone()
        
        conn.close()
        return result[0] if result else None
    
    def cache_response(self, query, response):
        """Cache a query response"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT OR REPLACE INTO query_cache (query, response, timestamp)
            VALUES (?, ?, ?)
        ''', (query, response, timestamp))
        
        conn.commit()
        conn.close()
    
    def add_document(self, filename, content_hash):
        """Add document to database"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO documents (filename, hash)
            VALUES (?, ?)
        ''', (filename, content_hash))
        
        conn.commit()
        conn.close()
    
    def clear_cache(self):
        """Clear all cached responses"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM query_cache')
        
        conn.commit()
        conn.close()
        print("Cache cleared successfully")
    def document_exists(self, filename, content_hash):
        """Check if document with same hash exists"""
        conn = sqlite3.connect(CACHE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT hash FROM documents WHERE filename = ?', (filename,))
        result = cursor.fetchone()
        
        conn.close()
        return result and result[0] == content_hash
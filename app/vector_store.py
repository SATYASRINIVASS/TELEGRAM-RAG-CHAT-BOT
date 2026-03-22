import faiss
import numpy as np
import pickle
import os
from config.settings import VECTOR_STORE_DIR

class VectorStore:
    def __init__(self):
        self.index_path = os.path.join(VECTOR_STORE_DIR, "faiss_index")
        self.metadata_path = os.path.join(VECTOR_STORE_DIR, "metadata.pkl")
        self.index = None
        self.metadata = []
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create new one"""
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.metadata_path, 'rb') as f:
                self.metadata = pickle.load(f)
        else:
            # Create new index (384 dimensions for all-MiniLM-L6-v2)
            self.index = faiss.IndexFlatIP(384)
            self.metadata = []
    
    def add_documents(self, doc_name, chunks, embeddings):
        """Add document chunks and embeddings to vector store"""
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")
        
        # Add embeddings to FAISS index
        embeddings_array = np.array(embeddings).astype('float32')
        faiss.normalize_L2(embeddings_array)  # Normalize for cosine similarity
        self.index.add(embeddings_array)
        
        # Add metadata
        for chunk in chunks:
            self.metadata.append({
                'document': doc_name,
                'text': chunk
            })
        
        self._save_index()
    
    def search(self, query_embedding, k=3):
        """Search for similar chunks"""
        if self.index.ntotal == 0:
            return []
        
        # Normalize query embedding
        query_array = np.array([query_embedding]).astype('float32')
        faiss.normalize_L2(query_array)
        
        # Search
        scores, indices = self.index.search(query_array, min(k, self.index.ntotal))
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.metadata):
                metadata = self.metadata[idx]
                results.append((
                    metadata['text'],
                    metadata['document'],
                    float(score)
                ))
        
        return results
    
    def document_exists(self, doc_name):
        """Check if document already exists in vector store"""
        return any(meta['document'] == doc_name for meta in self.metadata)
    
    def _save_index(self):
        """Save index and metadata to disk"""
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)
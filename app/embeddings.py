from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL

class EmbeddingGenerator:
    def __init__(self):
        print(f"Loading embedding model: {EMBEDDING_MODEL}")
        try:
            self.model = SentenceTransformer(EMBEDDING_MODEL)
            print("Embedding model loaded successfully!")
        except Exception as e:
            print(f"Error loading embedding model: {e}")
            raise
    
    def generate_embeddings(self, texts):
        """Generate embeddings for list of texts"""
        if not texts:
            return []
        
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
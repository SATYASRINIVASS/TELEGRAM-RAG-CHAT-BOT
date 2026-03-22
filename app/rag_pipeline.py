import os
from groq import Groq
from app.pdf_loader import PDFLoader
from app.embeddings import EmbeddingGenerator
from app.vector_store import VectorStore
from config.settings import DOCUMENTS_DIR, TOP_K_CHUNKS

class RAGPipeline:
    def __init__(self):
        self.pdf_loader = PDFLoader()
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()
        self.groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        self._initialize_documents()
    
    def _initialize_documents(self):
        """Load and process all PDFs in documents directory"""
        print(f"Initializing documents from {DOCUMENTS_DIR}")
        
        if not os.path.exists(DOCUMENTS_DIR):
            print(f"Documents directory {DOCUMENTS_DIR} does not exist")
            return
        
        pdf_files = [f for f in os.listdir(DOCUMENTS_DIR) if f.endswith('.pdf')]
        print(f"Found {len(pdf_files)} PDF files: {pdf_files}")
        
        # Check current vector store status
        print(f"Current vector store has {len(self.vector_store.metadata)} documents")
        print(f"Vector store index has {self.vector_store.index.ntotal} vectors")
        
        for filename in pdf_files:
            filepath = os.path.join(DOCUMENTS_DIR, filename)
            doc_exists = self.vector_store.document_exists(filename)
            print(f"Document {filename} exists in vector store: {doc_exists}")
            
            if not doc_exists:
                print(f"Processing {filename}...")
                try:
                    text = self.pdf_loader.load_pdf(filepath)
                    print(f"Extracted {len(text)} characters from {filename}")
                    
                    if len(text.strip()) == 0:
                        print(f"Warning: No text extracted from {filename}")
                        continue
                        
                    chunks = self._split_text(text)
                    print(f"Split into {len(chunks)} chunks")
                    
                    if len(chunks) == 0:
                        print(f"Warning: No chunks created from {filename}")
                        continue
                        
                    embeddings = self.embedding_generator.generate_embeddings(chunks)
                    print(f"Generated {len(embeddings)} embeddings")
                    
                    self.vector_store.add_documents(filename, chunks, embeddings)
                    print(f"Successfully processed {filename}")
                    print(f"Vector store now has {self.vector_store.index.ntotal} vectors")
                    
                except Exception as e:
                    print(f"Error processing {filename}: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"{filename} already processed, skipping")
        
        print(f"Document initialization complete. Total vectors: {self.vector_store.index.ntotal}")
    
    def _split_text(self, text, chunk_size=500):
        """Split text into chunks"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)
                current_length += len(word) + 1
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def process_query(self, query):
        """Process user query through RAG pipeline"""
        # Generate query embedding
        query_embedding = self.embedding_generator.generate_embeddings([query])[0]
        
        # Retrieve relevant chunks
        results = self.vector_store.search(query_embedding, TOP_K_CHUNKS)
        
        if not results:
            return "No relevant documents found. Please add PDF files to data/documents/ folder."
        
        # Build context from retrieved chunks
        context_parts = []
        
        for chunk, doc_name, score in results:
            context_parts.append(chunk)
        
        context = '\n\n'.join(context_parts)
        
        # Generate answer using Groq
        prompt = f"""Context: {context}

Question: {query}

Answer briefly using only the provided context."""
        
        try:
            response = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.1-8b-instant",
                max_tokens=200,
                temperature=0.1
            )
            
            answer = response.choices[0].message.content.strip()
            
            # Return only the answer without sources
            return answer
            
        except Exception as e:
            return f"Error generating response: {str(e)}"
    def process_pdf_url(self, url):
        """Process PDF from URL and add to vector store"""
        try:
            print(f"Processing PDF from URL: {url}")
            
            # Extract filename from URL
            filename = url.split('/')[-1]
            if not filename.endswith('.pdf'):
                filename = f"url_document_{len(self.vector_store.metadata)}.pdf"
            
            # Check if already processed
            if self.vector_store.document_exists(filename):
                print(f"Document {filename} already exists")
                return True
            
            # Load PDF from URL
            text = self.pdf_loader.load_pdf(url)
            print(f"Extracted {len(text)} characters from URL")
            
            if len(text.strip()) == 0:
                print("No text extracted from PDF")
                return False
            
            # Process text
            chunks = self._split_text(text)
            print(f"Split into {len(chunks)} chunks")
            
            if len(chunks) == 0:
                print("No chunks created")
                return False
            
            # Generate embeddings
            embeddings = self.embedding_generator.generate_embeddings(chunks)
            print(f"Generated {len(embeddings)} embeddings")
            
            # Add to vector store
            self.vector_store.add_documents(filename, chunks, embeddings)
            print(f"Successfully processed {filename} from URL")
            
            return True
            
        except Exception as e:
            print(f"Error processing PDF from URL: {e}")
            return False
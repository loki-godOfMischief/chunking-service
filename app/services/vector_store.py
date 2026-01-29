"""Vector store service for managing embeddings in PostgreSQL."""
from typing import List, Optional
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core.vector_stores import MetadataFilters, MetadataFilter
from llama_index.core.schema import NodeWithScore, BaseNode
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.retrievers import AutoMergingRetriever
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.postprocessor import SimilarityPostprocessor
from llama_index.embeddings.openai import OpenAIEmbedding
from app.config import settings


class VectorStoreService:
    """Service for managing vector store operations."""
    
    def __init__(self):
        """Initialize the vector store service."""
        self.vector_store: Optional[PGVectorStore] = None
        self.index: Optional[VectorStoreIndex] = None
    
    def initialize_vector_store(self) -> PGVectorStore:
        """Initialize and return PGVectorStore instance."""
        if self.vector_store is None:
            # Parse connection string to get components
            # Format: postgresql://user:password@host:port/database
            db_url = settings.database_url
            # Convert postgresql:// to postgresql+async:// for async connection
            async_connection_string = db_url.replace("postgresql://", "postgresql+asyncpg://")
            
            self.vector_store = PGVectorStore(
                connection_string=settings.database_url,
                async_connection_string=async_connection_string,
                table_name="vector_store",
                embed_dim=settings.vector_dimension,
                schema_name="public",  # Use public schema
            )
        return self.vector_store
    
    def get_index(self) -> VectorStoreIndex:
        """Get or create the vector store index."""
        if self.index is None:
            vector_store = self.initialize_vector_store()
            
            # Initialize embedding model
            embed_model = OpenAIEmbedding(
                model="text-embedding-3-small",
                api_key=settings.openai_api_key
            )
            
            storage_context = StorageContext.from_defaults(
                vector_store=vector_store
            )
            self.index = VectorStoreIndex.from_vector_store(
                vector_store=vector_store,
                storage_context=storage_context,
                embed_model=embed_model
            )
        return self.index
    
    def upsert_nodes(self, nodes: List[BaseNode]) -> None:
        """Upsert nodes into the vector store."""
        embed_model = OpenAIEmbedding(
            model="text-embedding-3-small",
            api_key=settings.openai_api_key
        )
        
        # Generate embeddings for nodes that don't have them
        texts = [node.get_content() for node in nodes]
        embeddings = embed_model.get_text_embedding_batch(texts)
        
        # Set embeddings on nodes
        for node, embedding in zip(nodes, embeddings):
            node.embedding = embedding
        
        # Add nodes directly to vector store
        vector_store = self.initialize_vector_store()
        vector_store.add(nodes)
    
    def create_retriever(
        self,
        book_id: int,
        topic_name: str,
        similarity_top_k: int = 10,
        use_auto_merging: bool = True
    ) -> VectorIndexRetriever:
        """Create a retriever with metadata filters for book_id and topic_name."""
        index = self.get_index()
        
        # Create metadata filters
        filters = MetadataFilters(
            filters=[
                MetadataFilter(key="book_id", value=str(book_id)),
                MetadataFilter(key="topic_name", value=topic_name),
            ]
        )
        
        # Create base retriever
        base_retriever = VectorIndexRetriever(
            index=index,
            similarity_top_k=similarity_top_k,
            filters=filters,
        )
        
        # Use AutoMergingRetriever for hierarchical context
        if use_auto_merging:
            retriever = AutoMergingRetriever(
                base_retriever=base_retriever,
                vector_store=index.vector_store,
                similarity_top_k=similarity_top_k,
            )
        else:
            retriever = base_retriever
        
        return retriever
    
    def create_query_engine(
        self,
        book_id: int,
        topic_name: str,
        llm,
        similarity_top_k: int = 10,
        similarity_cutoff: float = 0.7
    ) -> RetrieverQueryEngine:
        """Create a query engine with metadata filters."""
        retriever = self.create_retriever(
            book_id=book_id,
            topic_name=topic_name,
            similarity_top_k=similarity_top_k,
            use_auto_merging=True
        )
        
        # Add similarity postprocessor
        postprocessors = [
            SimilarityPostprocessor(similarity_cutoff=similarity_cutoff)
        ]
        
        query_engine = RetrieverQueryEngine.from_args(
            retriever=retriever,
            node_postprocessors=postprocessors,
            llm=llm
        )
        
        return query_engine

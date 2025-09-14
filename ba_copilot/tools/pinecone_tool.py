"""
Pinecone vector database tool for AutoGen workbench integration.

This tool provides vector search and retrieval capabilities using the Pinecone SDK,
following AutoGen's BaseTool patterns for clean integration with agents.
"""

import os
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from autogen_core.tools import BaseTool
from autogen_core import CancellationToken

try:
    from pinecone import Pinecone
except ImportError:
    raise ImportError("pinecone package is required. Install with: pip install pinecone-client")


class PineconeSearchArgs(BaseModel):
    """Arguments for Pinecone text search with hosted embeddings."""
    
    query_text: str = Field(description="Text query to search for similar content")
    top_k: int = Field(default=10, description="Number of results to return", ge=1, le=100)
    filter: Optional[Dict[str, Any]] = Field(default=None, description="Metadata filter for search results")
    include_metadata: bool = Field(default=True, description="Whether to include metadata in results")


class PineconeMatch(BaseModel):
    """A single match result from Pinecone."""
    
    id: str = Field(description="Vector ID")
    score: float = Field(description="Similarity score")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Associated metadata")


class PineconeSearchResult(BaseModel):
    """Result of Pinecone vector search."""
    
    matches: List[PineconeMatch] = Field(description="Search results ordered by similarity score")
    total_matches: int = Field(description="Total number of matches found")


class PineconeTool(BaseTool[PineconeSearchArgs, PineconeSearchResult]):
    """
    Pinecone vector database search tool.
    
    Provides vector similarity search capabilities using Pinecone's hosted service.
    Supports querying with vector embeddings and returning similar vectors with metadata.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        index_name: Optional[str] = None,
        name: str = "pinecone_search",
        description: str = "Search for similar vectors in Pinecone vector database"
    ):
        """
        Initialize Pinecone tool.
        
        Args:
            api_key: Pinecone API key (defaults to PINECONE_API_KEY env var)
            index_name: Pinecone index name (defaults to PINECONE_INDEX env var)
            name: Tool name for AutoGen registration
            description: Tool description for LLM understanding
        """
        super().__init__(
            args_type=PineconeSearchArgs,
            return_type=PineconeSearchResult,
            name=name,
            description=description
        )
        
        # Configuration from parameters or environment
        self._api_key = api_key or os.getenv("PINECONE_API_KEY")
        self._index_name = index_name or os.getenv("PINECONE_INDEX")
        self._default_namespace = os.getenv("PINECONE_NAMESPACE", "documents-v1")
        
        if not self._api_key:
            raise ValueError("Pinecone API key required via parameter or PINECONE_API_KEY env var")
        if not self._index_name:
            raise ValueError("Pinecone index name required via parameter or PINECONE_INDEX env var")
        
        # Initialize Pinecone client
        self._client = Pinecone(api_key=self._api_key)
        self._index = self._client.Index(self._index_name)
    
    async def run(
        self, 
        args: PineconeSearchArgs, 
        cancellation_token: CancellationToken
    ) -> PineconeSearchResult:
        """
        Execute vector search in Pinecone.
        
        Args:
            args: Search parameters including query vector and options
            cancellation_token: Cancellation token for operation control
            
        Returns:
            Search results with similar vectors and metadata
        """
        try:
            # Note: cancellation_token is handled by AutoGen's BaseTool.run_json() wrapper
            # which links the token to the asyncio task automatically
            
            # Perform text search with hosted embeddings (matching chunk_historical_analysis.py format)
            search_response = self._index.search(
                namespace=self._default_namespace,
                query={
                    "inputs": {"text": args.query_text},
                    "top_k": args.top_k
                }
            )
            
            # Convert results to our format
            matches = []
            # Handle hosted embedding response format
            if hasattr(search_response, 'result') and hasattr(search_response.result, 'hits'):
                hits = search_response.result.hits
                for hit in hits:
                    pinecone_match = PineconeMatch(
                        id=hit._id,
                        score=hit._score,
                        metadata=getattr(hit, 'fields', {})
                    )
                    matches.append(pinecone_match)
            else:
                # Fallback for standard vector search response
                for match in search_response.matches:
                    pinecone_match = PineconeMatch(
                        id=match.id,
                        score=match.score,
                        metadata=getattr(match, 'metadata', None)
                    )
                    matches.append(pinecone_match)
            
            return PineconeSearchResult(
                matches=matches,
                total_matches=len(matches)
            )
            
        except Exception as e:
            # AutoGen will handle this as a tool error
            raise RuntimeError(f"Pinecone search failed: {str(e)}") from e
    
    def return_value_as_string(self, value: PineconeSearchResult) -> str:
        """
        Convert search results to human-readable string.
        
        Args:
            value: Pinecone search results
            
        Returns:
            Formatted string representation of results
        """
        if not value.matches:
            return "No matches found."
        
        lines = [f"Found {value.total_matches} matches:"]
        for i, match in enumerate(value.matches, 1):
            lines.append(f"{i}. ID: {match.id}, Score: {match.score:.4f}")
            if match.metadata:
                lines.append(f"   Metadata: {match.metadata}")
        
        return "\n".join(lines)
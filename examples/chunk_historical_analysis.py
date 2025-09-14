import re
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Configuration for future-proofing
NAMESPACE_VERSION = "v1"
DOCUMENT_NAMESPACE = f"documents-{NAMESPACE_VERSION}"
CHUNK_ID_PREFIX = "doc"

def chunk_document_by_section(file_path):
    """
    Chunk a markdown document by numbered section headers (e.g., **1. Section Name:**)
    Returns a list of dicts: [{"id": ..., "header": ..., "chunk_text": ...}, ...]
    """
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract document metadata for ID generation
    doc_type = "hist-analysis"
    doc_date = "2023-10-18"  # Could be extracted from document if needed
    
    # Find all section headers and their positions
    section_pattern = re.compile(r"\*\*(\d+\.\s+[^*]+):\*\*")
    matches = list(section_pattern.finditer(content))

    chunks = []
    for i, match in enumerate(matches):
        header = match.group(1).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        chunk_text = content[start:end].strip()
        
        # Create full chunk text with header for better context
        full_chunk_text = f"**{header}:**\n\n{chunk_text}"
        
        # Generate structured ID: doc_hist-analysis_2023-10-18_section_1
        chunk_id = f"{CHUNK_ID_PREFIX}_{doc_type}_{doc_date}_section_{i+1}"
        
        chunks.append({
            "id": chunk_id,
            "header": header,
            "chunk_text": full_chunk_text
        })

    return chunks

def upload_to_pinecone(chunks):
    """
    Upload chunks to Pinecone using the same setup as pinecone_init.py
    """
    # Get API key from environment variable
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    if not pinecone_api_key:
        raise ValueError("PINECONE_API_KEY environment variable is required")

    pc = Pinecone(api_key=pinecone_api_key)
    index_name = "developer-quickstart-py"
    
    # Use the existing index (should already exist from pinecone_init.py)
    if not pc.has_index(index_name):
        print(f"Index {index_name} does not exist. Creating it...")
        pc.create_index_for_model(
            name=index_name,
            cloud="aws",
            region="us-east-1",
            embed={
                "model":"llama-text-embed-v2",
                "field_map":{"text": "chunk_text"}
            }
        )
    
    index = pc.Index(index_name)
    namespace = DOCUMENT_NAMESPACE  # Using versioned namespace for future migration
    
    # Prepare data for Pinecone upload
    data = []
    for chunk in chunks:
        data.append({
            "id": chunk["id"],
            "chunk_text": chunk["chunk_text"]
        })
    
    print(f"Uploading {len(data)} chunks to Pinecone...")
    print(f"Index: {index_name}")
    print(f"Namespace: {namespace}")
    
    # Upload to Pinecone
    index.upsert_records(
        namespace=namespace,
        records=data
    )
    
    print("Upload complete!")
    return data

def test_search(query_text="What are the security recommendations?"):
    """
    Test search functionality on uploaded chunks
    """
    # Get API key from environment variable
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    if not pinecone_api_key:
        raise ValueError("PINECONE_API_KEY environment variable is required")

    pc = Pinecone(api_key=pinecone_api_key)
    index_name = "developer-quickstart-py"
    index = pc.Index(index_name)
    namespace = DOCUMENT_NAMESPACE
    
    print(f"\nTesting search with query: '{query_text}'")
    
    results = index.search(
        namespace=namespace,
        query={
            "inputs": {"text": query_text},
            "top_k": 3
        }
    )
    
    # Handle the actual response format from Pinecone with hosted embeddings
    if results and 'result' in results and 'hits' in results['result']:
        hits = results['result']['hits']
        print(f"Found {len(hits)} results:")
        for i, hit in enumerate(hits, 1):
            print(f"\n{i}. Score: {hit['_score']:.4f}")
            print(f"   ID: {hit['_id']}")
            if 'fields' in hit and 'chunk_text' in hit['fields']:
                chunk_preview = hit['fields']['chunk_text'][:200]
                print(f"   Content: {chunk_preview}...")
    else:
        print("No results found or unexpected response format")
        print(f"Results object: {results}")
    
    return results

if __name__ == "__main__":
    # Path to your markdown document
    doc_path = "docs/Historical Analysis Report – Previous User Authentication Requirements.md"
    
    print("=== Chunking Document ===")
    chunks = chunk_document_by_section(doc_path)
    print(f"Chunked {len(chunks)} sections:")
    for chunk in chunks:
        print(f"- {chunk['id']}: {chunk['header']}")
    
    print("\n=== Uploading to Pinecone ===")
    try:
        uploaded_data = upload_to_pinecone(chunks)
        print(f"Successfully uploaded {len(uploaded_data)} chunks")
        
        print("\n=== Testing Search ===")
        test_search("What are the security recommendations for password handling?")
        test_search("What are the business risks?")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PINECONE_API_KEY is set in your .env file")
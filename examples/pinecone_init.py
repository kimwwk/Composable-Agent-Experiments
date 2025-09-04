from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Get API key from environment variable
pinecone_api_key = os.getenv("PINECONE_API_KEY")
if not pinecone_api_key:
    raise ValueError("PINECONE_API_KEY environment variable is required")

pc = Pinecone(api_key=pinecone_api_key)

index_name = "developer-quickstart-py"

if not pc.has_index(index_name):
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
namespace = "developer-quickstart-ns"

# Because your index is integrated with a hosted embedding model, you provide inputs as text 
# and Pinecone converts them to dense vectors automatically.
# the commented code is executed. 
# data = [
#     {"id": "vec1", "chunk_text": "Apple is a popular fruit known for its sweetness and crisp texture."},
#     {"id": "vec2", "chunk_text": "The tech company Apple is known for its innovative products like the iPhone."},
#     {"id": "vec3", "chunk_text": "Many people enjoy eating apples as a healthy snack."},
#     {"id": "vec4", "chunk_text": "Apple Inc. has revolutionized the tech industry with its sleek designs and user-friendly interfaces."},
#     {"id": "vec5", "chunk_text": "An apple a day keeps the doctor away, as the saying goes."},
#     {"id": "vec6", "chunk_text": "Apple Computer Company was founded on April 1, 1976, by Steve Jobs, Steve Wozniak, and Ronald Wayne as a partnership."}
# ]

# index.upsert_records(
#     namespace=namespace,
#     records=data
# )

# Because your index is integrated with a hosted embedding model, you provide the query as text 
# and Pinecone converts the query to a dense vector automatically.
query = "Tell me about the tech company known as Apple."

results = index.search(
    namespace=namespace,
    query={
        "inputs": {"text": query},
        "top_k": 3
    }
)

print(results)

from langchain_huggingface import HuggingFaceEmbeddings

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

embedding_model = HuggingFaceEmbeddings(
    model_name=MODEL_NAME,
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True},
)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    return embedding_model.embed_documents(texts)


def generate_query_embedding(query: str) -> list[float]:
    return embedding_model.embed_query(query)

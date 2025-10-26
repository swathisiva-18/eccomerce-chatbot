from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from .crud import get_kb_vectors

embed_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def embed_text(text: str):
    return embed_model.encode([text], convert_to_numpy=True)[0]

def retrieve_similar_docs(db, query: str, top_k: int = 3):
    ids, vectors, contents = get_kb_vectors(db)
    if not vectors:
        return []
    index = faiss.IndexFlatL2(len(vectors[0]))
    index.add(np.array(vectors).astype("float32"))
    q_vec = embed_text(query).astype("float32").reshape(1, -1)
    D, I = index.search(q_vec, top_k)
    results = []
    for i, idx in enumerate(I[0]):
        if idx < len(ids):
            results.append({"doc_id": ids[idx], "content": contents[idx], "distance": float(D[0][i])})
    return results

def assemble_prompt(user_message: str, docs: list = None, order_info: dict = None):
    system = "You are a helpful e-commerce support chatbot."
    parts = []
    if order_info:
        parts.append(f"Order Info:\n{order_info}")
    if docs:
        for i, d in enumerate(docs, start=1):
            parts.append(f"Doc {i}:\n{d['content']}")
    context = "\n\n".join(parts)
    return f"SYSTEM: {system}\n\nCONTEXT:\n{context}\n\nUSER: {user_message}\n\nASSISTANT:"

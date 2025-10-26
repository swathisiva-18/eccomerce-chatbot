from .database import SessionLocal
from .crud import insert_kb_doc
from .rag import embed_text
from loguru import logger

def ingest_document(title: str, content: str, meta_data: dict = None):
    db = SessionLocal()
    vector = embed_text(content).tolist()
    doc = insert_kb_doc(db, title, content, meta_data or {}, vector)
    db.close()
    logger.info(f"Ingested document '{title}'")
    return doc

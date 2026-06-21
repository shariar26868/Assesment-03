"""
Seed a test Bangla + English document into the system.
Usage: python scripts/seed_test_docs.py
"""
import asyncio
import sys
sys.path.insert(0, ".")

from app.core.chunker.text_chunker import chunk_text
from app.core.embeddings.embedding_model import embed
from app.db.chroma_client import init_chroma, get_collection
from app.db.sqlite_client import init_db, get_session
from app.db.models import Document

SAMPLE_BANGLA = """
বাংলাদেশে বন্যা পরিস্থিতি ২০২৪

বাংলাদেশের উত্তর ও উত্তর-পূর্বাঞ্চলে ভয়াবহ বন্যা দেখা দিয়েছে।
সিলেট, সুনামগঞ্জ ও নেত্রকোণা জেলায় লক্ষাধিক মানুষ পানিবন্দী হয়ে পড়েছেন।
সরকার ত্রাণ তৎপরতা শুরু করেছে এবং সেনাবাহিনী উদ্ধার কাজে নিয়োজিত রয়েছে।
ক্ষতিগ্রস্ত মানুষদের জন্য আশ্রয়কেন্দ্র খোলা হয়েছে।
""".strip()

SAMPLE_ENGLISH = """
Flood Relief Application Form 2024

This form is for citizens affected by the 2024 floods in Bangladesh.
Applicants must provide their National ID, district of residence, and details of property loss.
Relief will be distributed through local union parishad offices.
Contact your nearest relief center for assistance.
""".strip()

async def seed():
    init_db()
    init_chroma()
    collection = get_collection()

    docs = [
        ("seed-001", SAMPLE_BANGLA, "flood_report_ben.txt", "ben", "article", "2024-08-15"),
        ("seed-002", SAMPLE_ENGLISH, "relief_form_eng.txt",  "eng", "form",    "2024-08-20"),
    ]

    for doc_id, text, filename, lang, doc_type, doc_date in docs:
        chunks = chunk_text(text, lang)
        vectors = embed(chunks)
        collection.add(
            ids=[f"{doc_id}_{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=vectors,
            metadatas=[{
                "doc_id": doc_id, "filename": filename,
                "language": lang, "doc_type": doc_type,
                "doc_date": doc_date, "chunk_index": i,
            } for i in range(len(chunks))],
        )
        with get_session() as session:
            session.merge(Document(
                id=doc_id, filename=filename, language=lang,
                doc_type=doc_type, doc_date=doc_date,
                status="ready", chunk_count=len(chunks),
            ))
        print(f"Seeded: {filename} ({len(chunks)} chunks)")

    print("Seed complete!")

if __name__ == "__main__":
    asyncio.run(seed())

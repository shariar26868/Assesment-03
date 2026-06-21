import fitz  # PyMuPDF
from pathlib import Path
from app.config import settings
from app.core.ocr.ocr_factory import get_ocr_engine
from app.core.chunker.text_chunker import chunk_text
from app.core.embeddings.embedding_model import embed
from app.db.chroma_client import get_collection
from app.db.sqlite_client import get_session
from app.db.models import Document


class IngestService:
    async def process(
        self,
        doc_id: str,
        file_path: str,
        filename: str,
        language: str,
        doc_type: str,
        doc_date: str,
    ):
        try:
            print(f"[Ingest] Starting OCR for {filename} (id={doc_id})")

            # 1. Convert PDF → images if needed
            image_paths = self._prepare_images(file_path)
            print(f"[Ingest] Prepared {len(image_paths)} page(s)")

            # 2. OCR each page
            ocr_fn = get_ocr_engine(language)
            full_text = ""
            for img_path in image_paths:
                page_text = ocr_fn(img_path, language)
                full_text += page_text + "\n"
            print(f"[Ingest] OCR complete. Extracted {len(full_text)} chars")

            # 3. Save extracted text
            processed_dir = Path(settings.PROCESSED_DIR)
            processed_dir.mkdir(parents=True, exist_ok=True)
            txt_path = processed_dir / f"{doc_id}.txt"
            txt_path.write_text(full_text, encoding="utf-8")

            # 4. Detect language if auto
            detected_lang = self._detect_language(full_text) if language == "auto" else language
            print(f"[Ingest] Language detected: {detected_lang}")

            # 5. Chunk
            chunks = chunk_text(full_text, detected_lang)
            print(f"[Ingest] Created {len(chunks)} chunks")

            # 6. Embed
            vectors = embed(chunks)
            print(f"[Ingest] Embeddings generated")

            # 7. Store in ChromaDB
            collection = get_collection()
            collection.add(
                ids=[f"{doc_id}_{i}" for i in range(len(chunks))],
                documents=chunks,
                embeddings=vectors,
                metadatas=[{
                    "doc_id":      doc_id,
                    "filename":    filename,
                    "language":    detected_lang,
                    "doc_type":    doc_type,
                    "doc_date":    doc_date or "",
                    "chunk_index": i,
                } for i in range(len(chunks))],
            )
            print(f"[Ingest] Stored in ChromaDB")

            # 8. Update SQLite status
            with get_session() as session:
                doc = session.get(Document, doc_id)
                if doc:
                    doc.status      = "ready"
                    doc.chunk_count = len(chunks)
                    doc.language    = detected_lang
                else:
                    doc = Document(
                        id=doc_id,
                        filename=filename,
                        language=detected_lang,
                        doc_type=doc_type,
                        doc_date=doc_date,
                        status="ready",
                        chunk_count=len(chunks),
                    )
                    session.add(doc)

            print(f"[Ingest] Done! Document {doc_id} is ready.")

        except Exception as e:
            print(f"[Ingest] ERROR for {doc_id}: {e}")
            with get_session() as session:
                doc = session.get(Document, doc_id)
                if doc:
                    doc.status    = "error"
                    doc.error_msg = str(e)
                else:
                    session.add(Document(
                        id=doc_id, filename=filename,
                        status="error", error_msg=str(e),
                    ))
            raise

    def _prepare_images(self, file_path: str) -> list[str]:
        """Convert PDF to PNG images. Return image paths."""
        if not file_path.lower().endswith(".pdf"):
            return [file_path]

        pdf = fitz.open(file_path)
        paths = []
        for i, page in enumerate(pdf):
            img_path = file_path.replace(".pdf", f"_page_{i}.png")
            page.get_pixmap(dpi=300).save(img_path)
            paths.append(img_path)
        pdf.close()
        return paths

    def _detect_language(self, text: str) -> str:
        """Detect language from Unicode character ranges."""
        bangla_chars = sum(1 for c in text if "\u0980" <= c <= "\u09FF")
        ratio = bangla_chars / max(len(text.strip()), 1)
        if ratio > 0.5:
            return "ben"
        elif ratio > 0.1:
            return "mixed"
        return "eng"

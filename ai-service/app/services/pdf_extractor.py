"""
Robust PDF Text Extraction Service.

Implements a two-pass extraction strategy:
  1. Primary: PyPDF2 for standard PDFs
  2. Fallback: pdfminer.six for complex layouts, scanned-like text layers

Handles edge cases:
  - Corrupt / malformed PDFs
  - Password-protected PDFs
  - Empty pages / zero-text documents
  - Encoding anomalies
  - Extremely large files
"""

from __future__ import annotations

import io
import re
import traceback
from typing import Optional

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError
from pdfminer.high_level import extract_text as pdfminer_extract
from pdfminer.pdfparser import PDFSyntaxError

from app.config import logger, settings


class PDFExtractor:
    """Extracts raw text from PDF files with multi-strategy fallback."""

    def __init__(self) -> None:
        self.max_file_size_bytes: int = settings.MAX_FILE_SIZE_BYTES

    def extract_text(self, file_bytes: bytes, filename: str) -> str:
        """
        Extract text from a PDF file provided as raw bytes.

        Attempts PyPDF2 first, falls back to pdfminer.six if the
        primary extraction yields insufficient text.

        Args:
            file_bytes: Raw bytes of the uploaded PDF file.
            filename: Original filename for logging purposes.

        Returns:
            Extracted text content as a single string. Returns an empty
            string if extraction fails completely.

        Raises:
            ValueError: If the file exceeds the maximum allowed size.
            ValueError: If the file is password-protected and cannot be read.
        """
        # ── Pre-flight validation ────────────────────────────────────
        if not file_bytes:
            logger.warning(f"[{filename}] Received empty file bytes.")
            return ""

        if len(file_bytes) > self.max_file_size_bytes:
            error_msg = (
                f"[{filename}] File size ({len(file_bytes) / (1024 * 1024):.2f} MB) "
                f"exceeds maximum allowed size ({settings.MAX_FILE_SIZE_MB} MB)."
            )
            logger.error(error_msg)
            raise ValueError(error_msg)

        # ── Strategy 1: PyPDF2 ───────────────────────────────────────
        text = self._extract_with_pypdf2(file_bytes, filename)

        # If PyPDF2 yields very little text, try pdfminer as fallback
        if len(text.strip()) < 50:
            logger.info(
                f"[{filename}] PyPDF2 extracted only {len(text.strip())} chars. "
                f"Falling back to pdfminer.six."
            )
            fallback_text = self._extract_with_pdfminer(file_bytes, filename)
            if len(fallback_text.strip()) > len(text.strip()):
                text = fallback_text

        # ── Post-processing ──────────────────────────────────────────
        text = self._clean_extracted_text(text)

        if not text.strip():
            logger.warning(
                f"[{filename}] No text could be extracted from the PDF. "
                f"The file may be a scanned image without an OCR text layer."
            )

        logger.info(
            f"[{filename}] Successfully extracted {len(text.split())} words "
            f"({len(text)} characters)."
        )
        return text

    def _extract_with_pypdf2(self, file_bytes: bytes, filename: str) -> str:
        """
        Primary extraction using PyPDF2.

        Args:
            file_bytes: Raw PDF bytes.
            filename: Original filename for logging.

        Returns:
            Extracted text string.
        """
        try:
            reader = PdfReader(io.BytesIO(file_bytes))

            # Check for encryption / password protection
            if reader.is_encrypted:
                try:
                    # Attempt to decrypt with empty password (common for "owner" restrictions)
                    decrypt_result = reader.decrypt("")
                    if decrypt_result == 0:
                        logger.error(
                            f"[{filename}] PDF is password-protected and cannot be "
                            f"decrypted without the correct password."
                        )
                        raise ValueError(
                            f"PDF '{filename}' is password-protected. "
                            f"Please provide an unprotected file."
                        )
                except Exception as decrypt_err:
                    if "password" in str(decrypt_err).lower():
                        raise
                    logger.warning(
                        f"[{filename}] Decryption warning: {decrypt_err}. "
                        f"Attempting to read anyway."
                    )

            pages_text: list[str] = []
            total_pages = len(reader.pages)
            logger.info(f"[{filename}] PyPDF2 detected {total_pages} page(s).")

            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        pages_text.append(page_text)
                    else:
                        logger.debug(
                            f"[{filename}] Page {page_num}/{total_pages}: no extractable text."
                        )
                except Exception as page_err:
                    logger.warning(
                        f"[{filename}] Failed to extract text from page "
                        f"{page_num}/{total_pages}: {page_err}"
                    )
                    continue

            return "\n".join(pages_text)

        except ValueError:
            # Re-raise password-protection errors
            raise
        except PdfReadError as pdf_err:
            logger.error(
                f"[{filename}] PyPDF2 PdfReadError — the file may be corrupt: {pdf_err}"
            )
            return ""
        except Exception as exc:
            logger.error(
                f"[{filename}] PyPDF2 unexpected error: {exc}\n"
                f"{traceback.format_exc()}"
            )
            return ""

    def _extract_with_pdfminer(self, file_bytes: bytes, filename: str) -> str:
        """
        Fallback extraction using pdfminer.six, which handles complex
        layouts, multi-column text, and unusual font encodings better.

        Args:
            file_bytes: Raw PDF bytes.
            filename: Original filename for logging.

        Returns:
            Extracted text string.
        """
        try:
            text = pdfminer_extract(io.BytesIO(file_bytes))
            logger.info(
                f"[{filename}] pdfminer.six extracted {len(text.split())} words."
            )
            return text

        except PDFSyntaxError as syntax_err:
            logger.error(
                f"[{filename}] pdfminer PDFSyntaxError — malformed PDF: {syntax_err}"
            )
            return ""
        except Exception as exc:
            logger.error(
                f"[{filename}] pdfminer unexpected error: {exc}\n"
                f"{traceback.format_exc()}"
            )
            return ""

    def _clean_extracted_text(self, text: str) -> str:
        """
        Post-process and sanitize extracted text.

        Normalizes whitespace, removes control characters, and fixes
        common PDF extraction artifacts.

        Args:
            text: Raw extracted text.

        Returns:
            Cleaned text string.
        """
        if not text:
            return ""

        # Remove null bytes and control characters (except newlines and tabs)
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

        # Replace multiple consecutive whitespace with single space
        text = re.sub(r"[ \t]+", " ", text)

        # Normalize newlines: collapse 3+ newlines into 2
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Fix common PDF artifacts: broken words from hyphenation at line end
        text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

        # Remove ligature characters and replace with ASCII equivalents
        ligature_map = {
            "\ufb01": "fi",
            "\ufb02": "fl",
            "\ufb03": "ffi",
            "\ufb04": "ffl",
            "\u2019": "'",
            "\u2018": "'",
            "\u201c": '"',
            "\u201d": '"',
            "\u2013": "-",
            "\u2014": "-",
            "\u2022": " ",
            "\u25cf": " ",
            "\u25cb": " ",
            "\u2023": " ",
        }
        for ligature, replacement in ligature_map.items():
            text = text.replace(ligature, replacement)

        return text.strip()


# Module-level singleton
pdf_extractor = PDFExtractor()

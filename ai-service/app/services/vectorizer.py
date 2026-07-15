"""
TF-IDF Vectorization Service.

Converts processed text documents into dense TF-IDF vectors for
semantic similarity computation. Implements configurable vectorization
with sublinear TF scaling and n-gram support.

Key design decisions:
  - Uses sublinear TF (1 + log(tf)) to dampen the effect of
    high-frequency terms that aren't proportionally more important.
  - Bigram support (ngram_range=(1,2)) captures meaningful two-word
    phrases like "machine learning" or "data engineering".
  - Max/min document frequency thresholds filter out terms that are
    either too common or too rare to be discriminative.
"""

from __future__ import annotations

import traceback
from typing import List, Optional, Tuple

import numpy as np
from scipy.sparse import spmatrix
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config import logger, settings


class TextVectorizer:
    """
    TF-IDF vectorizer for converting text documents into numerical
    feature vectors suitable for cosine similarity computation.
    """

    def __init__(self) -> None:
        """Initialize the TF-IDF vectorizer with configured parameters."""
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.is_fitted: bool = False

    def vectorize_documents(
        self,
        job_description_text: str,
        resume_texts: List[str],
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Fit a TF-IDF vectorizer on the combined corpus and transform
        the job description and all resume texts into vectors.

        The job description is always the first document in the corpus
        so it participates in IDF computation alongside all resumes.

        Args:
            job_description_text: Cleaned/processed JD text.
            resume_texts: List of cleaned/processed resume texts.

        Returns:
            Tuple of:
              - jd_vector: (1, n_features) numpy array for the JD
              - resume_vectors: (n_resumes, n_features) numpy array

        Raises:
            ValueError: If the job description or all resume texts are empty.
        """
        if not job_description_text.strip():
            raise ValueError("Job description text is empty after processing.")

        if not resume_texts:
            raise ValueError("No resume texts provided for vectorization.")

        # Filter out empty resume texts and track which indices are valid
        valid_indices: List[int] = []
        valid_texts: List[str] = []
        for idx, text in enumerate(resume_texts):
            if text.strip():
                valid_indices.append(idx)
                valid_texts.append(text)
            else:
                logger.warning(
                    f"Resume at index {idx} has empty text after processing. "
                    f"It will receive a zero vector."
                )

        if not valid_texts:
            raise ValueError("All resume texts are empty after processing.")

        try:
            # Build the corpus: JD first, then all valid resumes
            corpus = [job_description_text] + valid_texts

            # Create and fit the vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=settings.TFIDF_MAX_FEATURES,
                ngram_range=settings.TFIDF_NGRAM_RANGE,
                min_df=settings.TFIDF_MIN_DF,
                max_df=settings.TFIDF_MAX_DF,
                sublinear_tf=settings.TFIDF_SUBLINEAR_TF,
                strip_accents="unicode",
                lowercase=True,
                token_pattern=r"(?u)\b\w[\w\+\#\.\-]*\b",
            )

            # Fit and transform the entire corpus at once
            tfidf_matrix: spmatrix = self.vectorizer.fit_transform(corpus)
            self.is_fitted = True

            # Extract JD vector (first row)
            jd_vector: np.ndarray = tfidf_matrix[0].toarray()

            # Build the full resume vector matrix, including zero vectors
            # for any resumes that had empty text
            n_features = tfidf_matrix.shape[1]
            resume_matrix = np.zeros((len(resume_texts), n_features))

            # Fill in vectors for valid resumes
            for matrix_idx, original_idx in enumerate(valid_indices):
                resume_matrix[original_idx] = tfidf_matrix[1 + matrix_idx].toarray()

            logger.info(
                f"TF-IDF vectorization complete: "
                f"vocabulary size = {len(self.vectorizer.vocabulary_)}, "
                f"JD vector shape = {jd_vector.shape}, "
                f"resume matrix shape = {resume_matrix.shape}"
            )

            return jd_vector, resume_matrix

        except Exception as exc:
            logger.error(
                f"TF-IDF vectorization failed: {exc}\n{traceback.format_exc()}"
            )
            raise RuntimeError(f"Vectorization failed: {exc}") from exc

    def get_feature_names(self) -> List[str]:
        """
        Return the feature names (terms) from the fitted vectorizer.

        Returns:
            List of term strings corresponding to vector dimensions.
        """
        if self.vectorizer is None or not self.is_fitted:
            logger.warning("Vectorizer not fitted yet. Returning empty feature list.")
            return []

        try:
            return list(self.vectorizer.get_feature_names_out())
        except Exception as exc:
            logger.warning(f"Failed to get feature names: {exc}")
            return []

    def get_top_terms(
        self,
        vector: np.ndarray,
        top_n: int = 20,
    ) -> List[Tuple[str, float]]:
        """
        Get the top N most important terms from a TF-IDF vector.

        Args:
            vector: A (1, n_features) TF-IDF vector.
            top_n: Number of top terms to return.

        Returns:
            List of (term, tfidf_score) tuples sorted by score descending.
        """
        if self.vectorizer is None or not self.is_fitted:
            return []

        try:
            feature_names = self.get_feature_names()
            if not feature_names:
                return []

            # Flatten vector if needed
            vec = vector.flatten()

            # Get indices of top N scores
            if len(vec) <= top_n:
                top_indices = np.argsort(vec)[::-1]
            else:
                top_indices = np.argsort(vec)[-top_n:][::-1]

            return [
                (feature_names[idx], float(vec[idx]))
                for idx in top_indices
                if vec[idx] > 0
            ]

        except Exception as exc:
            logger.warning(f"Failed to get top terms: {exc}")
            return []


# Module-level singleton
text_vectorizer = TextVectorizer()

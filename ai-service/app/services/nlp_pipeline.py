"""
Advanced NLP Pipeline for Resume & Job Description Processing.

Implements a multi-stage text processing pipeline:
  1. Text normalization and tokenization
  2. Lemmatization with POS-tag awareness
  3. Custom + standard stopword removal
  4. Named Entity Recognition (NER) for skills, education, experience
  5. Domain-specific keyword extraction via dictionary matching

Uses SpaCy for NER and linguistic features, NLTK for supplementary
tokenization and lemmatization.
"""

from __future__ import annotations

import re
import traceback
from typing import Dict, List, Set, Tuple

import spacy
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

from app.config import logger, settings


class NLPPipeline:
    """
    Full NLP processing pipeline for resume and job description text.

    Combines SpaCy's industrial-strength NER with NLTK's flexible
    tokenization to extract structured information from unstructured
    resume text.
    """

    def __init__(self) -> None:
        """Initialize NLP models and resources."""
        # ── Load SpaCy model ─────────────────────────────────────────
        try:
            self.nlp = spacy.load(settings.SPACY_MODEL)
            logger.info(f"SpaCy model '{settings.SPACY_MODEL}' loaded successfully.")
        except OSError as exc:
            logger.error(
                f"Failed to load SpaCy model '{settings.SPACY_MODEL}': {exc}. "
                f"Run: python -m spacy download {settings.SPACY_MODEL}"
            )
            raise RuntimeError(
                f"SpaCy model '{settings.SPACY_MODEL}' not found. "
                f"Please install it: python -m spacy download {settings.SPACY_MODEL}"
            ) from exc

        # ── NLTK Resources ───────────────────────────────────────────
        try:
            self.lemmatizer = WordNetLemmatizer()
            self.nltk_stopwords: Set[str] = set(stopwords.words("english"))
        except LookupError as exc:
            logger.error(f"NLTK resource missing: {exc}")
            raise RuntimeError(
                "Required NLTK resources not found. "
                "Download them: nltk.download('stopwords'), nltk.download('wordnet')"
            ) from exc

        # ── Build combined stopword set ──────────────────────────────
        self.custom_stopwords: Set[str] = set(
            word.lower() for word in settings.CUSTOM_STOPWORDS
        )
        self.all_stopwords: Set[str] = self.nltk_stopwords | self.custom_stopwords

        # ── Build skills lookup set (lowercase) ─────────────────────
        self.skills_dictionary: Set[str] = set(
            skill.lower().strip() for skill in settings.TECHNICAL_SKILLS_DICTIONARY
        )

        # ── Build experience and education keyword sets ──────────────
        self.experience_keywords: Set[str] = set(
            kw.lower().strip() for kw in settings.EXPERIENCE_KEYWORDS
        )
        self.education_keywords: Set[str] = set(
            kw.lower().strip() for kw in settings.EDUCATION_KEYWORDS
        )

        # ── Pre-compile regex patterns ───────────────────────────────
        # Matches patterns like "5+ years", "3-5 years", "10 yrs"
        self.years_exp_pattern = re.compile(
            r"(\d+)\s*[\+\-]?\s*(?:to\s+\d+\s+)?(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)?",
            re.IGNORECASE,
        )

        # Matches degree patterns like "B.S.", "Bachelor of Science", "M.Tech"
        self.degree_pattern = re.compile(
            r"\b(?:b\.?s\.?|b\.?a\.?|b\.?e\.?|b\.?tech\.?|m\.?s\.?|m\.?a\.?|m\.?e\.?"
            r"|m\.?tech\.?|m\.?b\.?a\.?|ph\.?d\.?|bachelor|master|doctorate|associate"
            r"|diploma|certificate)\b",
            re.IGNORECASE,
        )

        logger.info("NLP Pipeline initialized successfully.")

    @property
    def is_model_loaded(self) -> bool:
        """Check if the SpaCy model is loaded and ready."""
        return self.nlp is not None

    def process_text(self, text: str) -> Dict[str, object]:
        """
        Run the full NLP pipeline on a text document.

        Args:
            text: Raw text content (from PDF extraction or JD input).

        Returns:
            Dictionary containing:
              - cleaned_text: Normalized, lemmatized text
              - tokens: List of processed tokens
              - extracted_skills: Set of identified technical skills
              - experience_keywords: Set of experience-related keywords
              - education_keywords: Set of education-related keywords
              - entities: List of named entities (SpaCy NER)
              - years_of_experience: Extracted numeric years if found
              - word_count: Total word count of original text
        """
        if not text or not text.strip():
            logger.warning("Empty text provided to NLP pipeline.")
            return {
                "cleaned_text": "",
                "tokens": [],
                "extracted_skills": set(),
                "experience_keywords": set(),
                "education_keywords": set(),
                "entities": [],
                "years_of_experience": 0,
                "word_count": 0,
            }

        try:
            # Step 1: Normalize text
            normalized = self._normalize_text(text)

            # Step 2: Extract years of experience via regex (before tokenization)
            years_exp = self._extract_years_of_experience(normalized)

            # Step 3: SpaCy NER processing
            entities = self._extract_entities(normalized)

            # Step 4: Tokenize and lemmatize
            tokens = self._tokenize_and_lemmatize(normalized)

            # Step 5: Remove stopwords
            filtered_tokens = self._remove_stopwords(tokens)

            # Step 6: Extract technical skills via dictionary matching
            extracted_skills = self._extract_skills_from_text(normalized, filtered_tokens)

            # Step 7: Extract experience keywords
            exp_keywords = self._extract_keyword_category(
                normalized, filtered_tokens, self.experience_keywords
            )

            # Step 8: Extract education keywords
            edu_keywords = self._extract_keyword_category(
                normalized, filtered_tokens, self.education_keywords
            )

            # Build cleaned text from filtered tokens
            cleaned_text = " ".join(filtered_tokens)

            return {
                "cleaned_text": cleaned_text,
                "tokens": filtered_tokens,
                "extracted_skills": extracted_skills,
                "experience_keywords": exp_keywords,
                "education_keywords": edu_keywords,
                "entities": entities,
                "years_of_experience": years_exp,
                "word_count": len(text.split()),
            }

        except Exception as exc:
            logger.error(
                f"NLP pipeline processing error: {exc}\n{traceback.format_exc()}"
            )
            # Return gracefully degraded result rather than crashing
            return {
                "cleaned_text": text.lower(),
                "tokens": text.lower().split(),
                "extracted_skills": set(),
                "experience_keywords": set(),
                "education_keywords": set(),
                "entities": [],
                "years_of_experience": 0,
                "word_count": len(text.split()),
            }

    def _normalize_text(self, text: str) -> str:
        """
        Normalize raw text for consistent downstream processing.

        - Converts to lowercase
        - Normalizes Unicode characters
        - Removes URLs, email addresses, phone numbers
        - Collapses whitespace
        """
        # Lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(
            r"https?://\S+|www\.\S+",
            " ",
            text,
        )

        # Remove email addresses
        text = re.sub(
            r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            " ",
            text,
        )

        # Remove phone numbers (various formats)
        text = re.sub(
            r"[\+]?[\d]{1,3}[-.\s]?[\(]?[\d]{1,4}[\)]?[-.\s]?[\d]{1,4}[-.\s]?[\d]{1,9}",
            " ",
            text,
        )

        # Remove special characters but keep hyphens and periods within words
        # (e.g., "node.js", "ci/cd", "c++", "c#")
        text = re.sub(r"[^\w\s\.\+\#\/\-]", " ", text)

        # Collapse multiple whitespace
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def _tokenize_and_lemmatize(self, text: str) -> List[str]:
        """
        Tokenize text into words and apply lemmatization.

        Uses NLTK's word_tokenize for robust tokenization and
        WordNetLemmatizer for morphological normalization.

        Args:
            text: Normalized text string.

        Returns:
            List of lemmatized tokens.
        """
        try:
            raw_tokens = word_tokenize(text)
        except Exception as tok_err:
            logger.warning(f"NLTK tokenization failed: {tok_err}. Using simple split.")
            raw_tokens = text.split()

        lemmatized: List[str] = []
        for token in raw_tokens:
            # Skip very short tokens and pure punctuation
            if len(token) < 2 and not token.isalpha():
                continue

            # Skip pure numbers (but keep tokens like "c++", "h2o")
            if token.isdigit():
                continue

            # Lemmatize
            try:
                # Try verb lemmatization first, then noun
                lemma = self.lemmatizer.lemmatize(token, pos="v")
                if lemma == token:
                    lemma = self.lemmatizer.lemmatize(token, pos="n")
                lemmatized.append(lemma)
            except Exception:
                lemmatized.append(token)

        return lemmatized

    def _remove_stopwords(self, tokens: List[str]) -> List[str]:
        """
        Remove standard and custom stopwords from token list.

        Args:
            tokens: List of lemmatized tokens.

        Returns:
            Filtered token list with stopwords removed.
        """
        return [
            token for token in tokens
            if token.lower() not in self.all_stopwords and len(token) > 1
        ]

    def _extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extract named entities using SpaCy's NER model.

        Focuses on entities relevant to resume screening:
        ORG (companies), GPE (locations), DATE, PERSON.

        Args:
            text: Normalized text string.

        Returns:
            List of entity dictionaries with 'text' and 'label' keys.
        """
        try:
            # Limit text length for SpaCy to avoid memory issues
            truncated = text[:100000] if len(text) > 100000 else text
            doc = self.nlp(truncated)

            entities: List[Dict[str, str]] = []
            seen: Set[str] = set()

            for ent in doc.ents:
                # De-duplicate entities
                key = f"{ent.text.strip().lower()}|{ent.label_}"
                if key not in seen and len(ent.text.strip()) > 1:
                    seen.add(key)
                    entities.append({
                        "text": ent.text.strip(),
                        "label": ent.label_,
                    })

            return entities

        except Exception as exc:
            logger.warning(f"SpaCy NER extraction failed: {exc}")
            return []

    def _extract_skills_from_text(
        self, normalized_text: str, tokens: List[str]
    ) -> Set[str]:
        """
        Extract technical skills using multi-strategy matching:
          1. Exact multi-word phrase matching against skills dictionary
          2. Single-token matching against skills dictionary
          3. SpaCy NER-based entity matching (for ORG entities that may be tools)

        Args:
            normalized_text: Full normalized text for phrase matching.
            tokens: List of processed tokens for single-word matching.

        Returns:
            Set of matched technical skills.
        """
        found_skills: Set[str] = set()

        # Strategy 1: Multi-word phrase matching
        # Sort by length descending to match longer phrases first
        sorted_skills = sorted(self.skills_dictionary, key=len, reverse=True)
        for skill in sorted_skills:
            if " " in skill or "." in skill or "/" in skill or "+" in skill or "#" in skill:
                # Multi-word or special character skill — search in full text
                # Use word boundary matching for accuracy
                pattern = re.escape(skill)
                if re.search(r"(?:^|\s|/)" + pattern + r"(?:\s|$|/|,|\.)", normalized_text):
                    found_skills.add(skill)

        # Strategy 2: Single-token matching
        token_set = set(tokens)
        for token in token_set:
            if token in self.skills_dictionary:
                found_skills.add(token)

        # Strategy 3: Bigram matching from tokens
        if len(tokens) >= 2:
            for i in range(len(tokens) - 1):
                bigram = f"{tokens[i]} {tokens[i + 1]}"
                if bigram in self.skills_dictionary:
                    found_skills.add(bigram)

        return found_skills

    def _extract_keyword_category(
        self,
        normalized_text: str,
        tokens: List[str],
        keyword_set: Set[str],
    ) -> Set[str]:
        """
        Generic keyword extraction for a given category (experience/education).

        Args:
            normalized_text: Full normalized text.
            tokens: Processed tokens.
            keyword_set: Set of keywords to match against.

        Returns:
            Set of matched keywords.
        """
        found: Set[str] = set()

        # Check full text for multi-word keywords
        for keyword in keyword_set:
            if " " in keyword:
                if keyword in normalized_text:
                    found.add(keyword)
            else:
                if keyword in set(tokens):
                    found.add(keyword)

        return found

    def _extract_years_of_experience(self, text: str) -> int:
        """
        Extract the maximum years of experience mentioned in text.

        Parses patterns like "5+ years of experience", "3-5 years",
        "10 yrs exp" and returns the highest number found.

        Args:
            text: Normalized text string.

        Returns:
            Maximum years of experience found, or 0 if none detected.
        """
        try:
            matches = self.years_exp_pattern.findall(text)
            if matches:
                years = [int(y) for y in matches if y.isdigit()]
                return max(years) if years else 0
            return 0
        except Exception as exc:
            logger.debug(f"Years of experience extraction error: {exc}")
            return 0


# Module-level singleton
nlp_pipeline = NLPPipeline()

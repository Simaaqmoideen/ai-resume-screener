"""
Weighted Scoring Engine for Candidate Ranking.

Implements a composite scoring algorithm that combines three
distinct similarity metrics with configurable weights:

  ┌──────────────────────────────┬────────┬─────────────────────────────────┐
  │ Component                    │ Weight │ Method                          │
  ├──────────────────────────────┼────────┼─────────────────────────────────┤
  │ Technical Skills Match       │  50%   │ Jaccard similarity on skill sets│
  │ Contextual Similarity        │  30%   │ Cosine similarity on TF-IDF    │
  │ Experience Relevance         │  20%   │ Keyword overlap + years match   │
  └──────────────────────────────┴────────┴─────────────────────────────────┘

Each component scores 0-100, and the weighted composite yields
the final overall score (0-100).
"""

from __future__ import annotations

import traceback
from typing import Any, Dict, List, Set, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.config import logger, settings


class ScoringEngine:
    """
    Computes weighted composite scores for candidate resumes
    against a job description.
    """

    def __init__(self) -> None:
        """Initialize scoring weights from configuration."""
        self.weight_technical: float = settings.WEIGHT_TECHNICAL_SKILLS
        self.weight_contextual: float = settings.WEIGHT_CONTEXTUAL_SIMILARITY
        self.weight_experience: float = settings.WEIGHT_EXPERIENCE_RELEVANCE

        # Validate weights sum to 1.0
        total_weight = (
            self.weight_technical + self.weight_contextual + self.weight_experience
        )
        if abs(total_weight - 1.0) > 0.001:
            logger.warning(
                f"Scoring weights sum to {total_weight:.3f}, not 1.0. "
                f"Normalizing weights."
            )
            self.weight_technical /= total_weight
            self.weight_contextual /= total_weight
            self.weight_experience /= total_weight

    def compute_scores(
        self,
        jd_data: Dict[str, Any],
        resume_data_list: List[Dict[str, Any]],
        jd_vector: np.ndarray,
        resume_vectors: np.ndarray,
    ) -> List[Dict[str, Any]]:
        """
        Compute composite scores for all candidate resumes.

        Args:
            jd_data: Processed NLP data for the job description, containing
                     'extracted_skills', 'experience_keywords', 'education_keywords',
                     'years_of_experience'.
            resume_data_list: List of processed NLP data dicts for each resume.
            jd_vector: TF-IDF vector for the job description (1, n_features).
            resume_vectors: TF-IDF matrix for resumes (n_resumes, n_features).

        Returns:
            List of score dictionaries (one per resume), each containing:
              - technical_skills_score (0-100)
              - contextual_similarity_score (0-100)
              - experience_relevance_score (0-100)
              - overall_score (0-100)
              - matched_keywords
              - missing_keywords
        """
        jd_skills: Set[str] = set(jd_data.get("extracted_skills", set()))
        jd_exp_keywords: Set[str] = set(jd_data.get("experience_keywords", set()))
        jd_edu_keywords: Set[str] = set(jd_data.get("education_keywords", set()))
        jd_years: int = jd_data.get("years_of_experience", 0)

        results: List[Dict[str, Any]] = []

        for idx, resume_data in enumerate(resume_data_list):
            try:
                # ── Component 1: Technical Skills Match ──────────────
                tech_score, matched, missing = self._compute_technical_skills_score(
                    jd_skills=jd_skills,
                    resume_skills=set(resume_data.get("extracted_skills", set())),
                )

                # ── Component 2: Contextual Similarity ───────────────
                context_score = self._compute_contextual_similarity(
                    jd_vector=jd_vector,
                    resume_vector=resume_vectors[idx : idx + 1],
                )

                # ── Component 3: Experience Relevance ────────────────
                exp_score = self._compute_experience_relevance(
                    jd_exp_keywords=jd_exp_keywords,
                    jd_edu_keywords=jd_edu_keywords,
                    jd_years=jd_years,
                    resume_exp_keywords=set(resume_data.get("experience_keywords", set())),
                    resume_edu_keywords=set(resume_data.get("education_keywords", set())),
                    resume_years=resume_data.get("years_of_experience", 0),
                )

                # ── Weighted Composite ───────────────────────────────
                overall = (
                    self.weight_technical * tech_score
                    + self.weight_contextual * context_score
                    + self.weight_experience * exp_score
                )

                # Clamp to 0-100 range
                overall = max(0.0, min(100.0, overall))

                results.append({
                    "technical_skills_score": round(tech_score, 2),
                    "contextual_similarity_score": round(context_score, 2),
                    "experience_relevance_score": round(exp_score, 2),
                    "overall_score": round(overall, 2),
                    "matched_keywords": sorted(list(matched)),
                    "missing_keywords": sorted(list(missing)),
                })

            except Exception as exc:
                logger.error(
                    f"Scoring failed for resume index {idx}: {exc}\n"
                    f"{traceback.format_exc()}"
                )
                # Return zero scores rather than failing the entire batch
                results.append({
                    "technical_skills_score": 0.0,
                    "contextual_similarity_score": 0.0,
                    "experience_relevance_score": 0.0,
                    "overall_score": 0.0,
                    "matched_keywords": [],
                    "missing_keywords": sorted(list(jd_skills)),
                })

        return results

    def _compute_technical_skills_score(
        self,
        jd_skills: Set[str],
        resume_skills: Set[str],
    ) -> Tuple[float, Set[str], Set[str]]:
        """
        Compute technical skills match score using a modified Jaccard
        coefficient weighted toward the JD's required skills.

        The score measures what percentage of the JD's required skills
        appear in the resume. This is directional — we care more about
        covering JD requirements than about extra resume skills.

        Formula: score = (|JD ∩ Resume| / |JD|) × 100

        Args:
            jd_skills: Skills extracted from the job description.
            resume_skills: Skills extracted from the candidate's resume.

        Returns:
            Tuple of (score_0_to_100, matched_skills, missing_skills).
        """
        if not jd_skills:
            # If JD has no extractable skills, give a neutral score
            logger.debug("JD has no extractable skills. Assigning neutral tech score.")
            return 50.0, set(), set()

        # Normalize for case-insensitive comparison
        jd_normalized = {s.lower().strip() for s in jd_skills}
        resume_normalized = {s.lower().strip() for s in resume_skills}

        matched = jd_normalized & resume_normalized
        missing = jd_normalized - resume_normalized

        # Directional Jaccard: what fraction of JD skills does the resume cover?
        coverage = len(matched) / len(jd_normalized)

        # Apply a slight boost for resumes that have additional relevant skills
        # beyond what the JD asks for (shows breadth)
        extra_skills = resume_normalized - jd_normalized
        breadth_bonus = min(len(extra_skills) * 0.5, 10.0)  # Cap at +10 points

        score = (coverage * 100.0) + breadth_bonus
        score = min(100.0, score)

        logger.debug(
            f"Tech Skills: {len(matched)}/{len(jd_normalized)} matched, "
            f"breadth bonus: {breadth_bonus:.1f}, score: {score:.2f}"
        )

        return score, matched, missing

    def _compute_contextual_similarity(
        self,
        jd_vector: np.ndarray,
        resume_vector: np.ndarray,
    ) -> float:
        """
        Compute TF-IDF cosine similarity between the JD and a resume.

        Cosine similarity measures the angular similarity between two
        document vectors, ranging from 0 (orthogonal / no similarity)
        to 1 (identical direction / perfect similarity).

        We scale the raw cosine score to 0-100 for consistent reporting.

        Args:
            jd_vector: TF-IDF vector for the job description.
            resume_vector: TF-IDF vector for the candidate resume.

        Returns:
            Contextual similarity score (0-100).
        """
        try:
            # Handle zero vectors (empty documents)
            if np.all(jd_vector == 0) or np.all(resume_vector == 0):
                logger.debug("One or both vectors are zero. Returning 0 similarity.")
                return 0.0

            # Compute cosine similarity
            similarity_matrix = cosine_similarity(jd_vector, resume_vector)
            raw_score = float(similarity_matrix[0][0])

            # Scale to 0-100
            # Raw cosine similarity for text documents typically ranges 0.0 - 0.5
            # We apply a scaling factor to spread scores across the full range
            scaled_score = min(100.0, raw_score * 100.0)

            logger.debug(
                f"Contextual Similarity: raw cosine = {raw_score:.4f}, "
                f"scaled = {scaled_score:.2f}"
            )

            return scaled_score

        except Exception as exc:
            logger.error(f"Cosine similarity computation failed: {exc}")
            return 0.0

    def _compute_experience_relevance(
        self,
        jd_exp_keywords: Set[str],
        jd_edu_keywords: Set[str],
        jd_years: int,
        resume_exp_keywords: Set[str],
        resume_edu_keywords: Set[str],
        resume_years: int,
    ) -> float:
        """
        Compute experience relevance score from multiple signals:
          1. Experience keyword overlap (40% of this component)
          2. Education keyword overlap (30% of this component)
          3. Years of experience match (30% of this component)

        Args:
            jd_exp_keywords: Experience keywords from the JD.
            jd_edu_keywords: Education keywords from the JD.
            jd_years: Required years of experience from JD.
            resume_exp_keywords: Experience keywords from the resume.
            resume_edu_keywords: Education keywords from the resume.
            resume_years: Years of experience from the resume.

        Returns:
            Experience relevance score (0-100).
        """
        # ── Sub-component 1: Experience keyword overlap ──────────────
        if jd_exp_keywords:
            exp_overlap = len(jd_exp_keywords & resume_exp_keywords) / len(jd_exp_keywords)
        else:
            # If JD doesn't specify experience keywords, give credit for
            # having any experience-related content
            exp_overlap = min(len(resume_exp_keywords) / 5.0, 1.0) if resume_exp_keywords else 0.5

        # ── Sub-component 2: Education keyword overlap ───────────────
        if jd_edu_keywords:
            edu_overlap = len(jd_edu_keywords & resume_edu_keywords) / len(jd_edu_keywords)
        else:
            edu_overlap = min(len(resume_edu_keywords) / 3.0, 1.0) if resume_edu_keywords else 0.5

        # ── Sub-component 3: Years of experience match ───────────────
        if jd_years > 0:
            if resume_years >= jd_years:
                years_score = 1.0
            elif resume_years > 0:
                years_score = resume_years / jd_years
            else:
                years_score = 0.3  # Some credit if years aren't extractable
        else:
            # JD doesn't specify years — give a neutral-to-positive score
            years_score = 0.7 if resume_years > 0 else 0.5

        # ── Combine sub-components ───────────────────────────────────
        score = (
            0.40 * exp_overlap * 100.0
            + 0.30 * edu_overlap * 100.0
            + 0.30 * years_score * 100.0
        )

        score = max(0.0, min(100.0, score))

        logger.debug(
            f"Experience Relevance: exp_overlap={exp_overlap:.2f}, "
            f"edu_overlap={edu_overlap:.2f}, years_score={years_score:.2f}, "
            f"total={score:.2f}"
        )

        return score


# Module-level singleton
scoring_engine = ScoringEngine()

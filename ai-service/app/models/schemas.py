"""
Pydantic Request/Response Models for the AI/NLP Microservice.

Defines strictly-typed schemas for all API inputs and outputs,
ensuring data validation, serialization, and comprehensive
API documentation via OpenAPI/Swagger.
"""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════════
# RESPONSE MODELS
# ═══════════════════════════════════════════════════════════════════════


class ScoreBreakdown(BaseModel):
    """Granular breakdown of scoring components for a single candidate."""

    technical_skills_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Score for technical skills match (0-100). Weight: 50%.",
    )
    contextual_similarity_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="TF-IDF cosine similarity score (0-100). Weight: 30%.",
    )
    experience_relevance_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Experience and seniority relevance score (0-100). Weight: 20%.",
    )


class CandidateResult(BaseModel):
    """Complete analysis result for a single candidate resume."""

    rank: int = Field(
        ...,
        ge=1,
        description="Rank position (1 = best match).",
    )
    candidate_name: str = Field(
        ...,
        description="Candidate name extracted from the filename.",
    )
    filename: str = Field(
        ...,
        description="Original filename of the uploaded resume.",
    )
    overall_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Weighted composite score (0-100).",
    )
    score_breakdown: ScoreBreakdown = Field(
        ...,
        description="Detailed per-category score breakdown.",
    )
    matched_keywords: List[str] = Field(
        default_factory=list,
        description="Technical skills and keywords found in both resume and JD.",
    )
    missing_keywords: List[str] = Field(
        default_factory=list,
        description="Required skills from the JD that are NOT found in the resume.",
    )
    extracted_skills: List[str] = Field(
        default_factory=list,
        description="All technical skills extracted from the resume.",
    )
    experience_keywords: List[str] = Field(
        default_factory=list,
        description="Experience-related keywords found in the resume.",
    )
    education_keywords: List[str] = Field(
        default_factory=list,
        description="Education-related keywords found in the resume.",
    )
    resume_word_count: int = Field(
        ...,
        ge=0,
        description="Total word count of the extracted resume text.",
    )


class RankingResponse(BaseModel):
    """Top-level API response containing all ranked candidates."""

    success: bool = Field(
        ...,
        description="Whether the ranking operation succeeded.",
    )
    message: str = Field(
        ...,
        description="Human-readable status message.",
    )
    total_candidates: int = Field(
        ...,
        ge=0,
        description="Total number of candidates processed.",
    )
    job_description_skills: List[str] = Field(
        default_factory=list,
        description="Skills extracted from the job description.",
    )
    candidates: List[CandidateResult] = Field(
        default_factory=list,
        description="Ranked list of candidate results, ordered by overall score descending.",
    )


class ErrorDetail(BaseModel):
    """Structured error detail for failed operations."""

    filename: Optional[str] = Field(
        None,
        description="The filename associated with the error, if applicable.",
    )
    error: str = Field(
        ...,
        description="Human-readable error description.",
    )


class ErrorResponse(BaseModel):
    """Standard error response payload."""

    success: bool = Field(
        default=False,
        description="Always false for error responses.",
    )
    message: str = Field(
        ...,
        description="High-level error message.",
    )
    errors: List[ErrorDetail] = Field(
        default_factory=list,
        description="List of individual error details.",
    )


class HealthResponse(BaseModel):
    """Health check response payload."""

    status: str = Field(
        ...,
        description="Service health status.",
    )
    service: str = Field(
        ...,
        description="Service identifier.",
    )
    version: str = Field(
        ...,
        description="Service version.",
    )
    nlp_model_loaded: bool = Field(
        ...,
        description="Whether the SpaCy NLP model is loaded and ready.",
    )

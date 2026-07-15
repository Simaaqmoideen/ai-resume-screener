"""
API v1 Endpoints for the AI/NLP Microservice.

Provides:
  - POST /api/v1/rank-resumes  : Main endpoint for resume ranking
  - GET  /api/v1/health        : Service health check

The rank-resumes endpoint accepts multipart form data containing
PDF resume files and a job description text field, processes them
through the full NLP pipeline, and returns ranked candidates with
granular score breakdowns.
"""

from __future__ import annotations

import os
import traceback
import time
from typing import List

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import logger, settings
from app.models.schemas import (
    CandidateResult,
    ErrorResponse,
    HealthResponse,
    RankingResponse,
    ScoreBreakdown,
)
from app.services.nlp_pipeline import nlp_pipeline
from app.services.pdf_extractor import pdf_extractor
from app.services.scoring_engine import scoring_engine
from app.services.vectorizer import TextVectorizer


router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service Health Check",
    description="Returns the health status of the AI/NLP microservice.",
)
async def health_check() -> HealthResponse:
    """Check if the service and its NLP models are operational."""
    return HealthResponse(
        status="healthy",
        service=settings.APP_TITLE,
        version=settings.APP_VERSION,
        nlp_model_loaded=nlp_pipeline.is_model_loaded,
    )


@router.post(
    "/rank-resumes",
    response_model=RankingResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid input"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal processing error"},
    },
    summary="Rank Resumes Against a Job Description",
    description=(
        "Upload PDF resume files and a job description text. "
        "The service extracts text from PDFs, runs NLP analysis, "
        "and returns candidates ranked by weighted composite scores."
    ),
)
async def rank_resumes(
    resumes: List[UploadFile] = File(
        ...,
        description="PDF resume files to analyze (max 20 files, 10MB each).",
    ),
    job_description: str = Form(
        ...,
        description="The job description text to match resumes against.",
    ),
) -> RankingResponse:
    """
    Main resume ranking endpoint.

    Processing pipeline:
      1. Validate uploaded files (type, size, count)
      2. Extract text from each PDF
      3. Run NLP pipeline on JD and all resumes
      4. Vectorize all documents via TF-IDF
      5. Compute weighted composite scores
      6. Rank and return results
    """
    start_time = time.time()
    logger.info(
        f"Received ranking request: {len(resumes)} resume(s), "
        f"JD length = {len(job_description)} chars."
    )

    # ════════════════════════════════════════════════════════════════
    # STEP 1: Input Validation
    # ════════════════════════════════════════════════════════════════

    # Validate file count
    if len(resumes) > settings.MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Too many files. Maximum allowed: {settings.MAX_FILES}. "
            f"Received: {len(resumes)}.",
        )

    if len(resumes) == 0:
        raise HTTPException(
            status_code=400,
            detail="No resume files were uploaded.",
        )

    # Validate job description
    job_description = job_description.strip()
    if not job_description:
        raise HTTPException(
            status_code=400,
            detail="Job description text is empty.",
        )

    if len(job_description) < 20:
        raise HTTPException(
            status_code=400,
            detail="Job description is too short. Please provide at least 20 characters.",
        )

    # ════════════════════════════════════════════════════════════════
    # STEP 2: PDF Text Extraction
    # ════════════════════════════════════════════════════════════════

    extracted_resumes: List[dict] = []
    extraction_errors: List[dict] = []

    for upload_file in resumes:
        filename = upload_file.filename or "unknown.pdf"

        # Validate file extension
        _, ext = os.path.splitext(filename)
        if ext.lower() not in settings.ALLOWED_EXTENSIONS:
            extraction_errors.append({
                "filename": filename,
                "error": f"Invalid file type '{ext}'. Only PDF files are accepted.",
            })
            continue

        try:
            # Read file bytes
            file_bytes = await upload_file.read()

            # Validate file size
            if len(file_bytes) > settings.MAX_FILE_SIZE_BYTES:
                extraction_errors.append({
                    "filename": filename,
                    "error": (
                        f"File size ({len(file_bytes) / (1024 * 1024):.2f} MB) "
                        f"exceeds the {settings.MAX_FILE_SIZE_MB} MB limit."
                    ),
                })
                continue

            # Extract text
            raw_text = pdf_extractor.extract_text(file_bytes, filename)

            if not raw_text.strip():
                extraction_errors.append({
                    "filename": filename,
                    "error": (
                        "No text could be extracted from this PDF. "
                        "The file may be a scanned image without OCR."
                    ),
                })
                continue

            # Derive candidate name from filename
            candidate_name = _extract_candidate_name(filename)

            extracted_resumes.append({
                "filename": filename,
                "candidate_name": candidate_name,
                "raw_text": raw_text,
            })

        except ValueError as val_err:
            extraction_errors.append({
                "filename": filename,
                "error": str(val_err),
            })
        except Exception as exc:
            logger.error(
                f"Unexpected error processing '{filename}': {exc}\n"
                f"{traceback.format_exc()}"
            )
            extraction_errors.append({
                "filename": filename,
                "error": f"Unexpected processing error: {str(exc)}",
            })

    # If no resumes could be extracted, return error
    if not extracted_resumes:
        error_msg = "No resumes could be processed successfully."
        if extraction_errors:
            error_details = "; ".join(
                f"{e['filename']}: {e['error']}" for e in extraction_errors
            )
            error_msg += f" Errors: {error_details}"

        raise HTTPException(status_code=400, detail=error_msg)

    logger.info(
        f"Text extraction complete: {len(extracted_resumes)} successful, "
        f"{len(extraction_errors)} failed."
    )

    # ════════════════════════════════════════════════════════════════
    # STEP 3: NLP Processing
    # ════════════════════════════════════════════════════════════════

    try:
        # Process job description
        jd_nlp_data = nlp_pipeline.process_text(job_description)
        logger.info(
            f"JD NLP complete: {len(jd_nlp_data['extracted_skills'])} skills extracted, "
            f"{len(jd_nlp_data['tokens'])} tokens."
        )

        # Process all resumes
        resume_nlp_data_list: List[dict] = []
        for resume_info in extracted_resumes:
            resume_nlp = nlp_pipeline.process_text(resume_info["raw_text"])
            resume_nlp_data_list.append(resume_nlp)
            logger.debug(
                f"[{resume_info['filename']}] NLP complete: "
                f"{len(resume_nlp['extracted_skills'])} skills, "
                f"{resume_nlp['years_of_experience']} years exp."
            )

    except Exception as exc:
        logger.error(f"NLP processing failed: {exc}\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"NLP processing failed: {str(exc)}",
        )

    # ════════════════════════════════════════════════════════════════
    # STEP 4: TF-IDF Vectorization
    # ════════════════════════════════════════════════════════════════

    try:
        # Create a fresh vectorizer for each request to avoid state leakage
        vectorizer = TextVectorizer()

        jd_vector, resume_vectors = vectorizer.vectorize_documents(
            job_description_text=jd_nlp_data["cleaned_text"],
            resume_texts=[
                nlp_data["cleaned_text"] for nlp_data in resume_nlp_data_list
            ],
        )

    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as exc:
        logger.error(f"Vectorization failed: {exc}\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Text vectorization failed: {str(exc)}",
        )

    # ════════════════════════════════════════════════════════════════
    # STEP 5: Scoring
    # ════════════════════════════════════════════════════════════════

    try:
        score_results = scoring_engine.compute_scores(
            jd_data=jd_nlp_data,
            resume_data_list=resume_nlp_data_list,
            jd_vector=jd_vector,
            resume_vectors=resume_vectors,
        )
    except Exception as exc:
        logger.error(f"Scoring failed: {exc}\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Scoring computation failed: {str(exc)}",
        )

    # ════════════════════════════════════════════════════════════════
    # STEP 6: Build Ranked Response
    # ════════════════════════════════════════════════════════════════

    # Build raw score dicts first, sort them, then construct validated Pydantic models
    # with correct rank values to avoid rank=0 failing the >= 1 validator.
    raw_candidates = []
    for resume_info, nlp_data, scores in zip(
        extracted_resumes, resume_nlp_data_list, score_results
    ):
        raw_candidates.append({
            "resume_info": resume_info,
            "nlp_data": nlp_data,
            "scores": scores,
        })

    # Sort by overall score descending before building Pydantic models
    raw_candidates.sort(key=lambda c: c["scores"]["overall_score"], reverse=True)

    # Now construct CandidateResult with correct rank (1-indexed) from the start
    candidate_results: List[CandidateResult] = []
    for rank, item in enumerate(raw_candidates, start=1):
        resume_info = item["resume_info"]
        nlp_data = item["nlp_data"]
        scores = item["scores"]
        candidate_results.append(
            CandidateResult(
                rank=rank,
                candidate_name=resume_info["candidate_name"],
                filename=resume_info["filename"],
                overall_score=scores["overall_score"],
                score_breakdown=ScoreBreakdown(
                    technical_skills_score=scores["technical_skills_score"],
                    contextual_similarity_score=scores["contextual_similarity_score"],
                    experience_relevance_score=scores["experience_relevance_score"],
                ),
                matched_keywords=scores["matched_keywords"],
                missing_keywords=scores["missing_keywords"],
                extracted_skills=sorted(list(nlp_data["extracted_skills"])),
                experience_keywords=sorted(list(nlp_data["experience_keywords"])),
                education_keywords=sorted(list(nlp_data["education_keywords"])),
                resume_word_count=nlp_data["word_count"],
            )
        )

    elapsed = time.time() - start_time
    logger.info(
        f"Ranking complete in {elapsed:.2f}s. "
        f"Top candidate: {candidate_results[0].candidate_name} "
        f"({candidate_results[0].overall_score:.1f}%)"
        if candidate_results
        else "No candidates."
    )

    return RankingResponse(
        success=True,
        message=(
            f"Successfully ranked {len(candidate_results)} candidate(s) "
            f"in {elapsed:.2f} seconds."
        ),
        total_candidates=len(candidate_results),
        job_description_skills=sorted(list(jd_nlp_data["extracted_skills"])),
        candidates=candidate_results,
    )


def _extract_candidate_name(filename: str) -> str:
    """
    Extract a human-readable candidate name from a filename.

    Handles common naming patterns:
      - "John_Doe_Resume.pdf" → "John Doe"
      - "jane-doe-cv.pdf" → "Jane Doe"
      - "resume_john_doe_2024.pdf" → "John Doe"
      - "JohnDoe.pdf" → "John Doe"

    Args:
        filename: Original uploaded filename.

    Returns:
        Extracted candidate name or cleaned filename as fallback.
    """
    # Remove extension
    name = os.path.splitext(filename)[0]

    # Remove common suffixes/prefixes
    noise_words = [
        "resume", "cv", "curriculum", "vitae", "application",
        "cover", "letter", "2024", "2025", "2026", "final",
        "updated", "latest", "new", "copy", "v2", "v3",
    ]

    # Replace separators with spaces
    name = name.replace("_", " ").replace("-", " ").replace(".", " ")

    # Split into parts
    parts = name.split()

    # Remove noise words (case-insensitive)
    cleaned_parts = [
        part for part in parts
        if part.lower() not in noise_words and not part.isdigit()
    ]

    if cleaned_parts:
        # Title-case each part
        result = " ".join(part.capitalize() for part in cleaned_parts)
    else:
        # Fallback to original filename without extension
        result = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()

    return result.strip()

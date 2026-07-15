export interface ScoreBreakdown {
  technical_skills_score: number;
  contextual_similarity_score: number;
  experience_relevance_score: number;
}

export interface CandidateResult {
  rank: number;
  candidate_name: string;
  filename: string;
  overall_score: number;
  score_breakdown: ScoreBreakdown;
  matched_keywords: string[];
  missing_keywords: string[];
  extracted_skills: string[];
  experience_keywords: string[];
  education_keywords: string[];
  resume_word_count: number;
}

export interface AnalysisResponse {
  success: boolean;
  message: string;
  data?: {
    jobContextId: string;
    analysisResultId: string;
    totalCandidates: number;
    jobDescriptionSkills: string[];
    candidates: CandidateResult[];
  };
  details?: any;
}

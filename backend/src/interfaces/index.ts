import { Document, Types } from 'mongoose';

export interface IScoreBreakdown {
  technical_skills_score: number;
  contextual_similarity_score: number;
  experience_relevance_score: number;
}

export interface ICandidateResult {
  rank: number;
  candidate_name: string;
  filename: string;
  overall_score: number;
  score_breakdown: IScoreBreakdown;
  matched_keywords: string[];
  missing_keywords: string[];
  extracted_skills: string[];
  experience_keywords: string[];
  education_keywords: string[];
  resume_word_count: number;
}

export interface IJobContext extends Document {
  jobTitle?: string;
  jobDescription: string;
  extractedSkills: string[];
  createdAt: Date;
  updatedAt: Date;
}

export interface ICandidate extends Document {
  jobContextId: Types.ObjectId;
  candidateName: string;
  filename: string;
  originalName: string;
  mimeType: string;
  size: number;
  createdAt: Date;
  updatedAt: Date;
}

export interface IAnalysisResult extends Document {
  jobContextId: Types.ObjectId;
  totalCandidates: number;
  candidates: ICandidateResult[];
  createdAt: Date;
  updatedAt: Date;
}

import mongoose, { Schema } from 'mongoose';
import { IAnalysisResult } from '../interfaces';

const ScoreBreakdownSchema = new Schema(
  {
    technical_skills_score: { type: Number, required: true },
    contextual_similarity_score: { type: Number, required: true },
    experience_relevance_score: { type: Number, required: true },
  },
  { _id: false }
);

const CandidateResultSchema = new Schema(
  {
    rank: { type: Number, required: true },
    candidate_name: { type: String, required: true },
    filename: { type: String, required: true },
    overall_score: { type: Number, required: true },
    score_breakdown: { type: ScoreBreakdownSchema, required: true },
    matched_keywords: [{ type: String }],
    missing_keywords: [{ type: String }],
    extracted_skills: [{ type: String }],
    experience_keywords: [{ type: String }],
    education_keywords: [{ type: String }],
    resume_word_count: { type: Number, required: true },
  },
  { _id: false }
);

const AnalysisResultSchema: Schema = new Schema(
  {
    jobContextId: {
      type: Schema.Types.ObjectId,
      ref: 'JobContext',
      required: true,
    },
    totalCandidates: {
      type: Number,
      required: true,
    },
    candidates: [CandidateResultSchema],
  },
  {
    timestamps: true,
  }
);

export const AnalysisResult = mongoose.model<IAnalysisResult>('AnalysisResult', AnalysisResultSchema);

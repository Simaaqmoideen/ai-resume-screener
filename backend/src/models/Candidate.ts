import mongoose, { Schema } from 'mongoose';
import { ICandidate } from '../interfaces';

const CandidateSchema: Schema = new Schema(
  {
    jobContextId: {
      type: Schema.Types.ObjectId,
      ref: 'JobContext',
      required: true,
    },
    candidateName: {
      type: String,
      required: true,
      trim: true,
    },
    filename: {
      type: String,
      required: true,
    },
    originalName: {
      type: String,
      required: true,
    },
    mimeType: {
      type: String,
      required: true,
    },
    size: {
      type: Number,
      required: true,
    },
  },
  {
    timestamps: true,
  }
);

export const Candidate = mongoose.model<ICandidate>('Candidate', CandidateSchema);

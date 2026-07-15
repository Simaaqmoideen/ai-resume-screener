import mongoose, { Schema } from 'mongoose';
import { IJobContext } from '../interfaces';

const JobContextSchema: Schema = new Schema(
  {
    jobTitle: {
      type: String,
      trim: true,
    },
    jobDescription: {
      type: String,
      required: true,
    },
    extractedSkills: {
      type: [String],
      default: [],
    },
  },
  {
    timestamps: true,
  }
);

export const JobContext = mongoose.model<IJobContext>('JobContext', JobContextSchema);

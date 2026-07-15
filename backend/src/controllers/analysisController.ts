import { Request, Response, NextFunction } from 'express';
import axios from 'axios';
import FormData from 'form-data';
import { config } from '../config/env';
import { logger } from '../utils/logger';
import { JobContext } from '../models/JobContext';
import { Candidate } from '../models/Candidate';
import { AnalysisResult } from '../models/AnalysisResult';
import { ICandidateResult } from '../interfaces';

export const rankResumes = async (req: Request, res: Response, next: NextFunction) => {
  try {
    const jobDescription = req.body.jobDescription;
    const files = req.files as Express.Multer.File[];

    // 1. Basic Validation
    if (!jobDescription) {
      return res.status(400).json({ success: false, message: 'Job description is required.' });
    }
    if (!files || files.length === 0) {
      return res.status(400).json({ success: false, message: 'At least one resume file is required.' });
    }
    if (files.length > config.maxFiles) {
      return res.status(400).json({ success: false, message: `Maximum ${config.maxFiles} files allowed.` });
    }

    logger.info(`Processing ${files.length} resumes for ranking...`);

    // 2. Prepare FormData to send to Python AI Service
    const formData = new FormData();
    formData.append('job_description', jobDescription);

    files.forEach((file) => {
      // Append each file with its original name and buffer
      formData.append('resumes', file.buffer, {
        filename: file.originalname,
        contentType: file.mimetype,
      });
    });

    // 3. Call Python AI Microservice
    logger.info(`Sending request to AI Service at ${config.aiServiceUrl}/api/v1/rank-resumes`);
    const aiResponse = await axios.post(`${config.aiServiceUrl}/api/v1/rank-resumes`, formData, {
      headers: {
        ...formData.getHeaders(),
      },
      // Increase timeout for heavy processing
      timeout: 120000, 
    });

    const aiData = aiResponse.data;
    
    if (!aiData.success) {
      throw new Error(aiData.message || 'AI processing failed');
    }

    // 4. Persist data to MongoDB
    // Create JobContext
    const jobContext = new JobContext({
      jobDescription,
      extractedSkills: aiData.job_description_skills || [],
    });
    await jobContext.save();

    // Create Candidates
    const candidatePromises = files.map(file => {
      // Find candidate name from AI response to keep it consistent
      const matchedCandidate = aiData.candidates.find((c: any) => c.filename === file.originalname);
      const cName = matchedCandidate ? matchedCandidate.candidate_name : file.originalname;

      const candidate = new Candidate({
        jobContextId: jobContext._id,
        candidateName: cName,
        filename: file.originalname,
        originalName: file.originalname,
        mimeType: file.mimetype,
        size: file.size,
      });
      return candidate.save();
    });
    await Promise.all(candidatePromises);

    // Create AnalysisResult
    const analysisResult = new AnalysisResult({
      jobContextId: jobContext._id,
      totalCandidates: aiData.total_candidates,
      candidates: aiData.candidates,
    });
    await analysisResult.save();

    logger.info(`Successfully ranked ${aiData.total_candidates} candidates and saved to database.`);

    // 5. Send response to frontend
    res.status(200).json({
      success: true,
      message: 'Resumes successfully ranked',
      data: {
        jobContextId: jobContext._id,
        analysisResultId: analysisResult._id,
        totalCandidates: aiData.total_candidates,
        jobDescriptionSkills: aiData.job_description_skills,
        candidates: aiData.candidates,
      }
    });

  } catch (error: any) {
    logger.error('Error in rankResumes controller:', error);
    
    // Handle Axios errors (errors from AI service)
    if (axios.isAxiosError(error) && error.response) {
      return res.status(error.response.status).json({
        success: false,
        message: 'AI Service Error',
        details: error.response.data,
      });
    }

    next(error);
  }
};

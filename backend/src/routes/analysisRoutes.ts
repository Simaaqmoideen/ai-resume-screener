import { Router } from 'express';
import { rankResumes } from '../controllers/analysisController';
import { upload } from '../middleware/upload';

const router = Router();

// Route: POST /api/analysis/rank
// Description: Upload resumes and JD, get ranked results
router.post('/rank', upload.array('resumes', 20), rankResumes);

export default router;

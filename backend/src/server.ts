import express from 'express';
import cors from 'cors';
import { config } from './config/env';
import { connectDB } from './config/db';
import { logger } from './utils/logger';
import { errorHandler } from './middleware/errorHandler';
import analysisRoutes from './routes/analysisRoutes';

const app = express();

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Connect to Database
connectDB();

// Health Check Endpoint
app.get('/api/health', (req, res) => {
  res.status(200).json({ status: 'ok', message: 'Backend is running' });
});

// Routes
app.use('/api/analysis', analysisRoutes);

// Error Handling Middleware (must be registered last)
app.use(errorHandler);

// Start Server
app.listen(config.port, () => {
  logger.info(`Server is running in ${config.env} mode on port ${config.port}`);
});

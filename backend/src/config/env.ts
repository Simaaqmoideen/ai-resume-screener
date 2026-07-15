import dotenv from 'dotenv';
import path from 'path';

// Load environment variables from .env file
dotenv.config({ path: path.resolve(__dirname, '../../../.env') });

interface Config {
  env: string;
  port: number;
  mongoUri: string;
  aiServiceUrl: string;
  logLevel: string;
  maxFileSizeMb: number;
  maxFiles: number;
}

const getConfig = (): Config => {
  const env = process.env.NODE_ENV || 'development';
  const port = parseInt(process.env.PORT || '3001', 10);
  
  // Provide default connection string if none exists (mostly for local testing without docker)
  const mongoUri = process.env.MONGO_URI || 'mongodb://admin:admin_password_2024@localhost:27017/resume_screener?authSource=admin';
  const aiServiceUrl = process.env.AI_SERVICE_URL || 'http://localhost:8000';
  const logLevel = process.env.BACKEND_LOG_LEVEL || 'debug';
  const maxFileSizeMb = parseInt(process.env.MAX_FILE_SIZE_MB || '10', 10);
  const maxFiles = parseInt(process.env.MAX_FILES || '20', 10);

  return {
    env,
    port,
    mongoUri,
    aiServiceUrl,
    logLevel,
    maxFileSizeMb,
    maxFiles,
  };
};

export const config = getConfig();

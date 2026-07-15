import winston from 'winston';
import { config } from '../config/env';

// Safe JSON serializer that handles circular references and non-serializable objects
const safeStringify = (obj: unknown): string => {
  const seen = new WeakSet();
  return JSON.stringify(obj, (_key, value) => {
    if (typeof value === 'object' && value !== null) {
      if (seen.has(value)) return '[Circular]';
      seen.add(value);
    }
    // Skip request/response objects from axios that are not loggable
    if (value && typeof value === 'object' && ('socket' in value || 'res' in value || 'req' in value)) {
      return '[HttpObject]';
    }
    return value;
  });
};

const logFormat = winston.format.printf(({ level, message, timestamp, ...metadata }) => {
  let msg = `${timestamp} [${level}] : ${message} `;
  if (Object.keys(metadata).length > 0) {
    try {
      msg += safeStringify(metadata);
    } catch {
      msg += '[UnserializableMetadata]';
    }
  }
  return msg;
});

export const logger = winston.createLogger({
  level: config.logLevel,
  format: winston.format.combine(
    winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss' }),
    winston.format.colorize(),
    logFormat
  ),
  transports: [
    new winston.transports.Console()
  ],
});

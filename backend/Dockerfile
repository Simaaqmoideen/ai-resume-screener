# ─────────────────────────────────────────────
# Backend Dockerfile — Node.js 20 + Express + TypeScript
# ─────────────────────────────────────────────
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Install curl for healthcheck
RUN apk add --no-cache curl

# Copy dependency manifests
COPY package.json package-lock.json* ./

# Install all dependencies (including dev for ts-node-dev in development)
RUN npm install

# Copy TypeScript configuration
COPY tsconfig.json ./

# Copy source code
COPY ./src ./src

# Expose port
EXPOSE 3001

# Run with ts-node-dev for hot reloading in development
CMD ["npx", "ts-node-dev", "--respawn", "--transpile-only", "--poll", "src/server.ts"]

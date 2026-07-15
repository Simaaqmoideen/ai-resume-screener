# ─────────────────────────────────────────────
# Frontend Dockerfile — React + Vite + TypeScript
# ─────────────────────────────────────────────
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy dependency manifests
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install

# Copy configuration files
COPY tsconfig*.json ./
COPY tailwind.config.js ./
COPY postcss.config.js ./
COPY vite.config.ts ./
COPY index.html ./

# Copy source code
COPY ./src ./src
COPY ./public ./public

# Expose Vite dev server port
EXPOSE 5173

# Run Vite dev server with host binding for Docker
CMD ["npx", "vite", "--host", "0.0.0.0", "--port", "5173"]

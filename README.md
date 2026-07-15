  <div align="center">
  <img src="assets/hero_banner.png" alt="ResumeAI Hero Banner" width="100%" />

  <h1 align="center">ResumeAI: Intelligent Candidate Ranking System</h1>
  <p align="center">
    <strong>A high-performance, enterprise-ready AI Resume Screener and Candidate Ranking platform.</strong>
  </p>

  <p align="center">
    <img src="https://img.shields.io/badge/React-18-blue?style=for-the-badge&logo=react" alt="React" />
    <img src="https://img.shields.io/badge/Node.js-Express-green?style=for-the-badge&logo=node.js" alt="Node" />
    <img src="https://img.shields.io/badge/Python-FastAPI-blueviolet?style=for-the-badge&logo=fastapi" alt="FastAPI" />
    <img src="https://img.shields.io/badge/MongoDB-7.0-brightgreen?style=for-the-badge&logo=mongodb" alt="MongoDB" />
    <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker" alt="Docker" />
  </p>
</div>

---

## ⚡ Overview

**ResumeAI** is a state-of-the-art microservices application designed to automate the grueling process of resume screening. By leveraging Natural Language Processing (NLP) and vector-based semantic matching, the system analyzes bulk PDF resumes against a target job description, extracting key skills, identifying contextual experience, and delivering a ranked, data-driven dashboard of the best candidates in seconds.

Built with a stunning, monochromatic Vercel/Linear-inspired UI and a robust Python/Node microservices backend, ResumeAI is engineered for scale, reliability, and precision.

## 🌟 Key Features

- **🧠 Deep Semantic NLP Parsing**: Extracts skills, experience, and educational background intelligently, going far beyond simple keyword matching.
- **📊 Instant Candidate Ranking**: Ranks hundreds of candidates mathematically using weighted scoring (Technical Skills, Contextual Similarity, Experience Relevance).
- **📝 Automated Justifications**: The AI engine provides a detailed breakdown of strengths, weaknesses, and potential red flags for every candidate.
- **💅 Premium UI/UX Aesthetic**: Features a highly polished, border-driven React dashboard with flawless Dark/Light mode support and fluid micro-interactions.
- **🐳 100% Dockerized Architecture**: Spin up the entire multi-container stack (Frontend, Backend, AI Engine, MongoDB) with a single command.

---

## 🏗️ System Architecture

The application is built on a loosely-coupled, high-throughput microservices architecture:

<div align="center">
  <img src="assets/architecture_diagram.png" alt="Architecture Diagram" width="80%" />
</div>

1. **Frontend (React + Vite + TailwindCSS)**: A lightning-fast single-page application built on React 18 and TypeScript.
2. **Backend API (Node.js + Express)**: The central orchestration layer. Manages database transactions, routing, and client communication.
3. **AI / NLP Service (Python + FastAPI)**: A high-performance Python engine dedicated purely to PDF parsing, text tokenization, TF-IDF vectorization, and cosine similarity ranking.
4. **Database (MongoDB)**: Stores structured candidate analytics and job context configurations securely.

---

## 🚀 Quick Start Guide

### Prerequisites
- [Docker](https://www.docker.com/) and Docker Compose installed.

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-resume-screener.git
   cd ai-resume-screener
   ```

2. **Boot the Microservices Stack**
   Start the entire application using Docker Compose:
   ```bash
   docker-compose up --build -d
   ```

3. **Access the Application**
   - **Frontend UI**: `http://localhost:5173`
   - **Node.js Backend**: `http://localhost:3001`
   - **Python AI Engine**: `http://localhost:8000`

### 🧪 Testing with Sample Data

Want to see it in action instantly? Use our built-in sample generator:
```bash
python scratch/generate_resumes.py
```
This script will output `job_description.txt` and 5 highly-detailed mock PDF resumes (with varying degrees of matching quality) directly into the `scratch/sample_resumes/` directory for you to drag and drop into the UI.

---

## 💻 Tech Stack Deep Dive

- **Frontend**: React 18, TypeScript, Tailwind CSS, Lucide Icons, Vite, `react-dropzone`.
- **Backend API**: Node.js, Express.js, TypeScript, Mongoose ODM, Multer (memory buffering).
- **AI Service**: Python 3.11, FastAPI, Uvicorn, `PyPDF2`, `scikit-learn`, `spacy`, `nltk`, Pydantic.
- **Database**: MongoDB 7.0 (Containerized).
- **DevOps**: Docker Compose, multi-stage builds.

---

## 🛡️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

<div align="center">
  <br/>
  <i>Engineered for the future of technical recruiting.</i>
</div>

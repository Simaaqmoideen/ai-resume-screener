"""
AI/NLP Microservice Configuration Module.

Centralizes all environment variables, constants, and application
settings for the FastAPI AI service. Uses Pydantic BaseSettings for
automatic environment variable parsing and validation.
"""

import os
import logging
from typing import List


class Settings:
    """Application settings loaded from environment variables with sensible defaults."""

    # ── Server ──────────────────────────────────────────────────────────
    APP_TITLE: str = "ResumeAI — NLP Microservice"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Advanced AI/NLP engine for resume parsing, skill extraction, and candidate ranking."
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # ── File Upload Constraints ─────────────────────────────────────────
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
    MAX_FILES: int = int(os.getenv("MAX_FILES", "20"))
    ALLOWED_EXTENSIONS: List[str] = [".pdf"]

    # ── NLP Configuration ───────────────────────────────────────────────
    SPACY_MODEL: str = "en_core_web_sm"

    # ── Scoring Weights (must sum to 1.0) ───────────────────────────────
    WEIGHT_TECHNICAL_SKILLS: float = 0.50
    WEIGHT_CONTEXTUAL_SIMILARITY: float = 0.30
    WEIGHT_EXPERIENCE_RELEVANCE: float = 0.20

    # ── TF-IDF Configuration ────────────────────────────────────────────
    TFIDF_MAX_FEATURES: int = 10000
    TFIDF_NGRAM_RANGE: tuple = (1, 2)
    TFIDF_MIN_DF: int = 1
    TFIDF_MAX_DF: float = 0.95
    TFIDF_SUBLINEAR_TF: bool = True

    # ── Technical Skills Dictionary ─────────────────────────────────────
    # Comprehensive list of technical skills, tools, frameworks, and
    # programming languages commonly found in tech resumes.
    TECHNICAL_SKILLS_DICTIONARY: List[str] = [
        # Programming Languages
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
        "rust", "ruby", "php", "swift", "kotlin", "scala", "perl", "r", "matlab",
        "dart", "lua", "haskell", "elixir", "clojure", "objective-c", "assembly",
        "fortran", "cobol", "visual basic", "vba", "groovy", "julia",

        # Web Frontend
        "react", "reactjs", "react.js", "angular", "angularjs", "vue", "vuejs",
        "vue.js", "svelte", "next.js", "nextjs", "nuxt", "nuxtjs", "gatsby",
        "html", "html5", "css", "css3", "sass", "scss", "less", "tailwind",
        "tailwindcss", "bootstrap", "material ui", "mui", "chakra ui", "ant design",
        "styled-components", "emotion", "webpack", "vite", "rollup", "parcel",
        "babel", "eslint", "prettier", "storybook", "redux", "mobx", "zustand",
        "recoil", "context api", "jquery", "backbone",

        # Web Backend
        "node", "nodejs", "node.js", "express", "expressjs", "fastify", "nestjs",
        "nest.js", "koa", "hapi", "django", "flask", "fastapi", "spring",
        "spring boot", "springboot", "rails", "ruby on rails", "laravel",
        "symfony", "asp.net", "dotnet", ".net", ".net core", "gin", "echo",
        "fiber", "actix", "rocket",

        # Databases
        "sql", "mysql", "postgresql", "postgres", "mongodb", "redis", "elasticsearch",
        "cassandra", "dynamodb", "firebase", "firestore", "couchdb", "neo4j",
        "graphql", "sqlite", "mariadb", "oracle", "mssql", "sql server",
        "cockroachdb", "timescaledb", "influxdb", "memcached", "arangodb",

        # Cloud & DevOps
        "aws", "amazon web services", "azure", "gcp", "google cloud", "google cloud platform",
        "docker", "kubernetes", "k8s", "terraform", "ansible", "puppet", "chef",
        "jenkins", "circleci", "github actions", "gitlab ci", "travis ci",
        "ci/cd", "cicd", "nginx", "apache", "linux", "unix", "bash", "shell",
        "powershell", "cloudformation", "pulumi", "vagrant", "prometheus",
        "grafana", "datadog", "new relic", "splunk", "elk", "logstash", "kibana",
        "fluentd", "istio", "envoy", "consul", "vault", "packer",
        "helm", "argocd", "argo cd", "flux", "rancher", "openshift",

        # Data & ML
        "machine learning", "deep learning", "artificial intelligence", "ai", "ml",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "pandas",
        "numpy", "scipy", "matplotlib", "seaborn", "plotly", "tableau",
        "power bi", "powerbi", "spark", "apache spark", "pyspark", "hadoop",
        "hive", "pig", "airflow", "apache airflow", "kafka", "apache kafka",
        "flink", "beam", "dbt", "snowflake", "bigquery", "redshift",
        "databricks", "mlflow", "kubeflow", "sagemaker", "hugging face",
        "huggingface", "transformers", "nlp", "natural language processing",
        "computer vision", "opencv", "spacy", "nltk", "gensim",
        "reinforcement learning", "neural network", "cnn", "rnn", "lstm",
        "transformer", "bert", "gpt", "llm", "large language model",
        "generative ai", "gen ai", "rag", "langchain", "llamaindex",
        "vector database", "pinecone", "weaviate", "chromadb", "milvus",
        "data engineering", "data science", "data analysis", "data analytics",
        "etl", "elt", "data pipeline", "data warehouse", "data lake",
        "data modeling", "feature engineering", "model deployment",

        # Mobile
        "android", "ios", "react native", "flutter", "xamarin", "ionic",
        "swiftui", "jetpack compose", "cordova", "capacitor",

        # Testing
        "jest", "mocha", "chai", "pytest", "junit", "testng", "selenium",
        "cypress", "playwright", "puppeteer", "testing library",
        "react testing library", "enzyme", "vitest", "supertest",
        "unit testing", "integration testing", "e2e testing", "tdd", "bdd",
        "load testing", "performance testing", "jmeter", "locust", "k6",

        # Architecture & Patterns
        "microservices", "monolith", "serverless", "event-driven",
        "rest", "restful", "rest api", "grpc", "soap", "websocket",
        "message queue", "rabbitmq", "sqs", "sns", "pub/sub", "pubsub",
        "cqrs", "event sourcing", "domain driven design", "ddd",
        "clean architecture", "hexagonal architecture", "mvc", "mvvm",

        # Security
        "oauth", "oauth2", "jwt", "saml", "openid", "ldap", "rbac",
        "encryption", "ssl", "tls", "https", "cors", "csrf", "xss",
        "sql injection", "penetration testing", "owasp", "soc2", "gdpr",
        "hipaa", "pci dss", "iam", "kms",

        # Version Control & Collaboration
        "git", "github", "gitlab", "bitbucket", "svn", "mercurial",
        "jira", "confluence", "trello", "asana", "notion", "slack",
        "agile", "scrum", "kanban", "lean", "sprint",

        # Other Tools & Concepts
        "api", "api design", "api gateway", "load balancer",
        "caching", "cdn", "dns", "tcp/ip", "http", "http2", "http3",
        "oauth", "sso", "mfa", "blockchain", "web3", "solidity",
        "figma", "sketch", "adobe xd", "ui/ux", "ux design",
        "accessibility", "a11y", "i18n", "internationalization",
        "responsive design", "progressive web app", "pwa",
        "seo", "analytics", "google analytics",
    ]

    # ── Custom Stopwords ────────────────────────────────────────────────
    # Domain-specific stopwords for resume/job description text that
    # add noise without contributing meaningful signal to similarity.
    CUSTOM_STOPWORDS: List[str] = [
        "resume", "cv", "curriculum", "vitae", "candidate", "applicant",
        "position", "role", "job", "employment", "work", "company",
        "organization", "team", "department", "responsibilities",
        "duties", "tasks", "description", "requirements", "qualifications",
        "skills", "experience", "education", "references", "available",
        "upon", "request", "objective", "summary", "profile", "overview",
        "professional", "personal", "details", "information", "contact",
        "email", "phone", "address", "city", "state", "country", "zip",
        "date", "month", "year", "january", "february", "march", "april",
        "may", "june", "july", "august", "september", "october",
        "november", "december", "present", "current", "previous",
        "responsible", "ability", "abilities", "strong", "excellent",
        "good", "great", "outstanding", "proven", "demonstrated",
        "including", "various", "multiple", "etc", "also", "well",
        "highly", "skilled", "proficient", "expert", "expertise",
        "knowledge", "familiar", "familiarity", "understanding",
        "hands-on", "hands", "self-motivated", "detail-oriented",
        "results-driven", "team player", "problem solver",
    ]

    # ── Experience Keywords ─────────────────────────────────────────────
    EXPERIENCE_KEYWORDS: List[str] = [
        "years", "year", "yrs", "yr", "experience", "experienced",
        "senior", "junior", "mid-level", "mid level", "lead", "principal",
        "staff", "architect", "manager", "director", "vp", "cto", "ceo",
        "intern", "internship", "entry-level", "entry level",
        "freelance", "freelancer", "consultant", "contractor",
        "full-time", "part-time", "remote", "hybrid", "onsite",
        "managed", "led", "supervised", "mentored", "coordinated",
        "developed", "implemented", "designed", "built", "created",
        "deployed", "maintained", "optimized", "improved", "increased",
        "reduced", "achieved", "delivered", "launched", "established",
    ]

    # ── Education Keywords ──────────────────────────────────────────────
    EDUCATION_KEYWORDS: List[str] = [
        "bachelor", "bachelors", "master", "masters", "phd", "doctorate",
        "associate", "diploma", "certificate", "certification",
        "certified", "degree", "university", "college", "institute",
        "school", "academy", "program", "course", "coursework",
        "gpa", "cum laude", "magna cum laude", "summa cum laude",
        "honors", "honour", "distinction",
        "computer science", "information technology", "software engineering",
        "electrical engineering", "mechanical engineering",
        "data science", "mathematics", "statistics", "physics",
        "business administration", "mba", "economics", "finance",
        "aws certified", "google certified", "azure certified",
        "pmp", "cissp", "comptia", "ccna", "ccnp", "cka",
        "scrum master", "product owner",
    ]


# Create a global settings singleton
settings = Settings()


def configure_logging() -> logging.Logger:
    """Configure and return the application-wide logger."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger("ai-service")
    logger.setLevel(log_level)

    return logger


logger = configure_logging()

"""
Curated skills dictionary used for skills-coverage scoring.
Organised into categories so section-level scores can be computed.

Each entry is lowercased; matching is done after lemmatisation.
"""
from __future__ import annotations

TECH_SKILLS: set[str] = {
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust",
    "kotlin", "swift", "ruby", "php", "scala", "r", "matlab", "bash", "shell",
    "sql", "html", "css", "sass", "less",
    # Frontend
    "react", "vue", "angular", "svelte", "nextjs", "nuxtjs", "gatsby",
    "redux", "zustand", "tailwind", "bootstrap", "material ui", "chakra ui",
    "framer motion", "webpack", "vite", "babel", "eslint",
    # Backend
    "fastapi", "django", "flask", "express", "nestjs", "spring", "rails",
    "laravel", "graphql", "rest", "grpc", "websocket",
    # Data / ML / AI
    "pytorch", "tensorflow", "keras", "scikit-learn", "pandas", "numpy",
    "scipy", "matplotlib", "seaborn", "plotly", "hugging face", "transformers",
    "spacy", "nltk", "openai", "langchain", "llamaindex", "mlflow", "kubeflow",
    "airflow", "spark", "hadoop", "kafka", "flink",
    # Databases
    "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "firestore", "neo4j", "snowflake", "bigquery",
    "sqlalchemy", "prisma", "sequelize", "mongoose",
    # Cloud / DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "github actions", "gitlab ci", "circleci", "helm", "istio",
    "prometheus", "grafana", "datadog", "new relic",
    # Version control / collaboration
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "notion",
    # Security
    "oauth", "jwt", "ssl", "tls", "penetration testing", "owasp",
    # Testing
    "pytest", "jest", "mocha", "cypress", "selenium", "playwright",
    "unit testing", "integration testing", "tdd", "bdd",
    # Misc
    "microservices", "serverless", "ci/cd", "agile", "scrum", "kanban",
    "api design", "system design", "design patterns", "clean architecture",
}

SOFT_SKILLS: set[str] = {
    "communication", "leadership", "teamwork", "collaboration", "problem solving",
    "critical thinking", "time management", "adaptability", "creativity",
    "attention to detail", "project management", "stakeholder management",
    "presentation", "mentoring", "coaching", "conflict resolution",
    "decision making", "analytical thinking", "strategic thinking",
    "negotiation", "customer service", "emotional intelligence",
    "self motivated", "proactive", "detail oriented",
}

DOMAIN_TERMS: set[str] = {
    # Finance
    "financial modelling", "valuation", "equity research", "risk management",
    "portfolio management", "derivatives", "fixed income", "bloomberg",
    # Healthcare / biotech
    "clinical trials", "fda", "hipaa", "hl7", "fhir", "bioinformatics",
    # Legal
    "contract law", "compliance", "due diligence", "litigation",
    # Marketing
    "seo", "sem", "google analytics", "content marketing", "crm", "salesforce",
    "hubspot", "a/b testing", "conversion rate", "email marketing",
    # Product
    "product roadmap", "user research", "ux", "ui", "wireframing", "figma",
    "product strategy", "okr", "kpi", "mvp",
    # Education levels (for education section matching)
    "bachelor", "master", "phd", "mba", "associate", "degree", "diploma",
    "certification", "certified", "bootcamp",
}

# Union of all skills for quick membership testing
ALL_SKILLS: set[str] = TECH_SKILLS | SOFT_SKILLS | DOMAIN_TERMS

# Generic JD boilerplate that should never appear in a keyword gap list,
# even though it is frequent in job descriptions.
GENERIC_TERMS: set[str] = {
    "look", "looking", "requirement", "requirements", "responsibility",
    "responsibilities", "proficiency", "proficient", "ability", "strong",
    "excellent", "good", "great", "knowledge", "experience", "experienced",
    "candidate", "applicant", "role", "position", "opportunity", "company",
    "team", "teams", "work", "working", "workplace", "job", "career",
    "nice", "plus", "preferred", "prefer", "require", "requires",
    "include", "includes", "including", "ensure", "ensuring", "help",
    "build", "building", "develop", "developing", "development", "developer",
    "design", "designing", "manage", "managing", "management", "lead",
    "leading", "support", "supporting", "join", "joining", "offer",
    "benefit", "benefits", "salary", "apply", "application", "hire",
    "hiring", "interview", "onboarding", "remote", "hybrid", "office",
    "full", "part", "time", "year", "years", "month", "months", "day",
    "days", "week", "weeks", "related", "field", "equivalent", "practical",
    "degree", "bachelor", "master", "university", "college",
    "frontend", "backend", "fullstack", "software", "engineer", "engineering",
    "senior", "junior", "staff", "principal", "lead engineer",
    "communication", "skill", "skills", "tool", "tools", "platform",
    "platforms", "system", "systems", "service", "services", "product",
    "products", "data", "user", "users", "code", "quality", "best",
    "practice", "practices", "environment", "startup", "fintech",
    "techstartup", "industry", "world", "level", "type", "status",
    "salary range", "location", "department", "description",
    "familiarity", "containerisation", "containerization",
    "orchestration", "scalable", "distributed", "crossfunctional",
    "functional", "lifecycle", "impact", "highimpact", "queuing",
    "equivalent", "practical experience", "related field",
}

# Map skill → category (used for section scoring)
SKILL_CATEGORY: dict[str, str] = {}
for _s in TECH_SKILLS:
    SKILL_CATEGORY[_s] = "tech"
for _s in SOFT_SKILLS:
    SKILL_CATEGORY[_s] = "soft"
for _s in DOMAIN_TERMS:
    SKILL_CATEGORY[_s] = "domain"

# Synonym map: canonical term → list of synonyms
# Used for partial / synonym matching
SYNONYMS: dict[str, list[str]] = {
    "javascript": ["js", "ecmascript", "es6", "es2015"],
    "typescript": ["ts"],
    "python": ["py"],
    "kubernetes": ["k8s"],
    "postgresql": ["postgres", "psql"],
    "mongodb": ["mongo"],
    "react": ["reactjs", "react.js"],
    "angular": ["angularjs"],
    "vue": ["vuejs", "vue.js"],
    "nextjs": ["next.js", "next js"],
    "machine learning": ["ml"],
    "artificial intelligence": ["ai"],
    "natural language processing": ["nlp"],
    "continuous integration": ["ci"],
    "continuous deployment": ["cd"],
    "ci/cd": ["cicd", "continuous integration continuous deployment"],
    "amazon web services": ["aws"],
    "google cloud platform": ["gcp"],
    "microsoft azure": ["azure"],
    "user experience": ["ux"],
    "user interface": ["ui"],
    "application programming interface": ["api"],
    "object oriented programming": ["oop"],
    "test driven development": ["tdd"],
    "behavior driven development": ["bdd"],
}

# Build reverse synonym lookup: synonym → canonical
REVERSE_SYNONYMS: dict[str, str] = {}
for canonical, syns in SYNONYMS.items():
    for syn in syns:
        REVERSE_SYNONYMS[syn] = canonical

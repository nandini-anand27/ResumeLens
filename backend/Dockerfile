FROM python:3.12-slim

WORKDIR /app

# System deps for pdfplumber / PyMuPDF
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libglib2.0-0 libsm6 libxrender1 libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Torch ships CUDA builds by default on Linux; force the small CPU wheel
# to keep the image size reasonable while sentence-transformers works fine.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Download sentence-transformers model (cached at build time)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY . .

EXPOSE 8000
# Render injects PORT (default 10000); locally/compose PORT is unset → 8000.
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}

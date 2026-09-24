FROM python:3.11-slim

WORKDIR /app

# Install system deps for audio codecs
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent/translateus_agent.py .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import livekit; print('ok')" || exit 1

CMD ["python", "translateus_agent.py", "start"]
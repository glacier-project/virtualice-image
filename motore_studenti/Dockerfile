# The "ascolta" container: runs the students' studenti/ascolta.py (avvia_ascolta.py), reading the students' topic
# of the line. Build context: this folder, copied to /app/motore_studenti; studenti/ is mounted at /app/studenti
# (service ascolta of ../docker-compose.yml).
FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN pip install aiokafka==0.15.0 && useradd --system --no-create-home app
COPY . /app/motore_studenti
USER app
CMD ["python", "/app/motore_studenti/avvia_ascolta.py"]

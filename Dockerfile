FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
WORKDIR /opt/originscope
RUN apt-get update && apt-get install -y --no-install-recommends libimage-exiftool-perl && rm -rf /var/lib/apt/lists/*
COPY requirements.lock requirements.forensics.txt ./
RUN pip install -r requirements.lock -r requirements.forensics.txt
RUN useradd --create-home --uid 1000 origin && mkdir -p /data && chown origin:origin /data
COPY --chown=origin:origin services ./services
COPY --chown=origin:origin ml ./ml
COPY --chown=origin:origin policies ./policies
COPY --chown=origin:origin packages/report-theme ./packages/report-theme
COPY --chown=origin:origin apps/web/public/report-fonts ./apps/web/public/report-fonts
COPY --chown=origin:origin scripts/run_space.py ./scripts/run_space.py
USER origin
EXPOSE 7860
CMD ["python", "-m", "scripts.run_space"]

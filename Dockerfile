FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
ARG INSTALL_ML=0
WORKDIR /opt/originscope
RUN apt-get update && apt-get install -y --no-install-recommends libimage-exiftool-perl && rm -rf /var/lib/apt/lists/*
COPY requirements.lock requirements.forensics.txt ml/requirements.lock ./
RUN pip install -r requirements.lock -r requirements.forensics.txt \
 && if [ "$INSTALL_ML" = "1" ]; then \
      python -m venv /opt/originscope/.venv-ml \
      && /opt/originscope/.venv-ml/bin/pip install --upgrade pip \
      && /opt/originscope/.venv-ml/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.0+cpu torchvision==0.29.0 \
      && /opt/originscope/.venv-ml/bin/pip install -r ml/requirements.lock; \
    fi
RUN useradd --create-home --uid 1000 origin && mkdir -p /data && chown origin:origin /data
COPY --chown=origin:origin services ./services
COPY --chown=origin:origin ml ./ml
COPY --chown=origin:origin policies ./policies
COPY --chown=origin:origin packages/report-theme ./packages/report-theme
COPY --chown=origin:origin apps/web/public/report-fonts ./apps/web/public/report-fonts
COPY --chown=origin:origin scripts/run_space.py ./scripts/run_space.py
USER origin
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import socket; s=socket.create_connection(('127.0.0.1', 7860), 3); s.close()" || exit 1
CMD ["python", "-m", "scripts.run_space"]

FROM python:3.12-slim
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY services ./services
COPY ml/cf224-manifest.json ./ml/cf224-manifest.json
RUN useradd --uid 10001 --create-home originscope && mkdir /data && chown originscope /data
USER 10001
ENV ORIGINSCOPE_DATA=/data PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
CMD ["python", "-m", "uvicorn", "services.api.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

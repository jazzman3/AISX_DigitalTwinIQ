FROM python:3.12-slim
RUN useradd --create-home --uid 10001 twin
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY twin ./twin
COPY models ./models
COPY static ./static
RUN mkdir /app/state && chown 10001:10001 /app/state
USER 10001
ENV TWIN_DB=/app/state/twin.db PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=30s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3)"
CMD ["uvicorn","twin.app:app","--host","0.0.0.0","--port","8000"]

FROM python:3.13-slim

WORKDIR /app

COPY services/affinity-analyzer-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY shared/ ./shared/
RUN pip install --no-cache-dir -e ./shared

COPY services/affinity-analyzer-service/src/ ./src/

EXPOSE 8005

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8005"]

FROM python:3.13-slim

WORKDIR /app

COPY services/anomaly-detector-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY shared/ ./shared/
RUN pip install --no-cache-dir -e ./shared

COPY services/anomaly-detector-service/src/ ./src/

EXPOSE 8004

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8004"]

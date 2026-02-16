FROM python:3.11-slim

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir mlflow psycopg[binary]

EXPOSE 5000

CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000"]
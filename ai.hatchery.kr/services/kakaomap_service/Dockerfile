FROM python:3.11-slim

WORKDIR /app

COPY gateway/app/main.py /app/main.py
COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 9000

CMD ["python", "main.py"]


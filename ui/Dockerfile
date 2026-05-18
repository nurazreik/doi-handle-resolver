FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ui/ ./ui/

WORKDIR /app/ui

EXPOSE 5001

CMD ["python", "app_ui.py"]

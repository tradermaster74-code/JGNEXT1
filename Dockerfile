FROM python:3.10-slim
WORKDIR /app
COPY jgnext-backend/ ./jgnext-backend/
RUN python -m pip install --upgrade pip
RUN pip install -r jgnext-backend/requirements.txt
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "jgnext-backend.src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

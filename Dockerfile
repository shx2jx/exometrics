FROM python:3.12-slim

WORKDIR /app

# install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy project files
COPY src/ src/
COPY data/ data/
COPY tests/ tests/

RUN mkdir -p /app/output

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# run the sample pipeline by default
CMD ["python", "-m", "src.pipeline", "--input", "data/sample.csv", "--output", "/app/output"]

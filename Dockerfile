FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY scout ./scout

RUN pip install --no-cache-dir .

ENTRYPOINT ["scout"]
CMD ["run"]

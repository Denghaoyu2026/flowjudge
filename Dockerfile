FROM python:3.12-slim-bookworm

WORKDIR /work

COPY pyproject.toml README.md /work/
COPY src /work/src

RUN pip install --no-cache-dir -e ".[dev]"

COPY tests /work/tests
COPY fixtures /work/fixtures
COPY docs /work/docs

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

CMD ["pytest", "-q"]

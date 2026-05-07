FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src

RUN python -m pip install --no-cache-dir .

ENV DATABASE_PATH=/data/time_attack.sqlite3
VOLUME ["/data"]

CMD ["python", "-m", "ac_time_attack_bot"]


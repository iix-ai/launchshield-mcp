FROM python:3.12-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir /app \
    && useradd --create-home --shell /usr/sbin/nologin mcpuser
USER mcpuser
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["launchshield-mcp"]

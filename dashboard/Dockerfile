FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl gnupg && \
    curl -s https://packagecloud.io/install/repositories/ookla/speedtest-cli/script.deb.sh | bash && \
    apt-get install -y speedtest && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app.py .
COPY index.html .
RUN date -u +%Y-%m-%dT%H:%M:%SZ > build.txt

EXPOSE 8080

CMD ["python", "app.py"]

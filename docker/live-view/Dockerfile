# Keycase quickstart agent with a virtual screen you can watch in the browser (noVNC).
FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    DISPLAY=:99 \
    SCREEN=1920x1080x24 \
    PYTHONUNBUFFERED=1 \
    KEYCASE_LIVE_VIEW=1

# Virtual screen, window manager, VNC server, noVNC web viewer (+ libatomic1 for Playwright on ARM)
RUN apt-get update && apt-get install -y --no-install-recommends \
        xvfb fluxbox x11vnc novnc websockify procps libatomic1 socat \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && playwright install --with-deps chromium

# The keywords and pages, for running in the cloud. Locally the folder is mounted
# over /app instead (docker run -v "$PWD":/app), so changes apply without a rebuild.
# .dockerignore keeps .env, venv and .git out of the image.
COPY . .

COPY docker/live-view/start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 7900
ENTRYPOINT ["/start.sh"]

#!/usr/bin/env bash
set -e
# 0. Optional: make ports of the host machine reachable as localhost inside the
#    container, e.g. KEYCASE_HOST_PORTS="3000 3001" for a Keycase server running on
#    your computer (then HTTP_URL=http://localhost:3000/api works here too)
for port in ${KEYCASE_HOST_PORTS:-}; do
  socat "TCP-LISTEN:${port},fork,reuseaddr,bind=127.0.0.1" "TCP:host.docker.internal:${port}" >/dev/null 2>&1 &
done
# 1. Virtual screen + window manager
Xvfb :99 -screen 0 "${SCREEN}" -nolisten tcp >/dev/null 2>&1 &
sleep 1
fluxbox >/dev/null 2>&1 &
# 2. Share the screen over VNC (container-internal only), view-only by default
x11vnc -display :99 -rfbport 5900 -localhost -forever -shared -nopw -quiet \
       $([ "${VNC_INTERACTIVE:-0}" = "1" ] || echo -viewonly) >/dev/null 2>&1 &
# 3. noVNC: the VNC viewer as a web page on port 7900
websockify --web /usr/share/novnc 7900 localhost:5900 >/dev/null 2>&1 &
echo "Live view: http://localhost:7900/vnc.html?autoconnect=1&resize=scale"
# 4. The agent (or any command you pass to docker run)
if [ "$#" -gt 0 ]; then exec "$@"; fi
exec python "${AGENT_SCRIPT:-scripts/run_keycase_websocket.py}"

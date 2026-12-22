# Cài bộ dựng trên máy Linux/cloud. Chạy từ thư mục ai-editing: source scripts/cloud.sh
export NODE_USE_ENV_PROXY=1 NODE_NO_WARNINGS=1 HF_HUB_DISABLE_XET=1
[ -z "$SSL_CERT_FILE" ] && [ -f /root/.ccr/ca-bundle.crt ] && export SSL_CERT_FILE=/root/.ccr/ca-bundle.crt
npm ci --no-audit --no-fund \
  && { [ -x .venv/bin/python ] || python3 -m venv .venv; } \
  && .venv/bin/python -m pip install -q -r requirements.txt \
  && npx remotion browser ensure >/dev/null \
  && echo "[OK]  Đã cài xong"

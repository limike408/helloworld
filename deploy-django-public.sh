#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ="${DJANGO_PROJECT_ROOT:-$ROOT/projects/django-helloworld}"

if [[ ! -f "$PROJ/manage.py" ]]; then
  echo "错误: 在「$PROJ」未找到 manage.py。"
  echo "请把 Windows 上 E:\\DjangoProjects\\helloworld\\helloworld 中的项目文件复制到该目录。"
  echo "说明见: $PROJ/PLACE_PROJECT_HERE.txt"
  exit 1
fi

cd "$PROJ"

DEVBOX_REQ="$ROOT/django-requirements-devbox.txt"
if [[ -f "$DEVBOX_REQ" && "${USE_DEVBOX_SQLITE:-1}" != "0" ]]; then
  export DJANGO_SETTINGS_MODULE=config.settings_devbox
  if [[ ! -f config/settings_devbox.py ]]; then
    cat > config/settings_devbox.py <<'SETEOF'
"""Devbox: SQLite instead of MySQL."""
from .settings import *  # noqa: F403, F401

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db_devbox.sqlite3",
    }
}
SETEOF
  fi
fi

if [[ ! -d .venv-django ]]; then
  python3 -m venv .venv-django
fi
# shellcheck source=/dev/null
source .venv-django/bin/activate

pip install -q --upgrade pip
if [[ -f "$DEVBOX_REQ" && "${USE_DEVBOX_SQLITE:-1}" != "0" ]]; then
  pip install -q -r "$DEVBOX_REQ"
elif [[ -f requirements.txt ]]; then
  pip install -q -r requirements.txt
fi
pip install -q gunicorn

if [[ -z "${DJANGO_SETTINGS_MODULE:-}" ]]; then
DJANGO_SETTINGS_MODULE="$(python3 <<'PY'
import re
from pathlib import Path
text = Path("manage.py").read_text(encoding="utf-8")
m = re.search(
    r'setdefault\s*\(\s*["\']DJANGO_SETTINGS_MODULE["\']\s*,\s*["\']([^"\']+)["\']',
    text,
)
if not m:
    raise SystemExit("无法在 manage.py 中解析 DJANGO_SETTINGS_MODULE，请检查 manage.py")
print(m.group(1))
PY
)"
export DJANGO_SETTINGS_MODULE
fi

WSGI_TARGET="$(python3 <<'PY'
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", os.environ["DJANGO_SETTINGS_MODULE"])
django.setup()
from django.conf import settings

wa = settings.WSGI_APPLICATION
mod, obj = wa.rsplit(".", 1)
print(f"{mod}:{obj}")
PY
)"

echo "使用 DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE"
echo "Gunicorn 目标: $WSGI_TARGET"

python manage.py migrate --noinput
python manage.py collectstatic --noinput 2>/dev/null || true

PORT="${PORT:-8000}"
echo ""
echo "已在 0.0.0.0:$PORT 启动（按 Ctrl+C 停止）。"
echo "公网：另开终端安装/运行 cloudflared，例如："
echo "  curl -fsSL -o /tmp/cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x /tmp/cloudflared"
echo "  /tmp/cloudflared tunnel --url http://127.0.0.1:$PORT"
echo ""

exec gunicorn --bind "0.0.0.0:${PORT}" --workers 2 "$WSGI_TARGET"

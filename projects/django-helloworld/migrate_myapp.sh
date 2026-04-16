#!/usr/bin/env bash
# 在项目根目录执行：生成迁移（如有）并应用到 myApp。请先启动 MySQL 并保证 config/settings.py 里数据库可连。
set -e
cd "$(dirname "$0")"
if [ -f .venv-django/bin/activate ]; then
  # shellcheck source=/dev/null
  source .venv-django/bin/activate
elif [ -f ../.venv-django/bin/activate ]; then
  # shellcheck source=/dev/null
  source ../.venv-django/bin/activate
fi
python manage.py makemigrations myApp
python manage.py migrate myApp

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""publish.py — выкладывает новую версию дашборда в GitHub.

Использование (из папки репозитория):

    python publish.py "Обученность_ОТ_ННР_v22.html"

Что делает:
  1. кладёт файл как site/index.html;
  2. коммитит с сообщением «дашборд v22 — ГГГГ-ММ-ДД ЧЧ:ММ»;
  3. делает push в origin.

Push выполняется через стандартный менеджер учётных данных git.
Если он не настроен, передайте токен в переменной окружения GH_TOKEN:

    Windows (cmd):        set GH_TOKEN=ghp_xxx && python publish.py файл.html
    Windows (PowerShell): $env:GH_TOKEN="ghp_xxx"; python publish.py файл.html
    Linux/macOS:          GH_TOKEN=ghp_xxx python publish.py файл.html
"""
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'


def run(*args, check=True):
    r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode != 0:
        print((r.stdout or '') + (r.stderr or ''))
        sys.exit('Ошибка команды: ' + ' '.join(args))
    return r


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    src = Path(sys.argv[1]).expanduser().resolve()
    if not src.is_file():
        sys.exit('Файл не найден: ' + str(src))
    if src.suffix.lower() not in ('.html', '.htm'):
        sys.exit('Нужен файл дашборда (.html)')

    SITE.mkdir(exist_ok=True)
    dst = SITE / 'index.html'
    shutil.copy2(src, dst)
    size = dst.stat().st_size
    print('Скопировано: %s -> site/index.html (%.2f МБ)' % (src.name, size / 1048576))

    # версия из имени файла: ..._v22.html -> v22
    m = re.search(r'_v(\d+)', src.name, re.I)
    ver = 'v' + m.group(1) if m else 'новая версия'

    if not (ROOT / '.git').exists():
        run('git', 'init')
        run('git', 'branch', '-M', 'main')
        print('Создан локальный репозиторий на ветке main')
        if len(sys.argv) > 2:
            run('git', 'remote', 'add', 'origin', sys.argv[2])

    br = run('git', 'rev-parse', '--abbrev-ref', 'HEAD', check=False)
    branch = br.stdout.strip() if br.returncode == 0 and br.stdout.strip() not in ('', 'HEAD') else 'main'

    run('git', 'add', '-A')

    changed = run('git', 'diff', '--cached', '--quiet', check=False).returncode != 0
    if changed:
        msg = 'дашборд %s — %s' % (ver, datetime.now().strftime('%Y-%m-%d %H:%M'))
        run('git', '-c', 'user.name=Публикация дашборда',
            '-c', 'user.email=noreply@localhost', 'commit', '-m', msg)
        print('Коммит: ' + msg)
    else:
        print('Изменений нет — коммит не нужен')

    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    rem = run('git', 'remote', 'get-url', 'origin', check=False)
    if rem.returncode != 0:
        sys.exit('Не настроен origin. Выполните: git remote add origin <адрес репозитория>')

    url = rem.stdout.strip()
    push_url = url.replace('https://', 'https://x-access-token:%s@' % token) if (token and url.startswith('https://')) else url

    r = subprocess.run(['git', 'push', '-u', push_url, branch], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print((r.stdout or '') + (r.stderr or ''))
        sys.exit('Push не удался: проверьте вход в GitHub (менеджер учётных данных) или GH_TOKEN')

    print('Готово. GitHub Actions обновит сайт примерно за минуту.')


if __name__ == '__main__':
    main()

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path '.venv/Scripts/python.exe')) { py -3.14 -m venv .venv; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } }
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (-not (Test-Path '.env')) {
    & $python -c "from django.core.management.utils import get_random_secret_key; from pathlib import Path; Path('.env').write_text('DJANGO_SECRET_KEY=' + get_random_secret_key() + '\nDJANGO_DEBUG=True\nDJANGO_ALLOWED_HOSTS=localhost,127.0.0.1\n', encoding='utf-8')"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $python src/manage.py migrate
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $python src/manage.py popular_demo
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $python src/manage.py check

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$dir = 'docs/seguranca/sast'
New-Item -ItemType Directory -Force $dir | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
@("Data: $(Get-Date -Format o)", "Commit: $(git rev-parse HEAD)", "Branch: $(git branch --show-current)", "Status Git:", (git status --short), "Ferramentas:", (& $python -m bandit --version), (& $python -m pip_audit --version)) | Set-Content -Encoding UTF8 "$dir/contexto-$stamp.txt"
& $python -m bandit -r src -x 'src/accounts/tests.py,src/exercises/tests.py,src/workouts/tests.py,src/api/tests.py,src/integrations/tests.py,src/reports/tests.py' -f json -o "$dir/bandit-$stamp.json"
$banditExit = $LASTEXITCODE
& $python -m pip_audit -r requirements.txt -f json -o "$dir/pip-audit-$stamp.json"
$auditExit = $LASTEXITCODE
Add-Content "$dir/contexto-$stamp.txt" "Bandit exit: $banditExit; pip-audit exit: $auditExit"
Write-Host 'Confira os relatórios e códigos de saída. Achados exigem interpretação e nova execução após correções.'

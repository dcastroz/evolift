param([string]$Alvo = 'http://host.docker.internal:8000')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if ($Alvo -ne 'http://host.docker.internal:8000') { throw 'Este script está restrito ao servidor local do próprio grupo.' }
$dir = (Resolve-Path 'docs/seguranca/dast').Path
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
@("Data: $(Get-Date -Format o)", "Commit: $(git rev-parse HEAD)", "Alvo autorizado: $Alvo", 'Modo: ZAP Baseline, análise passiva e spider, sem ataque ativo.') | Set-Content -Encoding UTF8 "$dir/contexto-$stamp.txt"
docker run --rm -v "${dir}:/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t $Alvo -m 2 -r "zap-$stamp.html" -J "zap-$stamp.json"
$codigo = $LASTEXITCODE
Add-Content "$dir/contexto-$stamp.txt" "ZAP exit: $codigo"
Write-Host 'Confirme que os relatórios foram gerados; saída 1 ou 2 pode indicar alertas. Leia os resultados.'

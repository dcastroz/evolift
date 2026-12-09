# Segurança — procedimentos e evidências

Não há relatórios de scanners confirmados neste momento. Não preencher resultados estimados como resultados executados.

## SAST e dependências

No PowerShell, a partir da raiz e com ambiente configurado:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\sast.ps1
```

O script registra versão, branch, commit, data e gera JSON do Bandit e pip-audit. O Bandit analisa código Python de aplicação; os arquivos de teste conhecidos são excluídos por usarem credenciais fictícias. O pip-audit analisa as dependências de produção. Verifique instalação e eventual acesso aos serviços de vulnerabilidades. Se houver erro de execução, corrija e execute novamente.

## DAST

Use exclusivamente o servidor de teste do grupo. Instale/inicie Docker Desktop. Em um terminal, execute `python src/manage.py runserver 0.0.0.0:8000 --noreload`. O servidor local deve usar `.env` com DEBUG=True e `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,host.docker.internal`. Não exponha essa instância para a Internet; utilize somente rede local confiável. Em outro terminal, execute:

```powershell
.\scripts\dast.ps1
```

O ZAP Baseline usa spider e análise passiva. O script gera HTML/JSON em `docs/seguranca/dast`, com alvo fixo local. O código de saída 1 ou 2 pode sinalizar alertas; confira o arquivo. Baseline não cobre plenamente rotas autenticadas: complemente com ZAP Desktop, proxy local em navegador de teste, login com conta fictícia e navegação pelas funcionalidades, então exporte relatório. Limite contexto ao domínio próprio; nunca escaneie wger, GitHub ou terceiros. Para evidência adicional da instância publicada, use apenas URL própria autorizada, com análise passiva e escopo explícito. Não use dados reais.

## Interpretação e reexecução

Para cada resultado registre severidade, evidência, impacto, correção ou justificativa de falso positivo/risco aceito. Execute novamente após as correções e guarde os dois resultados com os commits correspondentes. Registre também a versão do ZAP (no relatório ou com `docker run --rm ghcr.io/zaproxy/zaproxy:stable zap.sh -version`), a duração e parâmetros. O modelo `relatorio.md` contém campos pendentes para o grupo completar.

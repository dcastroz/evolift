# Relatório de segurança — Evolift

## Escopo e metodologia

Código Python e dependências do Evolift; instância local e serviço de produção do grupo. Bandit e pip-audit para análise estática e de dependências; OWASP ZAP Baseline para análise passiva e exploração das páginas públicas. Serviços externos não fazem parte do alvo. O baseline não equivale a uma análise autenticada ou a um teste de invasão completo.

## Evidências iniciais — 09/12/2026

| Ferramenta | Resultado | Evidência |
|---|---|---|
| Bandit 1.9.4 | 2.156 linhas; zero alertas nas três gravidades; zero testes ignorados | `sast/bandit-20261209-163437.json` |
| pip-audit 2.10.1 | 25 dependências; zero vulnerabilidades conhecidas na consulta | `sast/pip-audit-20261209-163437.json` |
| ZAP 2.17.1 — tentativa inicial | 100% das respostas 4xx; análise sem cobertura adequada | Relatório bruto da primeira execução |
| ZAP 2.17.1 — segunda execução | 11 endpoints; 76% 2xx, 7% 3xx, 15% 4xx | Relatório gerado às 19:47:50 (horário informado pelo scanner) |

O primeiro DAST atingiu páginas de erro do Django (HTTP 400) devido à configuração do host local. A autorização temporária de `host.docker.internal` permitiu a segunda execução. O alerta de ausência de tokens CSRF deixou de aparecer. A segunda execução é a referência anterior às alterações de código.

## Achados da segunda execução e tratamento

| ID ZAP | Risco | Achado | Tratamento implementado ou proposto |
|---|---|---|---|
| 10038 | Médio | CSP ausente | Middleware com política restritiva; nonce e CDN limitado para Swagger. |
| 10010 | Baixo | Cookie `csrftoken` sem HttpOnly | Ativação de HttpOnly. Clientes REST obtêm o token pelo endpoint `/api/v1/csrf`; Swagger usa token do template. |
| 90004 | Baixo | COEP/CORP ausentes | CORP same-origin e COEP require-corp, exceto COEP na documentação Swagger por compatibilidade com CDN. |
| 10063 | Baixo | Permissions-Policy ausente | Restrições de câmera, microfone e geolocalização. |
| 10036 | Baixo | Versão do WSGIServer/CPython exposta | Cabeçalho do servidor de desenvolvimento; verificar novamente no ambiente de produção Gunicorn/Render. |
| 10021 | Baixo | nosniff ausente em CSS, SVG e JS | Cabeçalho no middleware; uso de --nostatic e rota de estáticos apenas no ambiente DEBUG para o novo scan; WhiteNoise em produção. |
| 10031 | Informativo | Atributos de formulário controláveis pelo usuário | Não é XSS confirmado; teste de escape de HTML e não reexibição da senha. |
| 10111, 10112, 10049 | Informativo | Autenticação, sessão e cache | Registro informativo. Respostas dinâmicas passam a ter no-store/private; recursos estáticos não contêm dados pessoais. |

## Comparação

| Gravidade | Segunda execução (antes das correções) | Depois das correções |
|---|---:|---|
| Alta | 0 | 0 |
| Média | 1 | 0 |
| Baixa | 6 | 1 |
| Informativa | 5 | 5 |

## Reexecução após as correções — 09/12/2026

O terceiro relatório do ZAP 2.17.1, gerado às 19:53:36 (horário informado pelo scanner), identificou 11 endpoints, com 76% de respostas 2xx, 7% 3xx e 15% 4xx. Os alertas médios e baixos passaram de sete para um, uma redução de 85,7% nas categorias de alertas observadas.

Não reapareceram os alertas de CSP, HttpOnly do cookie CSRF, COEP, CORP, Permissions-Policy e X-Content-Type-Options no escopo examinado. O alerta 10036 permanece: o cabeçalho Server do servidor local informa WSGIServer/0.2 CPython/3.14.4. A exposição deverá ser reavaliada no serviço de produção, com Gunicorn e HTTPS.

Os cinco alertas informativos correspondem à identificação de autenticação e sessão, conteúdo não armazenável em cache, cache de três arquivos estáticos públicos e atributos HTML controláveis pelo usuário. O último requer revisão do escape de entradas, mas não demonstra XSS explorável. A política no-store é adequada para respostas privadas; o cache de CSS, JavaScript e logotipo públicos não implica exposição de dados pessoais.

Os relatórios brutos HTML/JSON e respectivos arquivos de contexto devem permanecer em `dast/` e `sast/`, permitindo rastrear as execuções.

## Primeira análise em produção — 09/12/2026

Alvo: https://evolift-cvmo.onrender.com. O ZAP 2.17.1 gerou o relatório às 20:12:37 (horário informado pelo scanner). A análise passiva identificou dez endpoints, todos por GET, com zero alertas altos, um médio, zero baixos e três informativos. O alerta local de exposição da versão do servidor não reapareceu nesse escopo.

O alerta 10098 (Cross-Domain Misconfiguration) foi identificado em três recursos públicos estáticos (CSS, SVG e JavaScript), com o cabeçalho `Access-Control-Allow-Origin: *`. Não houve evidência de leitura de dados privados por terceiros. A configuração padrão do WhiteNoise permite essa origem ampla; como os recursos do Evolift são consumidos na própria origem, foi preparada a alteração `WHITENOISE_ALLOW_ALL_ORIGINS = False` em `src/config/settings.py`. Referência: https://whitenoise.readthedocs.io/en/stable/django.html#whitenoise-allow-all-origins.

Os alertas informativos dizem respeito a cache de recursos estáticos públicos, respostas não armazenáveis e identificação de cookie CSRF. O cache dos recursos estáticos versionados é esperado. A proteção no-store das respostas dinâmicas deve ser preservada.

## Reexecução em produção após a correção CORS — 09/12/2026

O relatório final do ZAP 2.17.1 foi gerado às 20:20:20 (horário informado pelo scanner), no alvo `https://evolift-cvmo.onrender.com`. Foram identificados dez endpoints, todos por GET. O alerta 10098 deixou de aparecer após a alteração `WHITENOISE_ALLOW_ALL_ORIGINS = False`. Também não reapareceu o alerta de versão do servidor.

| Execução | Alto | Médio | Baixo | Informativo |
|---|---:|---:|---:|---:|
| Local antes das correções (19:47:50) | 0 | 1 | 6 | 5 |
| Local após as correções (19:53:36) | 0 | 0 | 1 | 5 |
| Produção antes do ajuste CORS (20:12:37) | 0 | 1 | 0 | 3 |
| Produção após o ajuste CORS (20:20:20) | 0 | 0 | 0 | 3 |

Evidências de produção: [relatório anterior](dast/producao-20261209-171211.html) e [relatório final](dast/producao-final-20261209-171957.html), com os respectivos JSONs na mesma pasta. Os nomes dos arquivos usam o horário do computador; os horários acima são os informados no conteúdo dos relatórios.

Os três alertas informativos finais são: conteúdo dinâmico não armazenável (`no-store`), identificação do cookie CSRF e cache de CSS, SVG e JavaScript públicos. Não indicam, por si só, uma vulnerabilidade explorável. O cache de arquivos estáticos versionados é esperado; manter a restrição de cache para dados privados. A análise final registrou 53% de respostas 2xx, 30% 3xx e 15% 4xx (percentuais arredondados pelo scanner), além de respostas classificadas como lentas em todo o escopo. Não se trata de teste de desempenho.

## Testes e análise estática final — 10/12/2026

Commit `9968638`, branch `desenvolvimento-fase-2`. A verificação do Django não apontou problemas. Os 36 testes foram aprovados em 22,558 segundos, incluindo cabeçalhos de segurança, privacidade do dashboard, escape de formulário e nonce do Swagger. O pip-audit informou `No known vulnerabilities found`.

O Bandit gerou [bandit-20261210-142252.json](sast/bandit-20261210-142252.json). A conferência das métricas do JSON registrou 2.242 linhas analisadas, zero alertas altos, zero médios e um baixo, de confiança média; zero supressões `nosec` e zero testes ignorados.

O apontamento B106 (possível senha fixa) refere-se à linha 29 de `src/config/test_security.py`, no teste `test_dashboard_private`. No código preparado para esse teste, a senha fictícia é usada para criar uma conta em banco temporário do Django; a autenticação do teste é feita com `force_login`. Não é uma credencial de produção. O achado permanece registrado no relatório bruto e é aceito neste contexto de teste, sem suprimir a regra do scanner. Não houve alteração do código por esse apontamento. Preservar também o relatório do pip-audit e o arquivo de contexto da execução. A evidência de testes está em [resultado-final.txt](../testes/resultado-final.txt).

## Conferência de HTTPS e cabeçalhos — 10/12/2026

A requisição HEAD a `https://evolift-cvmo.onrender.com/login/` retornou HTTP 200. Foram observados HSTS (`max-age=31536000; includeSubDomains`), CSP restritiva, X-Frame-Options DENY, X-Content-Type-Options nosniff, Permissions-Policy, Referrer-Policy, COEP, COOP e CORP. O cookie CSRF apresentou Secure, HttpOnly e SameSite=Lax, e a página retornou Cache-Control com no-store e private. O cabeçalho de origem do Render identificou Gunicorn, sem número de versão nesse cabeçalho. Não se reproduzem valores de cookies ou identificadores de requisição nesta documentação.

O redirecionamento de HTTP para HTTPS ainda não foi demonstrado na saída recebida.

## Limitações da avaliação

O ZAP Baseline foi utilizado em modo passivo e sem autenticação configurada. Em produção, a submissão de formulários foi desativada. As rotas protegidas e operações de escrita não foram integralmente examinadas; os testes automatizados complementam a avaliação, mas não substituem um DAST autenticado. A ausência de alertas altos, médios e baixos no escopo final não garante ausência de vulnerabilidades. Os cabeçalhos HTTPS foram conferidos; falta confirmar o redirecionamento HTTP e o fluxo manual autenticado. Os resultados não devem ser interpretados como certificação de segurança.

# Relatório de segurança — Evolift

## Escopo e metodologia

Código Python e dependências do Evolift; instância local do grupo. Bandit e pip-audit para análise estática e de dependências; OWASP ZAP Baseline para análise passiva e exploração das páginas públicas. Serviços externos não fazem parte do alvo. O baseline não equivale a uma análise autenticada ou a um teste de invasão completo.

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

## Limitações e próximos passos

Confirmar a reexecução local dos testes automatizados, Bandit e pip-audit após as alterações e preservar seus relatórios. Verificar manualmente login, logout, Swagger, administração e telas autenticadas. O ZAP Baseline foi executado sem autenticação configurada: a cobertura se concentra nas páginas públicas e não equivale a uma auditoria completa ou à comprovação de ausência de vulnerabilidades. Confirmar HTTPS, cookies Secure, cabeçalhos e o alerta residual no ambiente de produção antes de encerrar a avaliação.

## Primeira análise em produção — 09/12/2026

Alvo: https://evolift-cvmo.onrender.com. O ZAP 2.17.1 gerou o relatório às 20:12:37 (horário informado pelo scanner). A análise passiva identificou dez endpoints, todos por GET, com zero alertas altos, um médio, zero baixos e três informativos. O alerta local de exposição da versão do servidor não reapareceu nesse escopo.

O alerta 10098 (Cross-Domain Misconfiguration) foi identificado em três recursos públicos estáticos (CSS, SVG e JavaScript), com o cabeçalho `Access-Control-Allow-Origin: *`. Não houve evidência de leitura de dados privados por terceiros. A configuração padrão do WhiteNoise permite essa origem ampla; como os recursos do Evolift são consumidos na própria origem, foi preparada a alteração `WHITENOISE_ALLOW_ALL_ORIGINS = False` em `src/config/settings.py`. Referência: https://whitenoise.readthedocs.io/en/stable/django.html#whitenoise-allow-all-origins.

Os alertas informativos dizem respeito a cache de recursos estáticos públicos, respostas não armazenáveis e identificação de cookie CSRF. O cache dos recursos estáticos versionados é esperado. A proteção no-store das respostas dinâmicas deve ser preservada.

**Validação pendente:** publicar a alteração, verificar os cabeçalhos dos recursos estáticos e reexecutar o ZAP Baseline. Registrar os resultados efetivamente obtidos, sem presumir que o alerta desapareceu. Confirmar também o redirecionamento HTTP para HTTPS e a configuração de cookies em produção. A análise passiva não autenticada, sem submissão de formulários, não cobre integralmente as rotas protegidas.

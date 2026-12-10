# Evolift

[![Status](https://img.shields.io/badge/status-publicado-brightgreen)](https://evolift-cvmo.onrender.com)
[![Versão](https://img.shields.io/badge/versão-[0.2.0]-blue)]()
[![Licença](https://img.shields.io/badge/licença-[acadêmica]-lightgrey)]()

**Instituição:** CEUB  
**Curso:** Ciência da Computação  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** 2026.2  
**Professor:** Felippe Pires Ferreira  
**Status do projeto:** Fase 2 — aplicação publicada em HTTPS

---

## Sumário

1. [Descrição do projeto](#1-descrição-do-projeto)
2. [Funcionalidades](#2-funcionalidades)
3. [Demonstração](#3-demonstração)
4. [Tecnologias utilizadas](#4-tecnologias-utilizadas)
5. [Arquitetura](#5-arquitetura)
6. [Organização dos diretórios](#6-organização-dos-diretórios)
7. [Participantes](#7-participantes)
8. [Como executar](#8-como-executar)
9. [Configuração](#9-configuração)
10. [Testes](#10-testes)
11. [Uso de inteligência artificial](#11-uso-de-inteligência-artificial)
12. [Contribuição e fluxo de trabalho](#12-contribuição-e-fluxo-de-trabalho)
13. [Histórico de versões](#13-histórico-de-versões)
14. [Limitações e próximos passos](#14-limitações-e-próximos-passos)
15. [Licença, referências e contato](#15-licença-referências-e-contato)

---

## 1. Descrição do projeto

O **Evolift** é uma aplicação web para organização de treinos de musculação. Permite criar fichas, registrar séries, repetições e cargas e consultar a evolução dos resultados. Cada conta possui seus próprios registros; o administrador gerencia contas e o catálogo geral, sem acesso automático aos históricos pessoais.

## 2. Funcionalidades

- Cadastro e login por e-mail; gerenciamento administrativo de contas.
- CRUD e busca de exercícios pessoais, catálogo geral e catálogo externo wger.
- Criação de fichas, inclusão e remoção de exercícios, registro e conclusão de sessões.
- Histórico, evolução de cargas, relatório por período e exportação CSV ou impressão.
- API REST em `/api/v1/`, com sessões Django, CSRF e documentação Swagger.

## 3. Demonstração

Protótipo original: ![Dashboard planejado](docs/prototipos/Dashboard.png)

- **Aplicação:** https://evolift-cvmo.onrender.com/
- **Swagger:** https://evolift-cvmo.onrender.com/api/v1/docs/
- **Schema OpenAPI:** https://evolift-cvmo.onrender.com/api/v1/schema/
- **Execução local:** http://127.0.0.1:8000/

A aplicação foi publicada no Render com PostgreSQL e HTTPS. Em 09/12/2026, foram validados o cadastro, o dashboard e a sincronização do catálogo wger em produção: 919 exercícios externos e 6 gerais, totalizando 925 registros naquele momento. O cadastro de uma conta permite acessar as funcionalidades privadas; não são disponibilizadas credenciais no repositório.

## 4. Tecnologias utilizadas

Python, Django 5.2 LTS, Django REST Framework, drf-spectacular, HTML, CSS, JavaScript, SQLite para desenvolvimento, PostgreSQL para produção, Gunicorn, WhiteNoise e requests. Git e GitHub para versionamento.

## 5. Arquitetura

A interface é renderizada por templates Django; os módulos `accounts`, `exercises`, `workouts`, `reports`, `integrations` e `api` distribuem as responsabilidades. Regras compartilhadas de treinos, séries, resumos e consultas ficam em serviços reutilizados pela interface e pela API. A wger é consultada exclusivamente para o catálogo público, com timeout e persistência da última cópia.

Documentação original: [visão](docs/visao/documento-visao.md), [arquitetura](docs/arquitetura/arquitetura.md), [modelo de dados](docs/banco-de-dados/modelo-de-dados.md), [contrato REST](docs/api/contrato-api-rest.md), [plano wger](docs/api/plano-api-externa.md), [identidade visual](docs/prototipos/identidade-visual.md). Consulte também as [decisões da Fase 2](docs/implementacao.md).

## 6. Organização dos diretórios

```text
docs/           documentação, diagramas, testes e segurança
images/         imagens da documentação original
src/            aplicação Django
  accounts/     autenticação e administração
  exercises/    catálogo e exercícios pessoais
  workouts/     fichas e sessões
  reports/      histórico, evolução e relatórios
  integrations/ adaptador wger
  api/          interface REST
  config/       configurações e rotas
  templates/    interface HTML
  static/       CSS, JavaScript e logotipo
scripts/        instalação, publicação e análise de segurança
```

## 7. Participantes

Davi Castro, Lucas Porcedda e Eduardo Moreira. Professor: Felippe Pires Ferreira. As contribuições da Fase 2 devem ser registradas pelos integrantes que realmente as executarem.

## 8. Como executar

Windows, na raiz do repositório:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\configurar.ps1
.\.venv\Scripts\Activate.ps1
python src/manage.py createsuperuser
python src/manage.py runserver
```

Se já possui conta de administrador e banco local, não é necessário criar outro. Acesse `http://127.0.0.1:8000/`. Para uma instalação nova, o script gera a chave secreta, instala as dependências, executa migrations e popula o catálogo geral.

Opcional: `python src/manage.py popular_demo --email demo@example.com` cria uma conta fictícia com histórico e pede uma senha interativamente.

## 9. Configuração

Use `.env.example` como referência. O `.env`, o banco local e a `.venv` não devem ser versionados. Em produção, `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, `DATABASE_URL` e hosts permitidos são obrigatórios. A configuração Render usa `RENDER_EXTERNAL_HOSTNAME` e HTTPS. Consulte [publicação](docs/publicacao.md).

API: `/api/v1/docs/`, schema `/api/v1/schema/`. O [guia de uso da API](docs/api/uso-api.md) contém exemplos de autenticação e requisições.

## 10. Testes

```powershell
python src/manage.py test accounts exercises workouts integrations api reports config --verbosity 2
```

Em 10/12/2026, no commit `9968638`, os 36 testes automatizados foram aprovados em 22,558 segundos; o `manage.py check` não apontou problemas. O resultado está em [resultado-final.txt](docs/testes/resultado-final.txt). A suíte usa banco temporário; a integração real com wger foi validada separadamente.

### Segurança

| Verificação | Resultado observado |
|---|---|
| Bandit inicial | 0 alertas em 2.156 linhas |
| Bandit final (10/12/2026) | 2.242 linhas; 0 altos, 0 médios e 1 baixo (B106 em teste automatizado; senha fictícia, sem credencial de produção) |
| pip-audit final (10/12/2026) | Nenhuma vulnerabilidade conhecida identificada |
| ZAP local, antes das correções | 1 médio e 6 baixos |
| ZAP local, após as correções | 1 baixo |
| ZAP em produção, antes do ajuste CORS | 1 médio |
| ZAP em produção, após o ajuste CORS | 0 altos, 0 médios, 0 baixos e 3 informativos |

Consulte o [roteiro de testes](docs/testes/README.md), o [relatório de segurança](docs/seguranca/relatorio.md), os [relatórios SAST](docs/seguranca/sast/) e os [relatórios DAST](docs/seguranca/dast/). A análise final do ZAP foi passiva e não autenticada, com dez endpoints e requisições GET. Os resultados não representam garantia de ausência de vulnerabilidades. O HTTPS respondeu com HTTP 200 em 10/12/2026, com HSTS, CSP e cookie CSRF Secure/HttpOnly; o redirecionamento de HTTP ainda deve ser confirmado.

## 11. Uso de inteligência artificial

O grupo considera a política de uso de IA informada na disciplina, representada pelo semáforo pedagógico abaixo:

![Semáforo pedagógico de uso de IA](images/semaforo.png)

### Declaração de uso

- **Houve uso de IA?** Sim.
- **Ferramentas utilizadas:** ChatGPT e Figma Make.
- **Finalidades:** apoio na organização e revisão textual da documentação, esclarecimento de dúvidas técnicas, elaboração e ajustes de modelos e diagramas, além da preparação dos protótipos visuais.
- **Responsabilidade dos integrantes:** conferir, adaptar e validar o conteúdo entregue, decidir o escopo do projeto e manter os arquivos coerentes com as orientações da disciplina.

Esta declaração registra o uso de ferramentas na preparação da Fase 1.

---

## 12. Contribuição e fluxo de trabalho

A implementação da Fase 2 foi desenvolvida na branch `desenvolvimento-fase-2`. O histórico de commits permite acompanhar a evolução do código, os ajustes de segurança e a documentação. A integração à `main` e o versionamento de entrega são realizados após revisão do grupo.

## 13. Histórico de versões

| Versão | Descrição |
|---|---|
| 0.1.0 | Documentação e protótipos da Fase 1 |
| 0.2.0 | Implementação dos fluxos principais, API, publicação HTTPS e correções de segurança |

## 14. Limitações e próximos passos

A hospedagem gratuita pode apresentar inicialização lenta após períodos de inatividade e o banco gratuito possui prazo de disponibilidade. Os resultados finais do ZAP registraram respostas lentas no escopo analisado; não foi realizado teste de carga. A análise DAST não autenticada tem cobertura limitada e não substitui a avaliação das rotas protegidas. A validação manual completa em produção deve ser registrada pelo grupo conforme o roteiro de testes. Não foram atribuídas contribuições individuais sem evidência.

## 15. Licença, referências e contato

Projeto acadêmico do CEUB. Licença do código ainda não definida. Os itens externos mantêm créditos próprios; o catálogo wger é consultado conforme a licença de cada exercício.

- [Django](https://docs.djangoproject.com/)
- [wger API](https://wger.readthedocs.io/en/latest/api/api.html)
- [Template original](https://github.com/Felippe-Pires/template_projects)
- [Publicação Django no Render](https://render.com/docs/deploy-django)

Dúvidas e sugestões podem ser registradas nas issues do repositório.

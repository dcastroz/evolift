# Evolift

[![Status](https://img.shields.io/badge/status-[em_desenvolvimento]-yellow)]()
[![Versão](https://img.shields.io/badge/versão-[0.2.0]-blue)]()
[![Licença](https://img.shields.io/badge/licença-[acadêmica]-lightgrey)]()

**Instituição:** CEUB  
**Curso:** Ciência da Computação  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** 2026.2  
**Professor:** Felippe Pires Ferreira  
**Status do projeto:** Fase 2 — implementação local; publicação e segurança em validação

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

Aplicação local: `http://127.0.0.1:8000/`. A URL pública ainda deve ser definida após o deploy. A integração com wger foi validada no ambiente local em 09/12/2026, com 919 exercícios externos importados. A integração em produção ainda precisa ser validada.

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

Consulte [evidências de testes](docs/testes/README.md) e [procedimento de segurança](docs/seguranca/README.md). Na primeira validação local, 32 testes foram aprovados. Após as correções de segurança, o ZAP não registrou alertas altos ou médios e manteve um alerta baixo relacionado ao cabeçalho do servidor de desenvolvimento. Consulte o [relatório de segurança](docs/seguranca/relatorio.md) para resultados, tratamento e limitações.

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

A branch `main` preserva a entrega inicial até revisão. A implementação segue na branch `desenvolvimento-fase-2`; cada integrante deve registrar seus próprios commits e revisar antes do merge.

## 13. Histórico de versões

| Versão | Descrição |
|---|---|
| 0.1.0 | Documentação e protótipos da Fase 1 |
| 0.2.0 | Implementação dos fluxos principais, API e testes locais |

## 14. Limitações e próximos passos

A publicação e a validação em produção permanecem pendentes. O DAST local teve cobertura predominantemente pública; a avaliação autenticada e a verificação do alerta residual no servidor de produção ainda são necessárias. Os resultados locais estão descritos no relatório de segurança. A URL de produção será registrada após o deploy.

## 15. Licença, referências e contato

Projeto acadêmico do CEUB. Licença do código ainda não definida. Os itens externos mantêm créditos próprios; o catálogo wger é consultado conforme a licença de cada exercício.

- [Django](https://docs.djangoproject.com/)
- [wger API](https://wger.readthedocs.io/en/latest/api/api.html)
- [Template original](https://github.com/Felippe-Pires/template_projects)
- [Publicação Django no Render](https://render.com/docs/deploy-django)

Dúvidas e sugestões podem ser registradas nas issues do repositório.

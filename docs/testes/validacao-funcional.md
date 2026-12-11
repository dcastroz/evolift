# Validação funcional do Evolift

## Objetivo

Consolidar as funcionalidades implementadas e os resultados dos testes registrados pelo grupo durante a segunda fase do projeto.

## Ambiente da aplicação

- Versão de referência: `v2.0.0`.
- Framework: Django.
- Banco de dados em produção: PostgreSQL.
- Hospedagem: Render.
- Aplicação: https://evolift-cvmo.onrender.com/

## Funcionalidades implementadas

| Funcionalidade | Situação |
|---|---|
| Cadastro de usuários | Implementado |
| Login e logout | Implementado |
| Cadastro, edição e exclusão de exercícios pessoais | Implementado |
| Pesquisa de exercícios | Implementado |
| Integração com a API wger | Implementado |
| Criação e gerenciamento de fichas de treino | Implementado |
| Registro de séries, repetições e cargas | Implementado |
| Finalização de sessões | Implementado |
| Histórico de treinos | Implementado |
| Acompanhamento da evolução | Implementado |
| Geração de relatórios | Implementado |
| Exportação CSV | Implementado |
| Interface responsiva | Implementado |

## Testes automatizados

A execução final da suíte de testes registrada pelo grupo em 10/12/2026 apresentou os seguintes resultados:

- Total de testes executados: 36.
- Testes aprovados: 36.
- Testes com falha: 0.
- Taxa de aprovação: 100%.

Os testes abrangem autenticação, permissões, isolamento de dados entre usuários, gerenciamento de exercícios, gerenciamento de treinos, registro de sessões e integração externa.

## Integração externa

A integração com a API wger permite ampliar o catálogo de exercícios disponíveis na aplicação. Durante a sincronização inicial em produção, foram importados 919 exercícios, totalizando 925 registros no catálogo naquele momento.

## Regras de negócio

O sistema restringe o acesso aos dados de acordo com o usuário autenticado. Exercícios pessoais, fichas de treino e sessões são associados aos respectivos usuários.

As sessões concluídas possuem restrições de alteração, preservando a integridade do histórico de treinamento.

## Conclusão

Os resultados registrados demonstram o funcionamento das funcionalidades abrangidas pela suíte de testes automatizados. A aprovação desses testes não substitui a validação manual de todos os fluxos em produção.

Este documento consolida evidências existentes do projeto e não representa uma nova execução de testes individuais.

## Evidências

- [Resultado final dos testes](resultado-final.txt)
- [Documentação dos testes](README.md)
- [Documentação da implementação](../implementacao.md)
- [README do projeto](../../README.md)

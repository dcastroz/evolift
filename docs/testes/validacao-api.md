# API REST e validação de segurança do Evolift

## Objetivo

Consolidar as características da API REST, os mecanismos de proteção implementados e os resultados das análises de segurança registrados pelo grupo durante o desenvolvimento do Evolift.

Versão de referência: `v2.0.0`.

## API REST

A API foi desenvolvida utilizando Django REST Framework, permitindo a comunicação com os recursos da aplicação por meio de requisições HTTP e respostas estruturadas em JSON.

A documentação utiliza OpenAPI e Swagger, disponibilizando informações sobre os endpoints, parâmetros, métodos HTTP e formatos de resposta.

## Principais recursos

- Autenticação de usuários.
- Gerenciamento de exercícios.
- Gerenciamento de fichas de treino.
- Registro de sessões de treinamento.
- Consulta ao histórico.
- Acompanhamento da evolução.
- Consulta de relatórios.

## Endpoints de consulta

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/api/v1/exercises` | Consultar exercícios |
| GET | `/api/v1/workouts` | Consultar treinos |
| GET | `/api/v1/reports/summary` | Consultar relatório consolidado |

## Mecanismos de segurança

- Autenticação e controle de permissões.
- Isolamento dos dados entre usuários.
- Proteção CSRF.
- Comunicação por HTTPS e configuração de HSTS.
- Content Security Policy (CSP).
- Proteção dos cookies.
- Restrição de cache para conteúdo privado.
- Restrições de acesso entre origens.
- Configuração por variáveis de ambiente.
- Modo DEBUG desativado em produção.

## Análise estática de segurança

A análise estática foi realizada utilizando Bandit. As dependências foram verificadas com pip-audit.

O relatório final do Bandit, de 10/12/2026, apresentou:

| Indicador | Resultado |
|---|---:|
| Linhas de código analisadas | 2.242 |
| Alertas de severidade alta | 0 |
| Alertas de severidade média | 0 |
| Alertas de severidade baixa | 1 |

O alerta de severidade baixa corresponde a uma senha fictícia utilizada exclusivamente em um teste automatizado.

O pip-audit não identificou vulnerabilidades conhecidas nas dependências analisadas naquela execução.

## Análise dinâmica de segurança

A análise dinâmica foi realizada utilizando OWASP ZAP. Após as correções, o relatório final do ambiente de produção, de 09/12/2026, apresentou:

| Severidade | Quantidade |
|---|---:|
| Alta | 0 |
| Média | 0 |
| Baixa | 0 |
| Informativa | 3 |

## Correções realizadas

Durante o desenvolvimento, foram implementadas melhorias nos cabeçalhos HTTP, na política de segurança de conteúdo, nas configurações dos cookies e nas restrições de acesso entre origens. Em produção, foi corrigida a configuração permissiva de CORS dos arquivos estáticos.

As análises foram executadas novamente após as correções para verificar seus resultados.

## Testes automatizados

A suíte final apresentou 36 testes executados e aprovados, incluindo verificações de autenticação, permissões, operações da API e mecanismos de segurança.

## Limitações

A análise dinâmica final foi realizada de forma passiva e sem autenticação. Os resultados representam o escopo analisado e não garantem a inexistência de outras vulnerabilidades.

Este documento consolida evidências existentes do projeto e não representa uma nova execução de testes individuais.

## Conclusão

Os registros demonstram a aplicação de práticas de segurança durante o desenvolvimento, incluindo a identificação de problemas, implementação de correções e execução de novas análises.

## Referências

- [Documentação Swagger](https://evolift-cvmo.onrender.com/api/v1/docs/)
- [Especificação OpenAPI](../api/openapi.yaml)
- [Relatório de segurança](../seguranca/relatorio.md)
- [Relatório final do Bandit](../seguranca/sast/bandit-20261210-142252.json)
- [Relatório final do pip-audit](../seguranca/sast/pip-audit-20261210-142252.json)
- [Relatório final do OWASP ZAP em produção](../seguranca/dast/producao-final-20261209-171957.html)
- [Resultado final dos testes](resultado-final.txt)

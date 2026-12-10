# Checklist de entrega — Fase 2

- [x] Código Django, migrations, dependências e estrutura de templates.
- [x] Cadastro, busca, relatório exportável, API REST e implementação do adaptador wger.
- [x] Testes locais automatizados e schema OpenAPI validados.
- [x] Instalar dependências no ambiente do grupo e repetir os testes: 36/36 aprovados em 10/12/2026.
- [ ] Testar o fluxo completo no navegador e obter evidências.
- [x] Sincronizar catálogo real da wger: 919 exercícios em produção; créditos exibidos.
- [x] Publicar aplicação em HTTPS e configurar PostgreSQL: https://evolift-cvmo.onrender.com/.
- [x] Executar Bandit, pip-audit e OWASP ZAP; corrigir os alertas DAST e repetir.
- [x] Conferir as métricas do Bandit definitivo: 0 altos, 0 médios, 1 baixo (B106 em teste automatizado, contextualizado no relatório).
- [x] Registrar URL pública, documentação da API e resultados no README.
- [x] Conferir cabeçalhos HTTPS em produção: HTTP 200 e proteções presentes.
- [ ] Confirmar redirecionamento de HTTP para HTTPS e revisar arquivos brutos antes de versionar.
- [ ] Revisar contribuições de cada integrante e integrar a branch de trabalho.
- [ ] Criar tag de entrega e ensaiar demonstração.

## Apresentação sugerida

Davi: problema, público-alvo, arquitetura e fluxo do repositório. Lucas: interface, CRUD, ficha, sessão e evolução. Eduardo: API REST, wger, banco, publicação e evidências de segurança. Esta divisão é uma sugestão; ajustar à contribuição real de cada integrante.

Demonstração: entrar com conta fictícia, buscar exercício, criar treino, adicionar exercício, iniciar sessão, salvar uma série, concluir e consultar histórico/relatório. Mostrar Swagger, documentação e resultados reais de segurança. Não apresentar a execução local como publicação.

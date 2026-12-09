# Testes da Fase 2

Executar na raiz, com ambiente virtual ativo e `.env` configurado:

```powershell
python src/manage.py check
python src/manage.py makemigrations --check --dry-run
python src/manage.py test accounts exercises workouts integrations api reports --verbosity 2
python src/manage.py spectacular --file docs/api/openapi.yaml --validate
```

A suíte usa o banco temporário do Django. A integração wger é verificada por respostas simuladas, incluindo importação, deduplicação e falhas com/sem cache. O acesso real à API externa deve ser testado separadamente: `python src/manage.py sincronizar_wger`.

## Roteiro manual

| Caso | Procedimento | Resultado esperado |
|---|---|---|
| Cadastro | Criar conta fictícia, tentar repetir e-mail | Conta comum criada; duplicidade rejeitada |
| Autenticação | Entrar, sair e tentar abrir dashboard | Redirecionamento para login |
| Catálogo | Pesquisar, cadastrar, editar e excluir exercício pessoal | CRUD funcional, filtros e mensagens |
| wger | Sincronizar e selecionar exercício importado | Origem e créditos exibidos; falha preserva catálogo local |
| Treino | Criar ficha e adicionar exercícios | Ordem mantida |
| Sessão | Iniciar, registrar série, editar carga e finalizar | Resumo com totais reais; sessão não editável depois |
| Histórico | Remover item da ficha e abrir sessão concluída | Série e referência ao exercício preservadas |
| Relatório | Filtrar período e exportar CSV | Dados do usuário e período corretos |
| Evolução | Registrar duas sessões do mesmo exercício | Gráfico com cargas máximas reais |
| Isolamento | Tentar URL de treino/sessão de outra conta | 404 |
| Administração | Entrar com administrador e pesquisar catálogo geral | Sem históricos pessoais ou exercícios particulares |
| REST | Abrir Swagger e testar com sessão/CSRF | JSON, status HTTP e paginação coerentes |
| Responsividade | Redimensionar navegador para celular | Menus e formulários acessíveis |

A execução em navegador automatizado não pôde ser concluída no ambiente de validação (bloqueio de navegação local do Chromium). Por isso não há capturas de tela geradas como evidência. O grupo deve registrar capturas reais de seu ambiente após executar o roteiro.

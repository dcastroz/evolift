# Implementação — Fase 2

A estrutura preserva as sete entidades da Fase 1. O usuário utiliza autenticação nativa Django por e-mail e campos `is_active` e `date_joined` mapeados às colunas lógicas. As senhas são armazenadas com hash. O catálogo geral é administrado pelo Django Admin e pela API administrativa; os históricos não são registrados no painel.

SQLite foi escolhido para desenvolvimento e PostgreSQL para produção. A API utiliza Django REST Framework, paginação por `limit` e `offset` (20 por padrão, 100 no máximo) e sessões com CSRF. O frontend é Django Templates, CSS e JavaScript, com a paleta original e logo em SVG. Poppins é usada se disponível no dispositivo, com Arial como alternativa. Não foram adicionadas bibliotecas de gráficos; a evolução é exibida em SVG calculado a partir das cargas máximas das sessões.

O início de sessão na interface copia os exercícios planejados; na API, o contrato inicial permite iniciar uma sessão vazia e adicionar exercícios em seguida. A conclusão é transacional. Os registros são preservados quando uma referência da ficha é removida, usando SET_NULL; exclusões com dependências históricas são bloqueadas. O nome atual do treino ou exercício é mostrado no histórico; cargas, repetições e demais registros originais não são alterados. Não foi acrescentada uma funcionalidade de ocultação de itens referenciados.

A integração wger pagina o catálogo, identifica idiomas, preserva licenças e autores, aceita itens com atribuição aberta reconhecida e salva a última cópia válida no banco. A atualização é limitada e o cache evita repetição no mesmo processo; a atualização real requer verificação de acesso à API. Não são copiadas imagens externas nem enviados dados pessoais.

O perfil administrativo permite gerenciamento de contas comuns, sem promover perfis ou alterar administradores pela API. Criação de administradores é uma operação local de manutenção via `createsuperuser`. A opção de promover contas por API foi deliberadamente deixada fora por segurança; o contrato já previa validações próprias para esse caso.

As evidências de publicação e segurança precisam ser completadas com dados reais da execução.

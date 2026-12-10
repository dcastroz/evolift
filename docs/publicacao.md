# Publicação

O projeto possui `render.yaml` para criar serviço Python e banco PostgreSQL. Os planos e custos devem ser conferidos antes de confirmar a criação. A conta de hospedagem e o acesso ao GitHub são operações da equipe.

1. Envie a versão revisada ao GitHub e abra um pull request da branch de desenvolvimento para `main`. Revise os testes antes de integrar.
2. Em https://dashboard.render.com/, entre com GitHub e escolha **New > Blueprint**. Selecione `dcastroz/evolift` e a branch contendo o `render.yaml`.
3. Confira o plano do serviço e do banco, o custo e a duração disponíveis. Não confirme se houver cobrança não autorizada. Autorize a criação e acompanhe o build.
4. O build instala dependências e coleta estáticos. O start executa migrations, prepara o catálogo e inicia Gunicorn. O Render fornece `DATABASE_URL` e `RENDER_EXTERNAL_HOSTNAME`; a chave Django é gerada pela plataforma. Não publique valores secretos.
5. Abra a URL HTTPS gerada, `/health/`, `/admin/`, `/api/v1/docs/` e teste cadastro, login, ficha, série, resumo, relatório e wger.
6. Crie uma conta fictícia para avaliação pela página de cadastro. Para administrador, use o terminal Shell do serviço se disponível e execute `python src/manage.py createsuperuser`. Caso o plano não ofereça Shell, utilize uma execução temporária autorizada pela plataforma; não exponha senhas pelo repositório ou build logs.
7. Registre no README a URL pública, a documentação Swagger e a tag/commit final. Mantenha o serviço e banco ativos durante a avaliação.

Alternativa manual: crie um PostgreSQL no Render, configure um Web Service Python apontando para o repositório, build `bash scripts/build.sh`, start `python src/manage.py migrate --noinput && python src/manage.py popular_demo && gunicorn --chdir src config.wsgi:application --bind 0.0.0.0:$PORT`, e defina `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_TRUST_PROXY=True`. O host público é obtido de `RENDER_EXTERNAL_HOSTNAME`.

Referência: https://render.com/docs/deploy-django. A configuração de produção deve ser testada na hospedagem; nenhuma publicação foi realizada automaticamente.

from urllib.parse import urlparse
from html import unescape

import requests
from django.core.cache import cache
from django.db import transaction
from django.utils.html import strip_tags
from exercises.models import Exercicio

BASE = 'https://wger.de/api/v2/'


class CatalogoIndisponivel(Exception):
    pass


def paginas(endpoint):
    url = BASE + endpoint + '/?limit=100'
    visitadas = set()
    with requests.Session() as cliente:
        for _ in range(30):
            if not url:
                return
            parsed = urlparse(url)
            if parsed.scheme != 'https' or parsed.netloc != 'wger.de' or not parsed.path.startswith('/api/v2/') or url in visitadas:
                raise CatalogoIndisponivel('Paginação inválida')
            visitadas.add(url)
            resposta = cliente.get(url, timeout=(3, 8), allow_redirects=False)
            # Não repetir chamadas em caso de rate limit.
            if resposta.status_code != 200:
                raise CatalogoIndisponivel(f'HTTP {resposta.status_code}')
            dados = resposta.json()
            if not isinstance(dados, dict) or not isinstance(dados.get('results'), list):
                raise CatalogoIndisponivel('Resposta inválida')
            yield from dados['results']
            url = dados.get('next')
        if url:
            raise CatalogoIndisponivel('Limite de páginas atingido')


def texto(valor):
    return unescape(strip_tags(str(valor or ''))).strip()


def normalizar(item, idiomas, licencas):
    traducoes = [t for t in item.get('translations', []) if isinstance(t, dict)]
    ordem = {v: i for i, v in enumerate(idiomas)}
    traducoes = sorted((t for t in traducoes if t.get('language') in ordem), key=lambda t: ordem[t['language']])
    for t in traducoes:
        lic = t.get('license') or item.get('license')
        if not isinstance(lic, dict):
            lic = licencas.get(lic, {})
        nome_lic = texto(lic.get('full_name') or lic.get('short_name') or lic.get('name'))
        url_lic = lic.get('url') or lic.get('url_license') or ''
        autor = texto(t.get('license_author') or item.get('license_author'))
        nome = texto(t.get('name'))
        if not nome or not nome_lic or not autor or not isinstance(url_lic, str) or urlparse(url_lic).scheme not in ('https', 'http'):
            continue
        # Somente licenças CC BY, BY-SA e CC0; preserva a atribuição.
        lic_url = urlparse(url_lic)
        caminho = lic_url.path.lower()
        if lic_url.hostname not in ('creativecommons.org', 'www.creativecommons.org') or not caminho.startswith(('/licenses/by/', '/licenses/by-sa/', '/publicdomain/zero/')):
            continue
        categoria = item.get('category') or {}
        equipamentos = item.get('equipment') or []
        return dict(nome=nome[:200], descricao=texto(t.get('description')), grupo_muscular=texto(categoria.get('name') if isinstance(categoria, dict) else categoria)[:100] or 'Não informado', equipamento=', '.join(texto(e.get('name')) for e in equipamentos if isinstance(e, dict))[:100], licenca_origem=nome_lic[:200], url_licenca=url_lic[:500], autor_origem=autor)
    return None


def atualizar_catalogo():
    existentes = Exercicio.objects.filter(origem='wger')
    if cache.get('wger_atualizado') and existentes.exists():
        return {'mensagem': 'Catálogo atualizado recentemente.', 'desatualizado': False}
    if not cache.add('wger_em_atualizacao', True, timeout=300):
        if existentes.exists():
            return {'mensagem': 'Atualização em andamento; exibindo catálogo local.', 'desatualizado': True}
        raise CatalogoIndisponivel('Atualização em andamento')
    try:
        linguas = list(paginas('language'))
        pt = [x['id'] for x in linguas if str(x.get('short_name', '')).lower().startswith('pt') or 'portug' in str(x.get('full_name', '')).lower()]
        en = [x['id'] for x in linguas if x.get('short_name') == 'en']
        licencas = {x['id']: x for x in paginas('license')}
        registros = []
        for item in paginas('exerciseinfo'):
            dados = normalizar(item, pt + en, licencas)
            if dados and isinstance(item.get('id'), int) and item['id'] > 0:
                registros.append((item['id'], dados))
        if not registros:
            raise CatalogoIndisponivel('Nenhum registro com atribuição completa')
        with transaction.atomic():
            for identificador, dados in registros:
                Exercicio.objects.update_or_create(origem='wger', id_externo=identificador, defaults=dados)
        cache.set('wger_atualizado', True, 86400)
        return {'mensagem': f'{len(registros)} exercícios sincronizados com a wger.', 'desatualizado': False}
    except (requests.RequestException, ValueError, TypeError, KeyError, AttributeError, CatalogoIndisponivel) as exc:
        if existentes.exists():
            return {'mensagem': 'wger indisponível; utilizando a última cópia local.', 'desatualizado': True}
        raise CatalogoIndisponivel('Catálogo sem cópia local') from exc
    finally:
        cache.delete('wger_em_atualizacao')

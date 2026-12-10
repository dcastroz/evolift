from unittest.mock import patch
from django.test import TestCase
from django.core.cache import cache
from exercises.models import Exercicio
from .services import atualizar_catalogo, CatalogoIndisponivel


class CatalogoTests(TestCase):
    def setUp(self):cache.clear()
    def tearDown(self):cache.clear()

    def fonte(self, endpoint):
        return iter({'language':[{'id':5,'short_name':'pt'}], 'license':[{'id':1,'full_name':'CC BY-SA 4.0','url':'https://creativecommons.org/licenses/by-sa/4.0/'}], 'exerciseinfo':[{'id':10,'category':{'name':'Peitoral'},'equipment':[{'name':'Barra'}],'translations':[{'language':5,'name':'Supino','description':'<p>Movimento</p>','license':1,'license_author':'Autor fictício'}]}]}[endpoint])

    @patch('integrations.services.paginas')
    def test_importacao(self,mock):
        mock.side_effect=self.fonte
        atualizar_catalogo()
        e=Exercicio.objects.get(origem='wger')
        self.assertEqual(e.nome,'Supino')
        self.assertEqual(e.descricao,'Movimento')
        self.assertEqual(e.autor_origem,'Autor fictício')
        cache.clear()
        atualizar_catalogo()
        self.assertEqual(Exercicio.objects.count(),1)

    @patch('integrations.services.paginas',side_effect=CatalogoIndisponivel('offline'))
    def test_sem_cache(self,mock):
        with self.assertRaises(CatalogoIndisponivel):atualizar_catalogo()

    @patch('integrations.services.paginas',side_effect=CatalogoIndisponivel('offline'))
    def test_com_cache(self,mock):
        Exercicio.objects.create(nome='Supino',origem='wger',grupo_muscular='Peitoral',id_externo=1)
        self.assertTrue(atualizar_catalogo()['desatualizado'])
        self.assertEqual(Exercicio.objects.count(),1)

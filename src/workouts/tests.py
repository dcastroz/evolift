from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from accounts.models import Usuario
from exercises.models import Exercicio
from .models import Treino, SessaoTreino, Serie
from . import services


class FluxoTreinoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = Usuario.objects.create_user(email='atleta@example.com', nome='Atleta', password='TesteSeguro@123')
        cls.outro = Usuario.objects.create_user(email='outro@example.com', nome='Outro', password='TesteSeguro@123')
        cls.exercicio = Exercicio.objects.create(nome='Supino', grupo_muscular='Peitoral', origem='geral')
        cls.privado = Exercicio.objects.create(nome='Privado', grupo_muscular='Costas', origem='pessoal', usuario=cls.outro)
        cls.treino = Treino.objects.create(nome='Treino A', usuario=cls.user)
        cls.item = services.adicionar_ao_treino(cls.user, cls.treino.pk, cls.exercicio.pk, 1)

    def setUp(self):
        self.client.force_login(self.user)

    def test_fluxo_web(self):
        self.assertEqual(self.client.get(reverse('treinos')).status_code, 200)
        self.assertEqual(self.client.get(reverse('treino_detalhe', args=[self.treino.pk])).status_code, 200)
        resposta = self.client.post(reverse('treino_iniciar', args=[self.treino.pk]))
        sessao = SessaoTreino.objects.get(usuario=self.user)
        self.assertRedirects(resposta, reverse('sessao', args=[sessao.pk]))
        item = sessao.exercicios.get()
        self.assertRedirects(self.client.post(reverse('serie_criar', args=[sessao.pk, item.pk]), {'numero':1,'repeticoes':10,'carga_kg':'40.50'}), reverse('sessao', args=[sessao.pk]))
        serie = item.series.get()
        self.assertEqual(float(serie.carga_kg), 40.5)
        self.assertRedirects(self.client.post(reverse('serie_editar', args=[sessao.pk,item.pk,serie.pk]), {'numero':1,'repeticoes':8,'carga_kg':'50'}),reverse('sessao',args=[sessao.pk]))
        self.assertRedirects(self.client.post(reverse('sessao_finalizar', args=[sessao.pk])), reverse('sessao', args=[sessao.pk]))
        sessao.refresh_from_db()
        self.assertEqual(services.resumo(sessao)['volume_kg'], 400)
        for rota in ['historico','evolucao','relatorios','dashboard']:
            self.assertEqual(self.client.get(reverse(rota)).status_code, 200)
        resposta = self.client.get(reverse('relatorios'), {'format':'csv'})
        self.assertContains(resposta, 'Supino')

    def test_acesso_de_terceiro(self):
        sessao=services.iniciar(self.user,self.treino.pk,True)
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(reverse('treino_detalhe',args=[self.treino.pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('sessao',args=[sessao.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('sessao_finalizar',args=[sessao.pk])).status_code,404)

    def test_preserva_historico(self):
        sessao=services.iniciar(self.user,self.treino.pk,True)
        item=sessao.exercicios.get()
        services.registrar_serie(self.user,sessao.pk,item.pk,{'numero':1,'repeticoes':8,'carga_kg':40})
        services.finalizar(self.user,sessao.pk)
        self.item.delete()
        item.refresh_from_db()
        self.assertIsNone(item.treino_exercicio_id)
        self.assertEqual(item.series.count(),1)
        with self.assertRaises(ProtectedError):self.treino.delete()
        with self.assertRaises(ProtectedError):self.exercicio.delete()

    def test_sessao_concluida_nao_altera(self):
        sessao=services.iniciar(self.user,self.treino.pk,True)
        item=sessao.exercicios.get()
        services.finalizar(self.user,sessao.pk)
        with self.assertRaises(services.Conflito):services.registrar_serie(self.user,sessao.pk,item.pk,{'numero':1,'repeticoes':8,'carga_kg':40})
        with self.assertRaises(services.Conflito):services.finalizar(self.user,sessao.pk)

    def test_rollback_resumo(self):
        sessao=services.iniciar(self.user,self.treino.pk,True)
        with patch('workouts.services.resumo',side_effect=RuntimeError('falha simulada')):
            with self.assertRaises(RuntimeError):services.finalizar(self.user,sessao.pk)
        sessao.refresh_from_db()
        self.assertEqual(sessao.status,'em_andamento')
        self.assertIsNone(sessao.finalizado_em)

    def test_serie_invalida(self):
        sessao=services.iniciar(self.user,self.treino.pk,True)
        item=sessao.exercicios.get()
        with self.assertRaises(ValidationError):services.registrar_serie(self.user,sessao.pk,item.pk,{'numero':1,'repeticoes':0,'carga_kg':-1})
        self.assertFalse(Serie.objects.exists())

from django.test import TestCase
from rest_framework.test import APIClient
from accounts.models import Usuario
from exercises.models import Exercicio


class ApiTests(TestCase):
    def setUp(self):
        self.user=Usuario.objects.create_user(email='api@example.com',nome='Atleta',password='TesteSeguro@123')
        self.outro=Usuario.objects.create_user(email='outro@example.com',nome='Outro',password='TesteSeguro@123')
        self.client=APIClient()
        self.client.force_authenticate(self.user)
        self.base='/api/v1/'

    def test_fluxo(self):
        def post(path,d,status=201):
            r=self.client.post(self.base+path,d,format='json')
            self.assertEqual(r.status_code,status,r.data)
            return r.data
        e=post('exercises',{'name':'Supino','muscle_group':'Peitoral','origin':'geral'})
        self.assertEqual(e['origin'],'pessoal')
        t=post('workouts',{'name':'A'})
        te=post(f'workouts/{t["id"]}/exercises',{'exercise_id':e['id'],'position':1})
        sessao=post('workout-sessions',{'workout_id':t['id']})
        path=f'workout-sessions/{sessao["id"]}'
        item=post(path+'/exercises',{'exercise_id':e['id'],'position':1,'workout_exercise_id':te['id']})
        sets=path+f'/exercises/{item["id"]}/sets'
        post(sets,{'number':1,'repetitions':10,'load_kg':40})
        self.assertEqual(self.client.post(self.base+sets,{'number':1,'repetitions':10,'load_kg':40},format='json').status_code,409)
        dados=post(path+'/finish',{},200)
        self.assertEqual(dados['summary']['total_repetitions'],10)
        self.assertEqual(self.client.post(self.base+sets,{'number':2,'repetitions':10,'load_kg':40},format='json').status_code,409)
        self.assertEqual(self.client.get(self.base+'reports/summary').data['sets_logged'],1)
        self.assertEqual(self.client.get(self.base+'progress',{'exercise_id':e['id']}).data['points'][0]['max_load'],40)
        self.client.force_authenticate(self.outro)
        self.assertEqual(self.client.get(self.base+path).status_code,404)
        self.assertEqual(self.client.get(self.base+f'exercises/{e["id"]}').status_code,404)
        self.assertEqual(self.client.get(self.base+'reports/summary').data['sets_logged'],0)

    def test_admin_e_nao_autenticado(self):
        self.assertEqual(self.client.get(self.base+'admin/users').status_code,403)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.base+'workouts').status_code,401)

    def test_csrf(self):
        c=APIClient(enforce_csrf_checks=True)
        self.assertEqual(c.post(self.base+'auth/login',{'email':'api@example.com','password':'TesteSeguro@123'},format='json').status_code,403)
        token=c.get(self.base+'csrf').data['csrfToken']
        r=c.post(self.base+'auth/login',{'email':'api@example.com','password':'TesteSeguro@123'},format='json',HTTP_X_CSRFTOKEN=token)
        self.assertEqual(r.status_code,200)
        self.assertEqual(c.post(self.base+'workouts',{'name':'A'},format='json').status_code,403)
        token=c.get(self.base+'csrf').data['csrfToken']
        self.assertEqual(c.post(self.base+'workouts',{'name':'A'},format='json',HTTP_X_CSRFTOKEN=token).status_code,201)

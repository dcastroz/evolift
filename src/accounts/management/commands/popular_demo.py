from getpass import getpass
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from accounts.models import Usuario
from exercises.models import Exercicio
from workouts.models import Treino
from workouts.services import adicionar_ao_treino, iniciar, registrar_serie, finalizar


class Command(BaseCommand):
    help = 'Cria exercícios gerais e, opcionalmente, uma conta de demonstração com histórico fictício.'

    def add_arguments(self, parser):
        parser.add_argument('--email', help='E-mail fictício para a conta de demonstração')

    @transaction.atomic
    def handle(self, *args, **options):
        catalogo = [('Supino reto','Peitoral','Barra'), ('Agachamento livre','Quadríceps','Barra'), ('Puxada alta','Costas','Polia'), ('Rosca direta','Bíceps','Barra'), ('Elevação lateral','Ombros','Halteres'), ('Remada baixa','Costas','Polia')]
        itens = []
        for nome, grupo, equipamento in catalogo:
            obj = Exercicio.objects.filter(origem='geral', nome=nome).first()
            if not obj:
                obj = Exercicio.objects.create(origem='geral', nome=nome, grupo_muscular=grupo, equipamento=equipamento)
            itens.append(obj)
        email = options.get('email')
        if email:
            if Usuario.objects.filter(email__iexact=email).exists():
                raise CommandError('A conta já existe. Escolha outro e-mail de demonstração.')
            usuario = Usuario(email=email, nome='Atleta Demonstração')
            senha = getpass('Senha da conta de demonstração: ')
            try:
                validate_password(senha, usuario)
            except ValidationError as exc:
                raise CommandError('; '.join(exc.messages)) from exc
            usuario = Usuario.objects.create_user(email=email, nome='Atleta Demonstração', password=senha)
            treino = Treino.objects.create(usuario=usuario, nome='Treino A — superiores')
            for i, obj in enumerate([itens[0], itens[2], itens[3]], 1):
                adicionar_ao_treino(usuario, treino.pk, obj.pk, i)
            sessao = iniciar(usuario, treino.pk, True)
            for item in sessao.exercicios.all():
                registrar_serie(usuario, sessao.pk, item.pk, {'numero':1, 'repeticoes':10, 'carga_kg':20})
                registrar_serie(usuario, sessao.pk, item.pk, {'numero':2, 'repeticoes':8, 'carga_kg':25})
            finalizar(usuario, sessao.pk)
            self.stdout.write(self.style.SUCCESS('Conta de demonstração e histórico fictício criados.'))
        self.stdout.write(self.style.SUCCESS('Catálogo geral preparado.'))

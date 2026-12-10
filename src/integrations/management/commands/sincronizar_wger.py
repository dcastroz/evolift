from django.core.management.base import BaseCommand, CommandError
from integrations.services import atualizar_catalogo, CatalogoIndisponivel


class Command(BaseCommand):
    help = 'Sincroniza os exercícios públicos licenciados da wger.'

    def handle(self, *args, **options):
        try:
            resultado = atualizar_catalogo()
        except CatalogoIndisponivel as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(resultado['mensagem'])

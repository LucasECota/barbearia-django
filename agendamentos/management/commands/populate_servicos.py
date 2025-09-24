from django.core.management.base import BaseCommand
from agendamentos.models import Servico

class Command(BaseCommand):
    help = 'Popula o banco de dados com serviços iniciais'

    def handle(self, *args, **options):
        servicos = [
            {'nome': 'Corte de Cabelo', 'preco': 30.00, 'duracao': 45},
            {'nome': 'Barba', 'preco': 15.00, 'duracao': 30},
            {'nome': 'Sobrancelha', 'preco': 15.00, 'duracao': 20},
        ]
        
        for servico_data in servicos:
            servico, created = Servico.objects.get_or_create(
                nome=servico_data['nome'],
                defaults={'preco': servico_data['preco'], 'duracao': servico_data['duracao']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Serviço "{servico.nome}" criado com sucesso'))
            else:
                self.stdout.write(self.style.WARNING(f'Serviço "{servico.nome}" já existe'))
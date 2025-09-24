from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Servico(models.Model):
    nome = models.CharField(max_length=100)
    preco = models.DecimalField(max_digits=6, decimal_places=2)
    duracao = models.IntegerField(help_text="Duração em minutos")
    
    def __str__(self):
        return self.nome

class Agendamento(models.Model):
    HORARIOS = [
        ('08:00', '08:00'),
        ('09:00', '09:00'),
        ('10:00', '10:00'),
        ('11:00', '11:00'),
        ('12:00', '12:00'),
        ('13:00', '13:00'),
        ('14:00', '14:00'),
        ('15:00', '15:00'),
        ('16:00', '16:00'),
        ('17:00', '17:00'),
    ]
    
    cliente = models.ForeignKey(User, on_delete=models.CASCADE)
    servico = models.ForeignKey(Servico, on_delete=models.CASCADE)
    data = models.DateField()
    horario = models.CharField(max_length=5, choices=HORARIOS)
    confirmado = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['data', 'horario']
    
    def __str__(self):
        return f"{self.cliente.username} - {self.servico.nome} - {self.data} {self.horario}"
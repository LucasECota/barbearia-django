from django.contrib import admin
from .models import Servico, Agendamento

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'preco', 'duracao']

@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'servico', 'data', 'horario', 'confirmado']
    list_filter = ['data', 'confirmado', 'servico']
    search_fields = ['cliente__username', 'servico__nome']
    list_editable = ['confirmado']
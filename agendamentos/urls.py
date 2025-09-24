from django.urls import path
from . import views

urlpatterns = [
    # URLs existentes
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('agendar/', views.agendar, name='agendar'),
    path('meus-agendamentos/', views.meus_agendamentos, name='meus_agendamentos'),
    path('horarios-disponiveis/', views.horarios_disponiveis, name='horarios_disponiveis'),
    
    # NOVAS URLs para o painel do dono
    path('painel-dono/', views.painel_dono, name='painel_dono'),
    path('confirmar-agendamento/<int:agendamento_id>/', views.confirmar_agendamento, name='confirmar_agendamento'),
    path('cancelar-agendamento/<int:agendamento_id>/', views.cancelar_agendamento, name='cancelar_agendamento'),
    path('editar-agendamento/<int:agendamento_id>/', views.editar_agendamento, name='editar_agendamento'),
]
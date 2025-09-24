# agendamentos/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Servico, Agendamento
from .forms import AgendamentoForm
from datetime import datetime, date
from django.contrib.auth import authenticate, login as auth_login
from django.shortcuts import render, redirect
from django.contrib import messages

# Views existentes (já estão no seu código)
def home(request):
    servicos = Servico.objects.all()
    return render(request, 'agendamentos/home.html', {'servicos': servicos})

def cadastro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'Cadastro realizado com sucesso!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'agendamentos/cadastro.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('home')  # ajuste para sua rota principal
        else:
            messages.error(request, 'Usuário ou senha inválidos.')

    return render(request, 'registration/login.html')

@login_required
def agendar(request):
    # Buscar todos os serviços disponíveis
    servicos = Servico.objects.all()
    
    if request.method == 'POST':
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            agendamento = form.save(commit=False)
            agendamento.cliente = request.user
            
            if Agendamento.objects.filter(data=agendamento.data, horario=agendamento.horario).exists():
                messages.error(request, 'Este horário já está ocupado. Por favor, escolha outro.')
                return render(request, 'agendamentos/agendar.html', {
                    'form': form,
                    'servicos': servicos  # Passar serviços mesmo em caso de erro
                })
            
            agendamento.save()
            messages.success(request, 'Agendamento realizado com sucesso!')
            return redirect('meus_agendamentos')
    else:
        form = AgendamentoForm()
    
    return render(request, 'agendamentos/agendar.html', {
        'form': form,
        'servicos': servicos  # Passar serviços para o template
    })

@login_required
def meus_agendamentos(request):
    agendamentos = Agendamento.objects.filter(cliente=request.user).order_by('data', 'horario')
    return render(request, 'agendamentos/meus_agendamentos.html', {'agendamentos': agendamentos})

def horarios_disponiveis(request):
    if request.method == 'GET' and 'data' in request.GET:
        data_str = request.GET['data']
        try:
            data = datetime.strptime(data_str, '%Y-%m-%d').date()
            
            if data < date.today():
                return JsonResponse({'horarios': []})
            
            horarios_ocupados = Agendamento.objects.filter(data=data).values_list('horario', flat=True)
            
            todos_horarios = [h[0] for h in Agendamento.HORARIOS]
            horarios_disponiveis = [h for h in todos_horarios if h not in horarios_ocupados]
            
            return JsonResponse({'horarios': horarios_disponiveis})
        except ValueError:
            return JsonResponse({'horarios': []})
    
    return JsonResponse({'horarios': []})

# NOVAS VIEWS PARA O PAINEL DO DONO (ADICIONE ESTAS)

@staff_member_required
def painel_dono(request):
    """
    Painel administrativo para o dono da barbearia
    Acessível apenas para usuários com is_staff=True
    """
    # Filtros
    data_filtro = request.GET.get('data')
    confirmado_filtro = request.GET.get('confirmado')
    
    # Buscar todos os agendamentos ordenados por data e horário
    agendamentos = Agendamento.objects.all().order_by('data', 'horario')
    
    # Aplicar filtros se existirem
    if data_filtro:
        agendamentos = agendamentos.filter(data=data_filtro)
    if confirmado_filtro:
        confirmado_filtro = confirmado_filtro.lower() == 'true'
        agendamentos = agendamentos.filter(confirmado=confirmado_filtro)
    
    # Estatísticas para o dashboard
    total_agendamentos = agendamentos.count()
    confirmados = agendamentos.filter(confirmado=True).count()
    pendentes = agendamentos.filter(confirmado=False).count()
    
    # Calcular faturamento total
    faturamento_total = sum(agendamento.servico.preco for agendamento in agendamentos if agendamento.confirmado)
    
    # Agrupar por data para melhor organização
    agendamentos_por_data = {}
    for agendamento in agendamentos:
        data_str = agendamento.data.strftime('%d/%m/%Y')
        if data_str not in agendamentos_por_data:
            agendamentos_por_data[data_str] = []
        agendamentos_por_data[data_str].append(agendamento)
    
    context = {
        'agendamentos_por_data': agendamentos_por_data,
        'total_agendamentos': total_agendamentos,
        'confirmados': confirmados,
        'pendentes': pendentes,
        'faturamento_total': faturamento_total,
        'data_filtro': data_filtro,
        'confirmado_filtro': confirmado_filtro,
    }
    
    return render(request, 'agendamentos/painel_dono.html', context)

@staff_member_required
def confirmar_agendamento(request, agendamento_id):
    """
    Confirma um agendamento pendente
    """
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)
    
    if not agendamento.confirmado:
        agendamento.confirmado = True
        agendamento.save()
        messages.success(request, f'Agendamento de {agendamento.cliente.username} confirmado com sucesso!')
    else:
        messages.warning(request, f'Agendamento de {agendamento.cliente.username} já estava confirmado.')
    
    return redirect('painel_dono')

@staff_member_required
def cancelar_agendamento(request, agendamento_id):
    """
    Cancela um agendamento
    """
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)
    cliente_nome = agendamento.cliente.username
    
    agendamento.delete()
    messages.success(request, f'Agendamento de {cliente_nome} cancelado com sucesso!')
    
    return redirect('painel_dono')

@staff_member_required
def editar_agendamento(request, agendamento_id):
    """
    Edita um agendamento existente
    """
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)
    
    if request.method == 'POST':
        form = AgendamentoForm(request.POST, instance=agendamento)
        if form.is_valid():
            # Verificar se o novo horário está disponível (excluindo o próprio agendamento)
            novo_data = form.cleaned_data['data']
            novo_horario = form.cleaned_data['horario']
            
            conflito = Agendamento.objects.filter(
                data=novo_data, 
                horario=novo_horario
            ).exclude(id=agendamento_id).exists()
            
            if conflito:
                messages.error(request, 'Este horário já está ocupado. Por favor, escolha outro.')
            else:
                form.save()
                messages.success(request, 'Agendamento atualizado com sucesso!')
                return redirect('painel_dono')
    else:
        form = AgendamentoForm(instance=agendamento)
    
    return render(request, 'agendamentos/editar_agendamento.html', {
        'form': form, 
        'agendamento': agendamento
    })
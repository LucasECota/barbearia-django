# agendamentos/forms.py
from django import forms
from .models import Agendamento
from datetime import date

class AgendamentoForm(forms.ModelForm):
    class Meta:
        model = Agendamento
        fields = ['servico', 'data', 'horario']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date', 'min': date.today().isoformat()}),
        }
    
    def clean_data(self):
        data = self.cleaned_data.get('data')
        if data and data < date.today():
            raise forms.ValidationError("Não é possível agendar para datas passadas.")
        return data
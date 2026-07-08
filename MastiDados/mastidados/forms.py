from django import forms
from .models import PerfilEmpreendedor

class AjustesPerfilForm(forms.ModelForm):
    class Meta:
        model = PerfilEmpreendedor
        fields = ['ramo_atuacao', 'meta_faturamento_mensal']
        widgets = {
            'ramo_atuacao': forms.Select(attrs={'class': 'w-full p-3 bg-white border border-gray-300 rounded-xl text-sm focus:ring-green-500'}),
            'meta_faturamento_mensal': forms.NumberInput(attrs={
                'class': 'w-full p-3 bg-white border border-gray-300 rounded-xl text-lg font-bold text-gray-900 focus:ring-2 focus:ring-green-500',
                'placeholder': '0.00'
            }),
        }
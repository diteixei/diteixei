from django import forms
from django.core.exceptions import ValidationError
from .models import Clientes, Peticionar, Processos


class Clientes(forms.ModelForm):
    class Meta:
        model = Clientes
        fields = '__all__'

    def mensagem_Cpf(self):
        Cpf = self.cleaned_data.get('Cpf')

        if Cpf is not None and len(str(Cpf)) != 11:
            raise forms.ValidationError('Preencha os 11 dígitos do CPF')

        return Cpf
    
    def mensagem_Telefone(self):
        Telefone = self.cleaned_data.get('Telefone')

        if Telefone is not None and len(str(Telefone)) != 11:
            raise forms.ValidationError('Preencha o telefone incluindo o DDD')

        return Telefone
    
    def mensagem_Cep(self):
        Cep = self.cleaned_data.get('Cep')

        if Cep is not None and len(str(Cep)) != 8:
            raise forms.ValidationError('Preencha os 8 dígitos do CEP')

        return Cep

    
class Processos(forms.ModelForm):
    class Meta:
        fields = '__all__'
        ValidationError = ValidationError

    def valor(self):
        Valor = self.cleaned_data.get('Valor')

        if Valor is not None and Valor < 1000:
            raise forms.ValidationError('O valor mínimo deve ser R$1.000')

        return Valor
    


#Formulário para buscar Clientes e Processos.
class ClientesSearchForm(forms.Form):
    nome = forms.CharField(max_length=100)
    cpf = forms.CharField(max_length=11)

class ProcessosSearchForm(forms.Form):
    numero = forms.CharField(max_length=100)
    vara = forms.CharField(max_length=100)#Adicione os campos relevantes para a busca de processos

    

class Peticao(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Endereçamento', 'Partes', 'Título', 'Fatos', 'Do_Direito',
                  'Da_Tutela', 'Da_inversão_do_ônus_da_prova', 'Dano_material', 
                  'Dano_moral', 'Pedidos']
        def clean(self):
            cleaned_data = super().clean()
            # Aqui você pode adicionar lógica de validação adicional, se necessário
            return cleaned_data
        

class EnderecamentoForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Endereçamento']

class PartesForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Partes']

class TituloForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Título']

class FatosForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Fatos']

class DoDireitoForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Do_Direito']

class DaTutelaForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Da_Tutela']

class DaInversaoDoOnusDaProvaForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Da_inversão_do_ônus_da_prova']

class DanoMoralForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Dano_moral']

class DanoMaterialForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Dano_material']

class PedidosForm(forms.ModelForm):
    class Meta:
        model = Peticionar
        fields = ['Pedidos']




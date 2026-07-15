from django.views.generic import CreateView, ListView
from .models import Processos, Clientes, Peticionar, Peticionado
from django.shortcuts import render
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import Peticao
from formtools.wizard.views import SessionWizardView, WizardView
from .forms import EnderecamentoForm, PartesForm, TituloForm, FatosForm, DoDireitoForm, DaTutelaForm, DaInversaoDoOnusDaProvaForm, DanoMaterialForm, DanoMoralForm, PedidosForm
from django.http import HttpResponseRedirect
from django.core.mail import send_mail


def home(request):
    return render(request, 'home.html')

class ClienteCreateView(CreateView):
    model = Clientes
    fields = '__all__'  # ou especifique os campos necessários
    template_name = 'new.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente criado com sucesso!')
        return super().form_valid(form)

class ProcessoCreateView(CreateView):
    model = Processos
    fields = '__all__' 
    template_name = 'new.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        messages.success(self.request, 'Processo adicionado com sucesso!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search_query = self.request.GET.get('search')
        search_by = self.request.GET.get('search_by')
        
        if search_query and search_by:
            if search_by == 'nome':
                context['clientes'] = Clientes.objects.filter(Nome__icontains=search_query)
            elif search_by == 'cpf':
                context['clientes'] = Clientes.objects.filter(Cpf=search_query)
        else:
            context['clientes'] = Clientes.objects.all()
        
        return context
    
class ClientesListView(ListView):
    model = Clientes
    template_name = 'clientes.html'
    context_object_name = 'clientes'

class ProcessosListView(ListView):
    model = Processos
    template_name = 'processos.html'
    context_object_name = 'processos'


class PeticaoCreateView(CreateView):
    model = Peticionar
    form_class = Peticao  # Use o formulário criado
    template_name = 'peticionar.html'
    success_url = reverse_lazy('peticionado.html')  # Use reverse_lazy para obter a URL de sucesso
    # Não é necessário definir a função Peticionar separadamente
    # O método post do formulário será tratado automaticamente pelo CreateView
    # No entanto, você pode substituir o método form_valid se precisar executar lógica adicional
    def form_valid(self, form):
        messages.success(self.request, 'Petição realizada com sucesso!')
        return super().form_valid(form)


class PeticionadoCreateView(CreateView):
    model = Peticionado
    fields = '__all__'  # Ou especifique os campos necessários
    success_url = reverse_lazy('peticionado.html')  # Use reverse_lazy para obter a URL de sucesso

    def form_valid(self, form):
        messages.success(self.request, 'Petição realizada com sucesso!')
        return super().form_valid(form)



class PeticionarWizardView(SessionWizardView):
    form_list = [EnderecamentoForm, PartesForm, TituloForm, FatosForm, DoDireitoForm, DaTutelaForm, DaInversaoDoOnusDaProvaForm, DanoMaterialForm, DanoMoralForm, PedidosForm]

    def done(self, form_list, form_dict, **kwargs):
        total = 0
        for form in form_list:
            form.save()
            total += form.cleaned_data.get('valor', 0) #Verifica se o campo 'valor' existe no formulário e soma ao total
        send_confirmation_email(form_dict.get('email', None)) #Envia o email de confirmação
        return HttpResponseRedirect('/peticionado/') #Redirecione para a página de sucesso após o envio do formulário
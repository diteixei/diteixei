"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import login_view
from adv.views import ProcessoCreateView, ClienteCreateView, home, ClientesListView, ProcessosListView, PeticaoCreateView, PeticionadoCreateView
from django.views.generic import TemplateView
from django.urls import path
from adv.forms import Enderecamento, Partes, Titulo, Fatos, DoDireito, DaTutela, DaInversaoDoOnusDaProva, DanoMaterial, DanoMoral, Pedidos
from adv.wizard import PeticaoWizard

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('', home, name='home'),
    path('cadastrar_cliente/', ClienteCreateView.as_view(), name='cliente_create'),
    path('registrar_processo/', ProcessoCreateView.as_view(), name='processo_create'),
    path('clientes/', ClientesListView.as_view(), name='clientes_list'),
    path('processos/', ProcessosListView.as_view(), name='processos_list'),
    path('peticionar/', PeticaoCreateView.as_view(), name='peticionar'),
    path('peticao/', PeticaoWizard.as_view([Enderecamento, Partes, Titulo, Fatos, DoDireito, DaTutela, DaInversaoDoOnusDaProva, DanoMaterial, DanoMoral, Pedidos])),
    path('peticionado/', PeticionadoCreateView.as_view(), name='peticionado'),
    path('404/', TemplateView.as_view(template_name='404.html'), name='404'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

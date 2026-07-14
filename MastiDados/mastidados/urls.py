from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView

urlpatterns = [
    path('', views.painel, name='painel'),
    path('registros/', views.registros, name='registros'),
    path('config/', views.ajustes, name='ajustes'),
    path('salvar-ganho/', views.salvar_ganho, name='salvar_ganho'),
    path('salvar-gasto/', views.salvar_gasto, name='salvar_gasto'),
    path('baixar-resumo/', views.gerar_resumo_pdf, name='gerar_resumo_pdf'),
    path('calcular-investimento/', views.calcular_investimento, name='calcular_investimento'), 
    path('simular-crescimento/', views.simular_crescimento, name='simular_crescimento'),
    path('login/', auth_views.LoginView.as_view(template_name='mastidados/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('planos/', views.upgrade, name='upgrade'),
    path('onboarding/', views.onboarding, name='onboarding'),
    path('agenda/', views.minha_agenda, name='minha_agenda'),
    path('excluir-ganho/<int:id>/', views.excluir_ganho, name='excluir_ganho'),
    path('excluir-gasto/<int:id>/', views.excluir_gasto, name='excluir_gasto'),
    path('alternar-privacidade/', views.alternar_privacidade, name='alternar_privacidade'),
    path('sw.js', TemplateView.as_view(template_name="sw.js", content_type='application/javascript'), name='sw.js'),
    path('manifest.json', TemplateView.as_view(template_name="manifest.json", content_type='application/json'), name='manifest.json'),

]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
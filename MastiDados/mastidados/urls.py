from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.painel, name='painel'),
    path('registros/', views.registros, name='registros'),
    path('config/', views.ajustes, name='ajustes'),
    path('salvar-ganho/', views.salvar_ganho, name='salvar_ganho'),
    path('salvar-gasto/', views.salvar_gasto, name='salvar_gasto'),
    path('baixar-resumo/', views.gerar_resumo_pdf, name='gerar_resumo_pdf'),
    path('calcular-investimento/', views.calcular_investimento, name='calcular-investimento'), 
    path('simular-crescimento/', views.simular_crescimento, name='simular_crescimento'),
    path('login/', auth_views.LoginView.as_view(template_name='mastidados/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('planos/', views.upgrade, name='upgrade'),
    path('onboarding/', views.onboarding, name='onboarding'),
    path('agenda/', views.minha_agenda, name='minha_agenda'),
    path('excluir-ganho/<int:id>/', views.excluir_ganho, name='excluir_ganho'),
    path('excluir-gasto/<int:id>/', views.excluir_gasto, name='excluir_gasto'),
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
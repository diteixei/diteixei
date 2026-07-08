from django.contrib import admin
from .models import PerfilEmpreendedor, Ganho, Gasto

# Registrando as tabelas para aparecerem no painel
admin.site.register(PerfilEmpreendedor)
admin.site.register(Ganho)
admin.site.register(Gasto)
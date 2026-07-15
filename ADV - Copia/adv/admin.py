from django.contrib import admin
from adv.models import Clientes, Processos, Cadastrar_cliente, Registrar_processo, Peticionar

class ClientesAdmin(admin.ModelAdmin):
    list_display = ('Nome', 'Cpf', 'Telefone', 'Email', 'Endereço', 'Cep', 'Photo')
    search_fields = ('id', 'Nome', 'Cpf',)

class ProcessosAdmin(admin.ModelAdmin):
    list_display = ('Processo', 'Vara', 'Cliente', 'Endereçamento', 'Tutela',)
    search_fields = ('Processo', 'Vara', 'Cliente', 'Endereçamento', 'Tutela',)

class CadastrarClienteAdmin(admin.ModelAdmin):
    list_display = ('Nome', 'Cpf', 'Telefone', 'Email', 'Endereço', 'Cep', 'Photo')
    search_fields = ('id', 'Nome',)

class RegistrarProcessoAdmin(admin.ModelAdmin):
    list_display = ('Processo', 'Vara', 'Cliente', 'Endereçamento', 'Tutela', 'Valor',)
    search_fields = ('Processo',)

class PeticionarAdmin(admin.ModelAdmin):
    list_display = ('Endereçamento', 'Partes', 'Título', 'Fatos', 'Do_Direito',
                  'Da_Tutela', 'Da_inversão_do_ônus_da_prova', 'Dano_material', 
                  'Dano_moral', 'Pedidos',)
    search_fields = ('Partes',)

admin.site.register(Processos, ProcessosAdmin)
admin.site.register(Clientes, ClientesAdmin)
admin.site.register(Cadastrar_cliente, CadastrarClienteAdmin)
admin.site.register(Registrar_processo, RegistrarProcessoAdmin)
admin.site.register(Peticionar, PeticionarAdmin)


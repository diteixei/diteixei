from django.db import models
from django.core.validators import MinLengthValidator, MaxLengthValidator

__all__ = ['Clientes', 'Processos']

class Clientes(models.Model):
    id = models.AutoField(primary_key=True)
    Nome = models.CharField(max_length=100, blank=True, null=False, help_text="Digite somente números nos campos CPF, Tel., e CEP")
    Cpf = models.CharField(max_length=11, blank=True, null=False, validators=[MinLengthValidator(11), MaxLengthValidator(11)])
    Telefone = models.CharField(max_length=11, blank=True, null=False, validators=[MinLengthValidator(11), MaxLengthValidator(11)])
    Email = models.CharField(max_length=100, blank=True, null=False)
    Endereço = models.CharField(max_length=200, blank=True, null=False)
    Cep = models.CharField(max_length=8, blank=True, null=False, validators=[MinLengthValidator(8), MaxLengthValidator(8)])
    Photo = models.ImageField(upload_to='home/', blank=True, null=True)

    def __str__(self):
        return self.Nome
    
class Processos(models.Model):
    id = models.AutoField(primary_key=True)
    Processo = models.IntegerField(blank=True, null=False, help_text="Digite somente números nos campos Número, Código do Cliente, e Valor")
    Vara = models.CharField(max_length=20, blank=True, null=False)
    Endereçamento = models.CharField(max_length=100, blank=True, null=False)
    TUTELA_CHOICES = [
        ('sim', 'Sim'),
        ('nao', 'Não'),
    ]
    Tutela = models.CharField(max_length=3, choices=TUTELA_CHOICES, blank=True, null=False)
    Cliente = models.ForeignKey(Clientes, on_delete=models.PROTECT, related_name='processos_processos')  # Altere related_name para algo único

    def __str__(self):
        return str(self.Processo)

class Cadastrar_cliente(models.Model):
    id = models.AutoField(primary_key=True)
    Nome = models.CharField(max_length=100, blank=True, null=False, help_text="Digite somente números nos campos CPF, Tel., e CEP")
    Cpf = models.CharField(max_length=11, blank=True, null=False, validators=[MinLengthValidator(11), MaxLengthValidator(11)])
    Telefone = models.CharField(max_length=11, blank=True, null=False, validators=[MinLengthValidator(11), MaxLengthValidator(11)])
    Email = models.CharField(max_length=100, blank=True, null=False)
    Endereço = models.CharField(max_length=200, blank=True, null=False)
    Cep = models.CharField(max_length=8, blank=True, null=False, validators=[MinLengthValidator(8), MaxLengthValidator(8)])
    Photo = models.ImageField(upload_to='home/', blank=True, null=True)

    def __str__(self):
        return self.Nome
    
from .models import Clientes

class Registrar_processo(models.Model):
    id = models.AutoField(primary_key=True)
    Processo = models.IntegerField(blank=True, null=False, help_text="Digite somente números nos campos Número, Código do Cliente, e Valor")
    Vara = models.CharField(max_length=20, blank=True, null=False)
    Endereçamento = models.CharField(max_length=100, blank=True, null=False)
    TUTELA_CHOICES = [
        ('sim', 'Sim'),
        ('nao', 'Não'),
    ]
    Tutela = models.CharField(max_length=3, choices=TUTELA_CHOICES, blank=True, null=False)
    Valor = models.IntegerField(blank=True, null=False)
    Cliente = models.ForeignKey(Clientes, on_delete=models.PROTECT, related_name='processos_registrar_processo')  # Altere related_name para algo único

    def __str__(self):
        return str(self.Processo)

class Peticionar(models.Model):
    id = models.AutoField(primary_key=True)
    Endereçamento = models.CharField(max_length=200, blank=True, null=False)
    Partes = models.CharField(max_length=600, blank=True, null=False)
    Título = models.CharField(max_length=200, blank=True, null=False)
    Fatos = models.CharField(max_length=10000, blank=True, null=False)
    Do_Direito = models.CharField(max_length=5000, blank=True, null=False)
    Da_Tutela = models.CharField(max_length=500, blank=True, null=False)
    Da_inversão_do_ônus_da_prova = models.CharField(max_length=1000, blank=True, null=True)
    Dano_material = models.CharField(max_length=1000, blank=True, null=True)
    Dano_moral = models.CharField(max_length=1000, blank=True, null=True)
    Pedidos = models.CharField(max_length=1000, blank=True, null=True)

    def __str__(self):
        return self.Nome


class Peticionado(models.Model):
    id = models.AutoField(primary_key=True)
    Concluído = models.CharField(max_length=200, blank=True, null=False)

    def __str__(self):
        return self.Nome
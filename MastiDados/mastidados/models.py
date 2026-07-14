from django.db import models
from django.contrib.auth.models import User

# Extensão do Usuário para configurações do MastiDados
class PerfilEmpreendedor(models.Model):
    PLANOS = [('PADRAO', 'Padrão'), ('PREMIUM', 'Premium'), ('CONSULTORIA', 'Consultoria')]
    SETORES = [('SERVICO', 'Serviços'), ('COMERCIO', 'Comércio')]
    
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    telefone = models.CharField(max_length=15, blank=True)
    ramo_atuacao = models.CharField(max_length=30, choices=SETORES)
    plano = models.CharField(max_length=20, choices=PLANOS, default='PADRAO')
    meta_sobrevivencia = models.DecimalField(max_digits=10, decimal_places=2)
    faturamento_mes_passado = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    modo_privacidade = models.BooleanField(default=False)

# Tabela de Entradas de Caixa
class Ganho(models.Model):
    MEIOS_PAGAMENTO = [('PIX', 'PIX'), ('CARTAO', 'Cartão'), ('DINHEIRO', 'Dinheiro'), ('CREDITO', 'Crédito'),]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data_ganho = models.DateField()
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    categoria = models.CharField(max_length=100) # Ex: Manicure, Troca de óleo
    meio_pagamento = models.CharField(max_length=20, choices=MEIOS_PAGAMENTO)
    descricao = models.CharField(max_length=255, blank=True, null=False)

# Tabela de Saídas de Caixa
class Gasto(models.Model):
    TIPOS = [('FIXO', 'Fixo (Aluguel/MEI)'), ('VARIAVEL', 'Variável (Insumos/Peças)')]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data_gasto = models.DateField()
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    tipo_gasto = models.CharField(max_length=20, choices=TIPOS)
    descricao = models.TextField(blank=True, null=False)
    
#Tabela de esforço para adicionar lucro líquido por hora trabalhada no PDF
class Esforço(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data = models.DateField()
    valor = models.DecimalField(max_digits=5, decimal_places=2) # Para guardar horas ou corridas
    descricao = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.data} - {self.valor}"
    
    
class CalculoInvestimento(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data = models.DateTimeField(auto_now_add=True)
    objetivo = models.CharField(max_length=100)
    valor_investimento = models.DecimalField(max_digits=10, decimal_places=2)
    capacidade_aporte = models.DecimalField(max_digits=10, decimal_places=2)
    lucro_referencia = models.DecimalField(max_digits=10, decimal_places=2)
    horas_extras = models.IntegerField()
    resultado_texto = models.TextField()
    viabilidade = models.CharField(max_length=20) # 🟢 Alta, 🟡 Média, 🔴 Baixa
    meses_payback = models.IntegerField()

    def __str__(self):
        return f"{self.objetivo} - {self.data.strftime('%d/%m/%Y')}"
    
class SimulacaoCrescimento(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data = models.DateTimeField(auto_now_add=True)
    meta_lucro = models.DecimalField(max_digits=10, decimal_places=2)
    horas_extras_planejadas = models.IntegerField()
    lucro_projetado = models.DecimalField(max_digits=10, decimal_places=2)
    percentual_crescimento = models.DecimalField(max_digits=5, decimal_places=2)
    resultado_texto = models.TextField()

    def __str__(self):
        return f"Crescimento {self.usuario.username} - {self.data.strftime('%d/%m/%Y')}"
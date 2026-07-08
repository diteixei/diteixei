from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from mastidados.models import Ganho, Gasto
from django.core.mail import send_mail

class Command(BaseCommand):
    help = 'Verifica inatividade de inputs por mais de 48h e dispara alerta de resgate.'

    def handle(self, *args, **kwargs):
        agora = timezone.now()
        # Define o limite de 48 horas atrás a partir de agora
        limite_48h = agora - timedelta(hours=48)
        usuarios = User.objects.all()
        contador_resgates = 0 
        
        for usuario in usuarios:
            # Busca o registro mais recente de ganhos e gastos deste usuário
            ultimo_ganho = Ganho.objects.filter(usuario=usuario).order_by('-data').first()
            ultimo_gasto = Gasto.objects.filter(usuario=usuario).order_by('-data').first()
            
            # Coleta as datas encontradas
            datas = []
            if ultimo_ganho: datas.append(ultimo_ganho.data)
            if ultimo_gasto: datas.append(ultimo_gasto.data)
            
            # Determina qual foi o último dia de atividade (input)
            ultimo_input_data = max(datas) if datas else None

            # LÓGICA DE RESGATE: 
            # Se nunca houve input OU se o último input foi há mais de 48h
            if not ultimo_input_data or ultimo_input_data < limite_48h.date():
                self.disparar_alerta(usuario)
                contador_resgates += 1

        # MENSAGEM DE FEEDBACK FINAL NO TERMINAL
        if contador_resgates > 0:
            self.stdout.write(self.style.SUCCESS(
                f"Verificação concluída. {contador_resgates} alertas de resgate foram gerados."
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                "Verificação concluída. Todos os usuários estão ativos no MastiDados!"
            ))

    def disparar_alerta(self, usuario):
        assunto = "MastiDados: Sentimos sua falta! 🚦"
        mensagem = (
            f"Olá {usuario.first_name if usuario.first_name else usuario.username}! "
            "Notamos que a sua semana está corrida e o Semáforo está apagado. "
            "Não perca a média do seu mês! Tire 1 minuto agora para registrar o valor bruto de ontem."
        )
        # Tenta enviar o e-mail (necessita configuração no settings.py)
        try:
            send_mail(assunto, mensagem, 'suporte@mastidados.com.br', [usuario.email])
            self.stdout.write(self.style.SUCCESS(f"E-mail de resgate enviado para {usuario.email}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Erro ao enviar para {usuario.email}: {e}"))
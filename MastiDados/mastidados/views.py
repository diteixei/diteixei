from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Count, Sum
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Ganho, Gasto, PerfilEmpreendedor, Esforço, CalculoInvestimento, SimulacaoCrescimento
from datetime import date, timedelta
from django.http import FileResponse
from django.contrib.staticfiles import finders
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io, os, calendar
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.db import transaction

@login_required
def calcular_investimento(request):
    # --- 1. BUSCA O LUCRO DO MÊS PASSADO (PARA SUGERIR NO FORMULÁRIO) ---
    hoje = date.today()
    primeiro_dia_mes_atual = hoje.replace(day=1)
    ultimo_dia_mes_passado = primeiro_dia_mes_atual - timedelta(days=1)
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    plano = perfil.plano # Padrão, Premium ou Consultoria
    total_simulacoes = CalculoInvestimento.objects.filter(usuario=request.user).count()

    # Definir limites
    limites = {'PADRAO': 3, 'PREMIUM': 10, 'CONSULTORIA': 9999}
    limite_atingido = total_simulacoes >= limites.get(plano.upper(), 3)
    
    # Soma ganhos e gastos do mês anterior para gerar a sugestão automática
    ganhos_passados = float(Ganho.objects.filter(
        usuario=request.user, 
        data_ganho__month=ultimo_dia_mes_passado.month,
        data_ganho__year=ultimo_dia_mes_passado.year
    ).aggregate(Sum('valor'))['valor__sum'] or 0)
    
    gastos_passados = float(Gasto.objects.filter(
        usuario=request.user, 
        data_gasto__month=ultimo_dia_mes_passado.month,
        data_gasto__year=ultimo_dia_mes_passado.year
    ).aggregate(Sum('valor'))['valor__sum'] or 0)
    
    lucro_sugerido = ganhos_passados - gastos_passados
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    total_simulacoes = CalculoInvestimento.objects.filter(usuario=request.user).count()
    
    # Contexto inicial que SEMPRE envia a sugestão para a tela (GET e POST)
    context = {
        'lucro_sugerido': lucro_sugerido if lucro_sugerido > 0 else "",
        'limite_atingido': limite_atingido,
        'plano': perfil.plano
    }
    
    if request.method == 'POST' and not limite_atingido:
        # Captura dos dados
        objetivo = request.POST.get('objetivo')
        valor_inv = float(request.POST.get('valor_investimento') or 0)
        aporte = float(request.POST.get('capacidade_aporte') or 0)
        lucro_ref = float(request.POST.get('lucro_base_referencia') or 0)
        h_extras = int(request.POST.get('horas_extras') or 0)

        # CÁLCULOS (Lógica de Inteligência Ativa)
        valor_hora = ((lucro_ref / 4) / 7) / 10
        ganho_extra = (h_extras * 4) * valor_hora
        folego = aporte + ganho_extra
        meses = int(round(valor_inv / folego)) if folego > 0 else 0
        
    # --- 2. PROCESSAMENTO DO CÁLCULO QUANDO O USUÁRIO ENVIA O FORMULÁRIO (POST) ---
    if request.method == 'POST':
        objetivo = request.POST.get('objetivo')
        valor_inv = float(request.POST.get('valor_investimento') or 0)
        horas_extras = float(request.POST.get('horas_extras') or 0)
        
        # Variáveis da nova lógica: Aporte (quanto paga) e Referência (valor/hora)
        aporte_base = float(request.POST.get('capacidade_aporte') or 0)
        lucro_real_usuario = float(request.POST.get('lucro_base_referencia') or 0)
        
        # Sua Lógica de Valor/Hora: (Lucro / 4 semanas / 7 dias / 10 horas)
        valor_hora = ((lucro_real_usuario / 4) / 7) / 10
        ganho_extra_mensal = (horas_extras * 4) * valor_hora
        
        # Fôlego Mensal = O que ele separou (Aporte) + Ganhos das Horas Extras
        folego_total = aporte_base + ganho_extra_mensal
        
        # DEFINIÇÃO DO DIAGNÓSTICO EDUCATIVO (Texto Mastigado)
        diagnostico = (f"Para um INVESTIMENTO de R$ {valor_inv:,.2,}, um LUCRO MÉDIO de R$ {lucro_ref:,.2,}, "
                      f"aportes de R$ {aporte:,.2,} e {h_extras}h EXTRAS semanais, ")
        
        if folego > 0:
            meses_brutos = valor_inv / folego
            meses_arredondados = int(round(meses_brutos))
            
            # Ajuste de Concordância (Singular/Plural)
            if meses_arredondados <= 1:
                tempo_retorno_display = "1 Mês" if meses_arredondados == 1 else "Menos de 1 Mês"
            else:
                tempo_retorno_display = f"{meses_arredondados} Meses"

            # Definição do tempo em linguagem humana
            if meses_brutos <= 1:
                tempo_exibicao = "menos de 1 mês"
                status, cor, icon = "Alta", "bg-green-600", "🟢"
                msg_final = f"seu objetivo será alcançado em {tempo_exibicao}!"
            elif meses_brutos <= 6:
                tempo_exibicao = f"cerca de {meses_arredondados} meses"
                status, cor, icon = "Média", "bg-yellow-500", "🟡"
                msg_final = f"levará {tempo_exibicao}."
            else:
                tempo_exibicao = f"cerca de {meses_arredondados} meses"
                status, cor, icon = "Baixa", "bg-red-600", "🔴"
                msg_final = f"levará {tempo_exibicao}. O aporte está baixo."

            # Diagnóstico Educativo formatado
            diagnostico = (f"Atenção! Para um INVESTIMENTO de R$ {valor_inv:,.2f}, um LUCRO MÉDIO de R$ {lucro_ref:,.2f}, "
                          f"parcelas de R$ {aporte:,.2f} e {h_extras} HORAS EXTRAS semanais, ")
        
            # REGRAS DO SEMÁFORO
            if meses_brutos <= 1:
                status, cor, cor_icon, msg_final = "Alta", "bg-green-600", "bg-green-100", "seu objetivo será alcançado em menos de 1 mês!"
            elif meses_brutos <= 6:
                status, cor, cor_icon, msg_final = "Média", "bg-yellow-500", "bg-yellow-50", f"levará cerca de {tempo_retorno_display}."
            else:
                status, cor, cor_icon, msg_final = "Baixa", "bg-red-600", "bg-red-100", f"levará cerca de {tempo_retorno_display}. O valor do aporte está baixo."

            # DIAGNÓSTICO FORMATADO (Correção da máscara R$ :,.2f)
            diagnostico = (f"Atenção! Para um INVESTIMENTO de R$ {valor_inv:,.2f}, um LUCRO MÉDIO de R$ {lucro_ref:,.2f}, "
                          f"parcelas de R$ {aporte:,.2f} e {h_extras} HORAS EXTRAS semanais, ")
            
            mensagem_completa = diagnostico + msg_final

            # Salva no histórico
            CalculoInvestimento.objects.create(
                usuario=request.user, objetivo=objetivo, valor_investimento=valor_inv,
                capacidade_aporte=aporte, lucro_referencia=lucro_ref, horas_extras=h_extras,
                resultado_texto=mensagem_completa, viabilidade=f"{icon} {status}", meses_payback=meses_arredondados
            )

            context.update({
                'insight': mensagem_completa,
                'cor_resultado': cor,
                'cor_icon': cor_icon,
                'viabilidade_nome': status,
                'retorno_display': tempo_retorno_display,
                'simulado': True
            })

    return render(request, 'mastidados/calcular_investimento.html', context)

@login_required
def simular_crescimento(request):
    # --- 1. DEFINIÇÃO DAS DATAS E BUSCA DO SERVIÇO ESTRELA ---
    hoje = date.today()
    primeiro_dia_mes_atual = hoje.replace(day=1)
    ultimo_dia_mes_passado = primeiro_dia_mes_atual - timedelta(days=1)
    mes_passado = ultimo_dia_mes_passado.month
    ano_passado = ultimo_dia_mes_passado.year

    # Algoritmo de Identificação do Serviço que mais fatura
    servico_mais_vendido = Ganho.objects.filter(
        usuario=request.user, data_ganho__month=mes_passado, data_ganho__year=ano_passado
    ).values('categoria').annotate(
        total_vendas=Count('id'), 
        faturamento_total=Sum('valor')
    ).order_by('-faturamento_total').first()

    nome_estrela = servico_mais_vendido['categoria'] if servico_mais_vendido else "Serviço Geral"

    # --- 2. BUSCA O LUCRO PASSADO E VALIDA LIMITES ---
    ganhos_passados = float(Ganho.objects.filter(
        usuario=request.user, data_ganho__month=mes_passado, data_ganho__year=ano_passado
    ).aggregate(Sum('valor'))['valor__sum'] or 0)
    
    gastos_passados = float(Gasto.objects.filter(
        usuario=request.user, data_gasto__month=mes_passado, data_gasto__year=ano_passado
    ).aggregate(Sum('valor'))['valor__sum'] or 0)
    
    lucro_sugerido = ganhos_passados - gastos_passados
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    
    total_simulacoes = SimulacaoCrescimento.objects.filter(usuario=request.user).count()
    limites = {'PADRAO': 3, 'PREMIUM': 10, 'CONSULTORIA': 9999}
    limite_atingido = total_simulacoes >= limites.get(perfil.plano.upper() if perfil.plano else 'PADRAO', 3)

    context = {
        'lucro_sugerido': lucro_sugerido if lucro_sugerido > 0 else "",
        'limite_atingido': limite_atingido,
        'plano': perfil.plano
    }

    # --- 3. CIÊNCIA DE DADOS E INTELIGÊNCIA DE PREÇOS (POST) ---
    if request.method == 'POST' and not limite_atingido:
        lucro_atual = float(request.POST.get('lucro_base_referencia') or 0)
        h_extras = int(request.POST.get('horas_extras') or 0)
        
        # Cálculo de Valor/Hora 
        valor_hora = ((lucro_atual / 4) / 7) / 10
        ganho_extra_mensal = (h_extras * 4) * valor_hora
        lucro_final_projetado = lucro_atual + ganho_extra_mensal
        crescimento_pct = (ganho_extra_mensal / lucro_atual * 100) if lucro_atual > 0 else 0

        # Inteligência Ativa: Alternativa de Reajuste de Preço
        total_vendas_estrela = servico_mais_vendido['total_vendas'] if servico_mais_vendido else 1
        reajuste_sugerido = ganho_extra_mensal / total_vendas_estrela
        tem_estrela = True if servico_mais_vendido else False
        
        # --- ESFORÇO/ESCALA/EFICIÊNCIA ---
        estrategia = request.POST.get('estrategia')
        valor_simulado = float(request.POST.get('valor_investimento') or 0)
        objetivo = request.POST.get('objetivo')

        if estrategia == 'HORAS':
            ganho_extra = (valor_simulado * 4) * valor_hora
            msg_insight = f"Trabalhando {valor_simulado}h extras, você ganha R$ {ganho_extra:,.2f} a mais."
            
            # Pega a meta de lucro desejada que o usuário informou (ou usa a meta base do perfil)
            meta_lucro_desejado = float(request.POST.get('meta_prolabore_objetivo') or perfil.meta_sobrevivencia)
            lucro_atual = ganhos_passados - gastos_passados # Faturamento Real Líquido

            # Identifica o "Gap" de Riqueza
            gap_financeiro = meta_lucro_desejado - lucro_atual

            if gap_financeiro > 0 and servico_mais_vendido:
                volume_vendas = servico_mais_vendido['total_vendas']
                # Cálculo de Reajuste Inteligente: Dilui a meta no volume de vendas
                reajuste_necessario = gap_financeiro / volume_vendas
                
                msg_inteligencia = (f"Seu serviço de {nome_estrela} é responsável por {percentual_relevancia:.1f}% do seu lucro. "
                                f"Para atingir sua meta de R$ {meta_lucro_desejado:,.2f} sem trabalhar mais horas, "
                                f"basta aumentar R$ {reajuste_necessario:,.2f} no preço deste serviço!")
            else:
                msg_inteligencia = "Você já está operando acima da sua meta base. Parabéns! Foco em manter a consistência."
                
                tem_historico = True if servico_mais_vendido else False

            if not tem_historico:
                msg_alerta = ("Notamos que seu Semáforo de Vendas está apagado por falta de dados. "
                            "Registre seus ganhos diários para liberarmos a simulação de reajuste inteligente!")
                # Adicionamos este aviso ao contexto para o HTML exibir o bloco de resgate

        # CIÊNCIA DE DADOS: Cálculo baseado na margem real do serviço que mais vende
        elif estrategia == 'VENDAS':
            if servico_mais_vendido:
                faturamento = float(servico_mais_vendido['faturamento_total'] or 0)
                vendas = int(servico_mais_vendido['total_vendas'] or 1)
                
                margem_unidade = faturamento / vendas
                ganho_extra_mensal = (valor_simulado * 4) * margem_unidade
                
                msg = (f"Vendendo +{int(valor_simulado)} unidades de {nome_estrela} por semana, seu bolso ganha "
                    f"R$ {ganho_extra_mensal:,.2f} extras no mês SEM trabalhar uma hora a mais!")
            else:
                # Caso o usuário não tenha histórico de vendas no mês passado
                ganho_extra_mensal = 0
                msg = ("Não conseguimos identificar seu 'Serviço Estrela' porque não há vendas registradas no mês passado. "
                    "Registre seus ganhos diários para liberarmos esta simulação preditiva!")

        elif estrategia == 'CUSTOS':
            ganho_extra = valor_simulado # O que ele economiza vai direto pro lucro
            msg_insight = f"Ao cortar R$ {valor_simulado:,.2f} de gastos desnecessários, seu lucro líquido sobe na mesma hora."

            lucro_final_projetado = lucro_atual + ganho_extra
            
        # 1. Busca todos os ganhos do mês passado para calcular o faturamento total
        total_mensal = float(Ganho.objects.filter(
            usuario=request.user, data_ganho__month=mes_passado, data_ganho__year=ano_passado
        ).aggregate(Sum('valor'))['valor__sum'] or 0)

        # 2. Refinamento do Algoritmo: Identificação e Peso do Estrela
        servico_mais_vendido = Ganho.objects.filter(
            usuario=request.user, data_ganho__month=mes_passado, data_ganho__year=ano_passado
        ).values('categoria').annotate(
            total_vendas=Count('id'), 
            faturamento_estrela=Sum('valor')
        ).order_by('-faturamento_estrela').first()

        if servico_mais_vendido:
            nome_estrela = servico_mais_vendido['categoria']
            faturamento_estrela = float(servico_mais_vendido['faturamento_estrela'])
            # Calcula a relevância do serviço no negócio [%] [4, 6]
            percentual_relevancia = (faturamento_estrela / total_mensal * 100) if total_mensal > 0 else 0
        else:
            nome_estrela = "Serviço Geral"
            percentual_relevancia = 0

        # Semáforo de Impacto
        if crescimento_pct >= 15:
            impacto, cor, cor_icon = "Alto Impacto", "bg-green-600", "bg-green-100"
        elif crescimento_pct >= 5:
            impacto, cor, cor_icon = "Médio Impacto", "bg-yellow-500", "bg-yellow-50"
        else:
            impacto, cor, cor_icon = "Baixo Impacto", "bg-red-600", "bg-red-100"

        msg = (f"Com {h_extras}h EXTRAS semanais (onde sua hora vale R$ {valor_hora:,.2f}), você coloca "
               f"R$ {ganho_extra_mensal:,.2f} a mais no bolso todo mês. "
               f"Ou, para ganhar o mesmo SEM trabalhar a mais, basta aumentar R$ {reajuste_sugerido:,.2f} "
               f"no preço do seu serviço de {nome_estrela}!")

        # Salva no Histórico
        SimulacaoCrescimento.objects.create(
            usuario=request.user, meta_lucro=lucro_final_projetado,
            horas_extras_planejadas=h_extras, lucro_projetado=lucro_final_projetado,
            percentual_crescimento=crescimento_pct, resultado_texto=msg
        )

        context.update({
            'insight': msg,
            'impacto_nome': impacto,
            'cor_resultado': cor,
            'cor_icon': cor_icon,
            'crescimento': f"{crescimento_pct:.1f}%",
            'novo_lucro': lucro_final_projetado,
            'valor_hora': valor_hora,
            'lucro_sugerido': lucro_sugerido if lucro_sugerido > 0 else "",
            'limite_atingido': limite_atingido,
            'plano': perfil.plano,
            'tem_estrela': tem_estrela,
            'nome_estrela': nome_estrela,
            'aumento_real': f"R$ {ganho_extra_mensal:,.2f}",
            'lucro_projetado': f"{lucro_final_projetado:,.2f}",
            'crescimento': f"{crescimento_pct:.1f}%",
            'simulado': True
        })
        
    return render(request, 'mastidados/simular_crescimento.html', context)

@login_required
def registros(request):
    hoje = date.today()
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    
     # Validação e Implementação do Autocomplete (Datalist):
    # Trará os 5 itens mais frequentes ou recentes para não poluir a tela
    sugestoes_ganhos = Ganho.objects.filter(usuario=request.user).values_list('descricao', flat=True).distinct()[:5]
    sugestoes_gastos = Gasto.objects.filter(usuario=request.user).values_list('descricao', flat=True).distinct()[:5]
    
    # BUSCA USANDO OS NOMES REAIS DO MODELS.PY
    ganhos_base = Ganho.objects.filter(
        usuario=request.user, 
        data_ganho__month=hoje.month, 
        data_ganho__year=hoje.year
    )
    gastos_base = Gasto.objects.filter(
        usuario=request.user, 
        data_gasto__month=hoje.month, 
        data_gasto__year=hoje.year
    )
    
    # 2. CÁLCULOS (Usam a base completa do mês)
    total_ganhos = float(ganhos_base.aggregate(Sum('valor'))['valor__sum'] or 0)
    total_gastos = float(gastos_base.aggregate(Sum('valor'))['valor__sum'] or 0)
    saldo_real = total_ganhos - total_gastos

    # 3. LISTAGEM RESTRITA: Aqui aplicamos a ordenação e o limite de 5 para a tela
    # Usamos variáveis diferentes para não quebrar os cálculos acima
    ultimos_ganhos = ganhos_base.order_by('-id')[:5]
    ultimos_gastos = gastos_base.order_by('-id')[:5]
    
     # 4. Lógica do Semáforo e Dicas Inteligentes
    status = ""
    dica = ""
    cor_box = ""
    
    if total_ganhos == 0 and total_gastos == 0:
        status = "Vazio"
        dica = "Seu Semáforo está apagado. Que tal começar a registrar agora?"
        cor_box = "bg-gray-800 border-gray-600"
    elif saldo_real >= perfil.meta_sobrevivencia:
        status = "Verde"
        dica = f"Parabéns! Sua meta de R$ {perfil.meta_sobrevivencia} foi batida e sua margem de lucro está preservada!"
        cor_box = "bg-green-900/30 border-green-500"
    elif saldo_real > 0:
        status = "Amarelo"
        dica = "Atenção. Você já cobriu os custos, mas ainda não atingiu sua meta de lucro mensal."
        cor_box = "bg-yellow-900/30 border-yellow-500"
    else:
        status = "Vermelho"
        dica = "Alerta Crítico: Suas despesas superaram os ganhos. Evite novos gastos fixos."
        cor_box = "bg-red-900/30 border-red-500"
    
    contexto = {
        'total_ganhos': total_ganhos,
        'total_gastos': total_gastos,
        'saldo_real': saldo_real,
        'dica': dica,
        'cor_box': cor_box,
        'status': status,
        'ganhos': ultimos_ganhos,
        'gastos': ultimos_gastos,       
        'hoje': hoje,
        'sugestoes_ganhos': sugestoes_ganhos,
        'sugestoes_gastos': sugestoes_gastos,
    }
    return render(request, 'mastidados/registros.html', contexto)
 
@login_required
def salvar_ganho(request):
    if request.method == 'POST':
        valor = request.POST.get('valor')
        descricao = request.POST.get('descricao') or "Venda/Serviço"
        pagamento = request.POST.get('pagamento')
        
        # Captura o dado do formulário (Verifique se no HTML o name é 'data' ou 'data_ganho')
        data_input = request.POST.get('data') or request.POST.get('data_ganho')

        # Lógica Fricção Zero: se o usuário não preencheu, usamos HOJE
        data_final = data_input if data_input else date.today()

        try:
            Ganho.objects.create(
                usuario=request.user,
                valor=valor,
                descricao=descricao,
                meio_pagamento=pagamento,
                data_ganho=data_final, # Nome correto da coluna no models.py
                categoria="Venda" # Garante que o campo categoria não fique nulo
            )
            messages.success(request, "✅ Venda registrada com sucesso!")
            return redirect('registros')
        except Exception as e:
            print(f"ERRO AO SALVAR GANHO: {e}")
            messages.error(request, "🚑 Erro ao salvar o registro. Verifique a data.")
            return redirect('registros')

@login_required
def excluir_ganho(request, id):
    ganho = get_object_or_404(Ganho, id=id, usuario=request.user)
    # Redireciona para a agenda mantendo o contexto do dia [CONV]
    dia_clicado = ganho.data_ganho.day 
    ganho.delete()
    return redirect(f'/agenda/?dia={dia_clicado}')
    
@login_required
def salvar_gasto(request):
    if request.method == 'POST':
        valor = request.POST.get('valor')
        descricao_manual = request.POST.get('descricao') or "Gasto Geral"
        categoria = request.POST.get('categoria')
        data_input = request.POST.get('data')
        data_final = data_input if data_input else date.today()
        
         # 1. Garante a captura da CATEGORIA (Fixo/Variável)
        categoria = request.POST.get('categoria')
        
        # 2. Garante a captura da DATA (Lógica Fricção Zero)
        data_input = request.POST.get('data') # Captura o que vem do HTML
        data_final = data_input if data_input else date.today() # Lógica de segurança

        try:
            Gasto.objects.create(
                usuario=request.user,
                valor=valor,
                descricao=descricao_manual,
                tipo_gasto=categoria, # Pegamos o valor da variável 'categoria' e salvamos na coluna 'tipo_gasto'
                data_gasto=data_final
            )
            messages.success(request, "✅ Gasto registrado com sucesso!")
            
            return redirect('registros')
        except Exception as e:
            print(f"ERRO AO SALVAR GASTO: {e}")
            messages.error(request, "🚑 Erro ao salvar o registro. Verifique os ddos.")
            return redirect('registros')

@login_required
def excluir_gasto(request, id):
    # Busca o gasto garantindo que pertence ao usuário (Segurança)
    gasto = get_object_or_404(Gasto, id=id, usuario=request.user)
    
    # CORREÇÃO: O campo no models.py é data_gasto, não apenas 'data'
    dia_clicado = gasto.data_gasto.day 
    
    gasto.delete()
    messages.success(request, "Registro removido.")
    return redirect(f'/agenda/?dia={dia_clicado}')

@login_required
def painel(request):
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    hoje = date.today()

    # Busca valores REAIS lançados no mês
    ganhos_reais = Ganho.objects.filter(usuario=request.user, data_ganho__month=hoje.month).aggregate(Sum('valor'))['valor__sum'] or 0
    gastos_reais = Gasto.objects.filter(usuario=request.user, data_gasto__month=hoje.month).aggregate(Sum('valor'))['valor__sum'] or 0

    # Lógica de Inteligência Ativa: Se não há dados reais, usa a base do mês passado para o gráfico
    if ganhos_reais == 0:
        ganho_exibicao = perfil.faturamento_mes_passado # Usa a variável detalhada
        status_dados = "estimado"
    else:
        ganho_exibicao = ganhos_reais
        status_dados = "real"

    context = {
        'total_ganhos': ganho_exibicao,
        'total_gastos': gastos_reais,
        'status_dados': status_dados,
        'perfil': perfil,
    }
    return render(request, 'mastidados/painel.html', context)

@login_required
@transaction.atomic
def alternar_privacidade(request):
    perfil = get_object_or_404(PerfilEmpreendedor, usuario=request.user)
    
    if request.method == 'POST':
        perfil.modo_privacidade = not perfil.modo_privacidade
        perfil.save()
        messages.success(request, "Configuração de privacidade atualizada!")
        return redirect('painel') # Redireciona usando o NOME da rota [1]
    
    # Se alguém tentar acessar via GET, apenas volta para o painel com segurança
    return redirect('painel')

@login_required
def ajustes(request):
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    
    if request.method == 'POST':
        # Captura os dados usando os nomes exatos do seu HTML
        perfil.meta_sobrevivencia = float(request.POST.get('meta') or perfil.meta_sobrevivencia)
        perfil.ramo_atuacao = request.POST.get('ramo')
        
        # Só atualiza o nome se o campo existir no formulário
        nome_enviado = request.POST.get('nome')
        if nome_enviado:
            request.user.first_name = nome_enviado
            request.user.save()
            
        perfil.save()
        return redirect('painel')

    return render(request, 'mastidados/ajustes.html', {'perfil': perfil})

@login_required
def gerar_resumo_pdf(request):
    hoje = date.today()
    primeiro_dia_mes = hoje.replace(day=1)
    
    # 1. COLETA E PREPARAÇÃO DE DADOS
    perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
    todos_ganhos = Ganho.objects.filter(usuario=request.user, data_ganho__gte=primeiro_dia_mes).order_by('data_ganho')
    todos_gastos = Gasto.objects.filter(usuario=request.user, data_gasto__gte=primeiro_dia_mes).order_by('data_gasto')
    
    val_ganhos_atual = float(todos_ganhos.aggregate(Sum('valor'))['valor__sum'] or 0)
    val_gastos_atual = float(todos_gastos.aggregate(Sum('valor'))['valor__sum'] or 0)
    lucro_liquido = val_ganhos_atual - val_gastos_atual
    
    # Filtro cirúrgico: apenas movimentações deste mês e ano
    todos_ganhos = Ganho.objects.filter(
        usuario=request.user, 
        data_ganho__month=hoje.month, 
        data_ganho__year=hoje.year
    ).order_by('data_ganho')

    todos_gastos = Gasto.objects.filter(
        usuario=request.user, 
        data_gasto__month=hoje.month, 
        data_gasto__year=hoje.year
    ).order_by('data_gasto')

    # Dados Comparativo Mês Anterior (Gráfico 1)
    u_dia_p = primeiro_dia_mes - timedelta(days=1)
    p_dia_p = u_dia_p.replace(day=1)
    val_gan_p = float(Ganho.objects.filter(usuario=request.user, data_ganho__range=[p_dia_p, u_dia_p]).aggregate(Sum('valor'))['valor__sum'] or 0)
    val_gas_p = float(Gasto.objects.filter(usuario=request.user, data_gasto__range=[p_dia_p, u_dia_p]).aggregate(Sum('valor'))['valor__sum'] or 0)

    # Lógica de Tendência e Previsão (Gráfico 2)
    tend_gan, tend_gas, meses_id = [], [], []
    for i in range(2, -1, -1):
        ini = (primeiro_dia_mes - timedelta(days=i*30)).replace(day=1)
        fim = (ini + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        tend_gan.append(float(Ganho.objects.filter(usuario=request.user, data_ganho__range=[ini, fim]).aggregate(Sum('valor'))['valor__sum'] or 0))
        tend_gas.append(float(Gasto.objects.filter(usuario=request.user, data_gasto__range=[ini, fim]).aggregate(Sum('valor'))['valor__sum'] or 0))
        meses_id.append(ini.strftime('%b'))

    # Previsão: Crescimento linear nos ganhos e Redução de 20% nos gastos
    prev_gan = tend_gan[-1] * 1.1 if len(tend_gan) < 2 else tend_gan[-1] + (tend_gan[-1] - tend_gan[-2])
    tend_gan.append(max(prev_gan, 0))
    tend_gas.append(tend_gas[-1] * 0.8)
    meses_id.append("Prev.")

    # 2. CONSTRUÇÃO DO PDF
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    y = 770 

    # Cabeçalho e Logo
    logo_path = finders.find('mastidados/img/logo-192.png')
    if logo_path and os.path.exists(logo_path):
        p.drawImage(logo_path, 50, y-15, width=35, height=35, mask='auto')
    
    p.setFont("Helvetica-Bold", 16)
    p.drawString(95, y, f"RESUMO MENSAL: {hoje.strftime('%m/%Y')}")
    y -= 70

    # Listagens Financeiras
    p.setFont("Helvetica-Bold", 11); p.setFillColorRGB(0.1, 0.5, 0.2)
    p.drawString(50, y, f"Faturamento Bruto: R$ {val_ganhos_atual:,.2f}"); y -= 15
    p.setFont("Helvetica", 8); p.setFillColor("black")
    for i, g in enumerate(todos_ganhos[:6], 1): 
        p.drawString(70, y, f"{i}. {g.data_ganho.strftime('%d/%m')} - {g.descricao or 'Venda'}: R$ {g.valor}"); y -= 10
    
    y -= 10
    p.setFont("Helvetica-Bold", 11); p.setFillColorRGB(0.7, 0.1, 0.1)
    p.drawString(50, y, f"Despesas Totais: -R$ {val_gastos_atual:,.2f}"); y -= 15
    p.setFont("Helvetica", 8); p.setFillColor("black")
    for i, gs in enumerate(todos_gastos[:6], 1):
        p.drawString(70, y, f"{i}. {gs.data_gasto.strftime('%d/%m')} - {gs.descricao or 'Gasto'}: R$ {gs.valor}"); y -= 10

    # Lucro Líquido
    y -= 35
    p.setFillColorRGB(0.1, 0.5, 0.2) if lucro_liquido >= 0 else p.setFillColorRGB(0.7, 0.1, 0.1)
    p.roundRect(50, y-15, 500, 30, 8, stroke=0, fill=1)
    p.setFillColor("white"); p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(300, y-5, f"LUCRO LÍQUIDO NO MÊS: R$ {lucro_liquido:,.2f}")

    # --- GRÁFICO 1: COMPARATIVO (BARRAS HORIZONTAIS) ---
    y -= 90 
    p.setFillColor("black"); p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Comparativo: Mês Atual vs Mês Anterior")
    y -= 40
    l_max = 180; fator_c = l_max / max(val_ganhos_atual, val_gan_p, 1)
    p.setFont("Helvetica", 8); p.drawString(50, y, "Mês Passado")
    p.setFillColorRGB(0.2, 0.7, 0.3); p.rect(140, y-2, val_gan_p*fator_c, 8, fill=1, stroke=0)
    p.setFillColorRGB(0.8, 0.2, 0.2); p.rect(140, y-12, val_gas_p*fator_c, 8, fill=1, stroke=0)
    y -= 30
    p.setFillColor("black"); p.drawString(50, y, "Mês Atual")
    p.setFillColorRGB(0.1, 0.5, 0.2); p.rect(140, y-2, val_ganhos_atual*fator_c, 8, fill=1, stroke=0)
    p.setFillColorRGB(0.7, 0.1, 0.1); p.rect(140, y-12, val_gastos_atual*fator_c, 8, fill=1, stroke=0)

    # --- GRÁFICO 2: TENDÊNCIA COM EIXOS E VALORES RESTAURADOS ---
    y -= 130 
    p.setFillColor("black"); p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Tendência de faturamento (Histórico + Previsão)")
    
    g_x, g_y, g_h, g_w = 90, y - 100, 80, 400
    max_v = max(max(tend_gan), max(tend_gas), 1)
    f_y = g_h / max_v

    # Desenho dos Eixos
    p.setStrokeColorRGB(0.3, 0.3, 0.3); p.setLineWidth(0.5)
    p.line(g_x, g_y, g_x, g_y + g_h) # Eixo Y (Vertical)
    p.line(g_x, g_y, g_x + g_w, g_y) # Eixo X (Horizontal)

    # RESTAURAÇÃO: Linhas de Grade e Valores no Eixo Y
    p.setFont("Helvetica", 6); p.setFillColorRGB(0.5, 0.5, 0.5)
    for i in range(5):
        h_line = g_y + (i * (g_h / 4))
        p.setDash(1, 2) # Estilo pontilhado
        p.line(g_x, h_line, g_x + g_w, h_line) 
        p.setDash() # Volta para linha sólida
        p.drawString(g_x - 45, h_line - 2, f"R$ {max_v * (i/4):,.0f}")

    # Colunas Duplas (Ganhos e Gastos)
    for i in range(len(tend_gan)):
        x_base = g_x + 30 + (i * 90)
        p.setFillColorRGB(0.1, 0.5, 0.2); p.rect(x_base, g_y, 15, tend_gan[i]*f_y, fill=1, stroke=0)
        p.setFillColorRGB(0.7, 0.1, 0.1); p.rect(x_base + 17, g_y, 15, tend_gas[i]*f_y, fill=1, stroke=0)
        p.setFillColor("black"); p.setFont("Helvetica-Bold", 8); p.drawString(x_base + 5, g_y - 15, meses_id[i])

    # --- BLOCO FINAL: PERFORMANCE DE ESFORÇO ---
    y = g_y - 50 
    if y < 120: p.showPage(); y = 750
    p.setFillColor("black"); p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Performance de Esforço")
    y -= 20
    
    total_vendas = todos_ganhos.count()
    ticket_medio = val_ganhos_atual / (total_vendas if total_vendas > 0 else 1)
    try:
        total_horas_query = Esforço.objects.filter(usuario=request.user, data__gte=primeiro_dia_mes).aggregate(Sum('valor'))['valor__sum']
        total_horas = float(total_horas_query) if total_horas_query and total_horas_query > 0 else 160.0
    except: total_horas = 160.0
    
    lucro_por_hora = lucro_liquido / total_horas
    p.setFont("Helvetica", 11)
    p.drawString(50, y, f"Ticket Médio: R$ {ticket_medio:,.2f} | Lucro/Hora: R$ {lucro_por_hora:,.2f}")
    y -= 18
    p.setFont("Helvetica-Oblique", 10)
    p.drawString(50, y, "Dica: Mantenha o foco em produtos/serviços de alto giro." if perfil.ramo_atuacao == 'SERVICO' else "Dica: Foque em produtos que aumentem o giro do seu estoque.")

    p.showPage(); p.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f'Resumo_MastiDados.pdf')

@login_required
def upgrade(request):
    # Por enquanto, apenas renderiza uma página simples ou redireciona
    return render(request, 'mastidados/planos.html') 

@login_required
def index(request):
    try:
        perfil = PerfilEmpreendedor.objects.get(usuario=request.user)
        # Se o ramo estiver vazio, manda para o onboarding
        if not perfil.ramo_atuacao:
            return redirect('onboarding')
    except PerfilEmpreendedor.DoesNotExist:
        # Se nem o perfil existir, manda para o onboarding
        return redirect('onboarding')
    
    # Se estiver tudo certo, carrega o painel normalmente...
    return render(request, 'mastidados/painel.html', contexto)

def onboarding(request):
    if request.method == 'POST':
        # LINHAS PARA DIAGNÓSTICO:
        print("--- DADOS RECEBIDOS DO FORMULÁRIO ---")
        print(request.POST)
        # 1. Coleta os dados EXATAMENTE como estão no seu Log (QueryDict)
        username = request.POST.get('username')
        senha = request.POST.get('password')
        nome_completo = request.POST.get('nome_completo', '')
        email = request.POST.get('email')
        ramo = request.POST.get('ramo_atuacao')
        
        # Nomes de campos do HTML conforme seu log
        meta_financeira = request.POST.get('meta') 
        faturamento_passado_val = request.POST.get('faturamento_passado') or 0

        # Validação Crítica de Segurança
        if not all([username, senha, meta_financeira]):
            messages.error(request, "⚠️ Preencha usuário, senha e meta de sobrevivência.")
            return render(request, 'mastidados/onboarding.html')

        try:
            with transaction.atomic():
                # 2. Tratamento do Nome (Garante que seja String, não Lista)
                partes_nome = nome_completo.split()
                primeiro_nome = partes_nome if partes_nome else ""

                # 3. Verificação de Duplicidade
                if User.objects.filter(username=username).exists():
                    messages.error(request, "❌ Este usuário já existe. Tente outro nome.")
                    return render(request, 'mastidados/onboarding.html')

                # 4. Criação do Usuário (AQUI definimos novo_user)
                novo_user = User.objects.create_user(
                    username=username,
                    password=senha,
                    email=email,
                    first_name=primeiro_nome
                )

                # 5. Criação do Perfil (Atenção aos nomes do models.py)
                PerfilEmpreendedor.objects.create(
                    usuario=novo_user, # Aqui usamos a variável definida acima
                    ramo_atuacao=ramo,
                    meta_sobrevivencia=meta_financeira, 
                    plano='PADRAO',
                    faturamento_mes_passado=faturamento_passado_val
                )

                # 6. Registro Quick-Win (Ativação imediata)
                if faturamento_passado_val and float(faturamento_passado_val) > 0:
                    data_retroativa = date.today().replace(day=1) - timedelta(days=1)
                    Ganho.objects.create(
                        usuario=novo_user,
                        valor=faturamento_passado_val,
                        descricao="Estimativa Mês Anterior (Quick-Win)",
                        data_ganho=data_retroativa, 
                        meio_pagamento="DINHEIRO"
                    )

            # 7. Sucesso: Login e Redirecionamento
            login(request, novo_user)
            messages.success(request, f"🤩 Bem-vindo, {primeiro_nome}! Seu Semáforo já está ativo.")
            return redirect('painel')

        except Exception as e:
            # Captura o erro e mostra no console para você consertar
            print(f"ERRO TÉCNICO NO CADASTRO: {e}")
            messages.error(request, "🚑 Ops! Tivemos um erro ao processar seu cadastro. Tente novamente.")
            return render(request, 'mastidados/onboarding.html')
    
    return render(request, 'mastidados/onboarding.html')

@login_required
def minha_agenda(request):
    hoje = date.today()
    
    # 1. Pega mês e ano da URL ou usa o atual como padrão (Dinâmico)
    mes = int(request.GET.get('mes', hoje.month))
    ano = int(request.GET.get('ano', hoje.year))
    dia_selecionado = request.GET.get('dia')

    # 2. Lógica para calcular o mês Anterior e o Próximo
    if mes == 1:
        mes_ant, ano_ant = 12, ano - 1
    else:
        mes_ant, ano_ant = mes - 1, ano

    if mes == 12:
        mes_prox, ano_prox = 1, ano + 1
    else:
        mes_prox, ano_prox = mes + 1, ano

    # 3. Busca ganhos e gastos apenas do período selecionado
    ganhos_mes = Ganho.objects.filter(
        usuario=request.user,
        data_ganho__year=ano,
        data_ganho__month=mes,
    ).order_by('data_ganho')

    gastos_mes = Gasto.objects.filter(
        usuario=request.user,
        data_gasto__year=ano,
        data_gasto__month=mes
    ).order_by('data_gasto')

    # --- NOVO TRECHO: "Mastigando" os dados para o template ---
    # Criamos conjuntos (sets) com os dias que têm registros para busca rápida
    dias_com_ganho = set(ganhos_mes.values_list('data_ganho__day', flat=True))
    dias_com_gasto = set(gastos_mes.values_list('data_gasto__day', flat=True))
    
    # 4. Detalhes do dia selecionado
    detalhes_dia = None
    if dia_selecionado:
        ganhos_dia = ganhos_mes.filter(data_ganho__day=dia_selecionado)
        gastos_dia = gastos_mes.filter(data_gasto__day=dia_selecionado)
        detalhes_dia = {
            'dia': dia_selecionado,
            'ganhos': ganhos_dia,
            'gastos': gastos_dia
        }

    # 5. Geração do calendário em português
    cal = calendar.Calendar(firstweekday=6)
    dias_calendario = cal.monthdayscalendar(ano, mes)
    
    nome_mes = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"][mes-1]

    contexto = {
        'ganhos': ganhos_mes,
        'gastos': gastos_mes,
        'dias_calendario': dias_calendario,
        'mes_nome': nome_mes,
        'mes_atual': mes,
        'ano': ano,
        'mes_ant': mes_ant,
        'ano_ant': ano_ant,
        'mes_prox': mes_prox,
        'ano_prox': ano_prox,
        'detalhes_dia': detalhes_dia,
        'hoje': hoje,
        'dias_com_ganho': dias_com_ganho,
        'dias_com_gasto': dias_com_gasto,
    }
    return render(request, 'mastidados/minha_agenda.html', contexto)
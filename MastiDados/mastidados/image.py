# Código corrigido para gerar o SVG sem erros de codificação
svg_code = """<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <!-- Fundo Circular (Padrao PWA) -->
  <circle cx="100" cy="100" r="95" fill="#16A34A" /> 
  
  <!-- Mascote Castor -->
  <circle cx="100" cy="90" r="50" fill="#8B4513" /> 
  
  <!-- Olhos -->
  <circle cx="80" cy="80" r="5" fill="white" />
  <circle cx="120" cy="80" r="5" fill="white" />
  
  <!-- Dado sendo mastigado -->
  <rect x="75" cy="120" width="50" height="40" rx="5" fill="#FDE047" /> 
  
  <!-- Dentes -->
  <rect x="92" y="120" width="8" height="12" fill="white" />
  <rect x="101" y="120" width="8" height="12" fill="white" />
  
  <!-- Detalhe do Semaforo (Verde e Vermelho) -->
  <circle cx="85" cy="140" r="3" fill="#EF4444" /> 
  <circle cx="100" cy="140" r="3" fill="#22C55E" /> 
</svg>
"""

# Salvando com codificação utf-8 explícita
with open("proposta_logo_mastidados.svg", "w", encoding="utf-8") as f:
    f.write(svg_code)

print("Arquivo 'proposta_logo_mastidados.svg' gerado com sucesso! Tente abrir novamente.")
# OlhAI - Gerador de Desenhos com IA
# Converte comandos de voz em SVG via LLM

import ollama
import json
import random
from config import MODELO_LLM

PROMPT_DESENHO = """Você é um artista digital. Converter o comando de voz em instruções SVG.

COMANDO DO USUÁRIO: {comando}

Responda APENAS em JSON (sem markdown, sem ```):
{{
  "tipo": "desenho" ou "padrao",
  "titulo": "Título do desenho",
  "instrucoes": [
    {{"tipo": "circulo", "cx": 100, "cy": 100, "r": 50, "cor": "#FF5733"}},
    {{"tipo": "linha", "x1": 10, "y1": 10, "x2": 200, "y2": 200, "cor": "#000", "largura": 2}},
    {{"tipo": "retangulo", "x": 50, "y": 50, "largura": 100, "altura": 80, "cor": "#3498db"}},
    {{"tipo": "poligono", "pontos": "100,10 40,198 190,78", "cor": "#e74c3c"}},
    {{"tipo": "texto", "x": 100, "y": 100, "texto": "Olá", "tamanho": 24, "cor": "#000"}}
  ],
  "animacao": true,
  "duracao": 3
}}

REGRAS:
- Componha desenhos lindos com várias formas geométricas
- Use cores vibrantes e combinações legais
- Para MANDALA ou PADRÃO: crie simetria radial
- Para DESENHO: use aproximação geométrica (ex: gato = círculos + triângulos)
- Duracao em segundos (2-5 segundos típico)
- Responda APENAS o JSON, nada mais!

EXEMPLO MANDALA:
{{
  "tipo": "padrao",
  "titulo": "Mandala Simples",
  "instrucoes": [
    {{"tipo": "circulo", "cx": 250, "cy": 250, "r": 200, "cor": "#FF6B6B", "preenchimento": false, "largura": 2}},
    {{"tipo": "circulo", "cx": 250, "cy": 250, "r": 150, "cor": "#4ECDC4", "preenchimento": false, "largura": 2}},
    {{"tipo": "circulo", "cx": 250, "cy": 250, "r": 100, "cor": "#FFE66D", "preenchimento": false, "largura": 2}},
    {{"tipo": "circulo", "cx": 250, "cy": 250, "r": 50, "cor": "#95E1D3", "preenchimento": true}}
  ],
  "animacao": true,
  "duracao": 2
}}
"""

# ─── BIBLIOTECA DE DESENHOS ──────────────────────────────────────────────────

BIBLIOTECA_DESENHOS = {
    "gato": {
        "tipo": "desenho",
        "titulo": "Gato Geométrico",
        "instrucoes": [
            # Cabeça
            {"tipo": "circulo", "cx": 250, "cy": 220, "r": 60, "cor": "#FF9999", "preenchimento": True},
            # Olho esquerdo
            {"tipo": "circulo", "cx": 230, "cy": 200, "r": 8, "cor": "#000", "preenchimento": True},
            # Olho direito
            {"tipo": "circulo", "cx": 270, "cy": 200, "r": 8, "cor": "#000", "preenchimento": True},
            # Nariz
            {"tipo": "poligono", "pontos": "250,220 245,235 255,235", "cor": "#FF69B4", "preenchimento": True},
            # Orelha esquerda
            {"tipo": "poligono", "pontos": "200,150 190,120 210,160", "cor": "#FF9999", "preenchimento": True},
            # Orelha direita
            {"tipo": "poligono", "pontos": "300,150 290,160 310,120", "cor": "#FF9999", "preenchimento": True},
            # Corpo
            {"tipo": "retangulo", "x": 220, "y": 280, "largura": 60, "altura": 80, "cor": "#FF9999", "preenchimento": True},
            # Cauda curvada
            {"tipo": "caminho", "d": "M 280 350 Q 320 340 330 300", "cor": "#FF9999", "largura": 8},
        ],
        "animacao": True,
        "duracao": 3
    },
    
    "coração": {
        "tipo": "desenho",
        "titulo": "Coração",
        "instrucoes": [
            # SVG path para coração
            {"tipo": "caminho", "d": "M 250 320 C 220 300 200 280 200 260 C 200 240 215 230 230 230 C 240 230 250 240 250 240 C 250 240 260 230 270 230 C 285 230 300 240 300 260 C 300 280 280 300 250 320", "cor": "#FF1744", "preenchimento": True},
        ],
        "animacao": True,
        "duracao": 2
    },
    
    "árvore": {
        "tipo": "desenho",
        "titulo": "Árvore Simples",
        "instrucoes": [
            # Tronco
            {"tipo": "retangulo", "x": 240, "y": 280, "largura": 20, "altura": 100, "cor": "#8B4513", "preenchimento": True},
            # Copa (triângulo)
            {"tipo": "poligono", "pontos": "250,100 150,250 350,250", "cor": "#228B22", "preenchimento": True},
            # Copa média
            {"tipo": "poligono", "pontos": "250,160 180,280 320,280", "cor": "#32CD32", "preenchimento": True},
        ],
        "animacao": True,
        "duracao": 2
    },
    
    "mandala": {
        "tipo": "padrao",
        "titulo": "Mandala Colorida",
        "instrucoes": [
            # Camadas de círculos
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 180, "cor": "#FF6B6B", "preenchimento": False, "largura": 3},
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 150, "cor": "#4ECDC4", "preenchimento": False, "largura": 3},
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 120, "cor": "#FFE66D", "preenchimento": False, "largura": 3},
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 90, "cor": "#A8E6CF", "preenchimento": False, "largura": 3},
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 60, "cor": "#FF8B94", "preenchimento": False, "largura": 3},
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 30, "cor": "#FFD3B6", "preenchimento": True},
            # Pontos decorativos
            {"tipo": "circulo", "cx": 250, "cy": 100, "r": 8, "cor": "#FF6B6B", "preenchimento": True},
            {"tipo": "circulo", "cx": 400, "cy": 250, "r": 8, "cor": "#4ECDC4", "preenchimento": True},
            {"tipo": "circulo", "cx": 250, "cy": 400, "r": 8, "cor": "#FFE66D", "preenchimento": True},
            {"tipo": "circulo", "cx": 100, "cy": 250, "r": 8, "cor": "#A8E6CF", "preenchimento": True},
        ],
        "animacao": True,
        "duracao": 4
    },
    
    "flor": {
        "tipo": "desenho",
        "titulo": "Flor Simples",
        "instrucoes": [
            # Pétalas
            {"tipo": "circulo", "cx": 250, "cy": 150, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            {"tipo": "circulo", "cx": 320, "cy": 180, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            {"tipo": "circulo", "cx": 320, "cy": 320, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            {"tipo": "circulo", "cx": 250, "cy": 350, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            {"tipo": "circulo", "cx": 180, "cy": 320, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            {"tipo": "circulo", "cx": 180, "cy": 180, "r": 30, "cor": "#FF69B4", "preenchimento": True},
            # Centro
            {"tipo": "circulo", "cx": 250, "cy": 250, "r": 40, "cor": "#FFD700", "preenchimento": True},
            # Talo
            {"tipo": "linha", "x1": 250, "y1": 350, "x2": 250, "y2": 450, "cor": "#228B22", "largura": 4},
            # Folhas
            {"tipo": "poligono", "pontos": "250,400 220,430 240,420", "cor": "#228B22", "preenchimento": True},
            {"tipo": "poligono", "pontos": "250,400 280,430 260,420", "cor": "#228B22", "preenchimento": True},
        ],
        "animacao": True,
        "duracao": 3
    },
    
    "estrela": {
        "tipo": "desenho",
        "titulo": "Estrela Brilhante",
        "instrucoes": [
            # Estrela 5 pontas
            {"tipo": "poligono", "pontos": "250,80 275,200 400,200 305,270 330,390 250,320 170,390 195,270 100,200 225,200", "cor": "#FFD700", "preenchimento": True},
            # Brilho interior
            {"tipo": "circulo", "cx": 250, "cy": 240, "r": 30, "cor": "#FFFF99", "preenchimento": True},
        ],
        "animacao": True,
        "duracao": 2
    }
}


class GeradorDesenhos:
    def __init__(self):
        self.modelo = MODELO_LLM
        self.ultimo_desenho = None
        self.processando = False
    
    def gerar_desenho(self, comando):
        """
        Converte comando de voz em instruções SVG
        Primeiro tenta encontrar na biblioteca, depois tenta Ollama, depois fallback
        Retorna: (sucesso, svg_instrucoes)
        """
        if not comando or len(comando) < 3:
            return False, {"erro": "Comando muito curto"}
        
        try:
            self.processando = True
            print(f"🎨 Gerando desenho: '{comando}'...")
            
            # 1️⃣ Tentar encontrar na biblioteca primeiro
            desenho_biblioteca = self._obter_desenho_da_biblioteca(comando)
            if desenho_biblioteca:
                self.ultimo_desenho = desenho_biblioteca
                print(f"✅ Desenho encontrado na biblioteca!")
                print(f"   Tipo: {desenho_biblioteca.get('tipo')}")
                print(f"   Título: {desenho_biblioteca.get('titulo')}")
                return True, desenho_biblioteca
            
            # 2️⃣ Se não encontrou, tentar Ollama
            print(f"📚 Não encontrado na biblioteca, consultando IA...")
            
            prompt = PROMPT_DESENHO.format(comando=comando)
            
            resposta = ollama.chat(
                model=self.modelo,
                messages=[{"role": "user", "content": prompt}],
                stream=False
            )
            
            resposta_bruta = resposta.get("message", {}).get("content", "").strip()
            print(f"📝 Resposta bruta (primeiros 300 chars):\n{resposta_bruta[:300]}")
            
            # Limpar markdown code blocks
            resposta_limpa = resposta_bruta
            if "```" in resposta_limpa:
                partes = resposta_limpa.split("```")
                if len(partes) >= 2:
                    resposta_limpa = partes[1]  # Pega conteúdo entre ```
                    if resposta_limpa.startswith("json"):
                        resposta_limpa = resposta_limpa[4:]
            
            resposta_limpa = resposta_limpa.strip()
            print(f"📝 Resposta limpa (primeiros 300 chars):\n{resposta_limpa[:300]}")
            
            # Tentar recuperar JSON truncado
            instrucoes = None
            try:
                instrucoes = json.loads(resposta_limpa)
            except json.JSONDecodeError as e:
                print(f"❌ Erro ao parse JSON: {e}")
                print(f"   Tentando recuperar JSON truncado...")
                
                # Tentar fechar JSON se tiver sido cortado
                resposta_recuperada = resposta_limpa
                
                # Contar colchetes abertos vs fechados
                abertos = resposta_recuperada.count('[') + resposta_recuperada.count('{')
                fechados = resposta_recuperada.count(']') + resposta_recuperada.count('}')
                
                if abertos > fechados:
                    print(f"   Detectado JSON truncado (+{abertos - fechados} colchetes abertos)")
                    # Fechar JSON truncado
                    diferenca = abertos - fechados
                    resposta_recuperada += ']' * (resposta_recuperada.count('[') - resposta_recuperada.count(']'))
                    resposta_recuperada += '}' * (resposta_recuperada.count('{') - resposta_recuperada.count('}'))
                    
                    try:
                        instrucoes = json.loads(resposta_recuperada)
                        print(f"   ✅ JSON recuperado com sucesso!")
                    except json.JSONDecodeError:
                        print(f"   ❌ Falha ao recuperar JSON")
                        instrucoes = None
            
            # Se ainda falhar, gerar fallback simples
            if not instrucoes or not isinstance(instrucoes, dict):
                print(f"❌ Usando desenho padrão (mandala simples)")
                instrucoes = self._gerar_desenho_fallback(comando)
            
            # Validar estrutura
            if not isinstance(instrucoes.get("instrucoes"), list):
                print(f"❌ Campo 'instrucoes' não é array ou faltando, usando fallback")
                instrucoes = self._gerar_desenho_fallback(comando)
            
            # Garantir campos obrigatórios
            if "tipo" not in instrucoes:
                instrucoes["tipo"] = "desenho"
            if "titulo" not in instrucoes:
                instrucoes["titulo"] = "Desenho sem título"
            if "animacao" not in instrucoes:
                instrucoes["animacao"] = True
            if "duracao" not in instrucoes:
                instrucoes["duracao"] = 3
            
            self.ultimo_desenho = instrucoes
            print(f"✅ Desenho gerado com sucesso!")
            print(f"   Tipo: {instrucoes.get('tipo')}")
            print(f"   Título: {instrucoes.get('titulo')}")
            print(f"   Formas: {len(instrucoes.get('instrucoes', []))}")
            return True, instrucoes
        
        except Exception as erro:
            print(f"❌ Erro ao gerar desenho: {erro}")
            import traceback
            traceback.print_exc()
            return False, {"erro": str(erro)}
        
        finally:
            self.processando = False
    
    def _obter_desenho_da_biblioteca(self, comando):
        """
        Procura na biblioteca por palavras-chave do comando
        Retorna o desenho se encontrado, None caso contrário
        """
        comando_lower = comando.lower()
        
        # Palavras-chave para cada tipo de desenho
        palavras_chave = {
            "gato": ["gato", "felino", "miau", "cat"],
            "coração": ["coração", "coração", "amor", "heart", "amo"],
            "árvore": ["árvore", "arvore", "tree", "planta", "floresta"],
            "mandala": ["mandala", "mandala"],
            "flor": ["flor", "flower", "rosa", "petalas", "tulipa"],
            "estrela": ["estrela", "star", "brilhante", "lua"],
        }
        
        # Procurar match nas palavras-chave
        for tipo_desenho, palavras in palavras_chave.items():
            for palavra in palavras:
                if palavra in comando_lower:
                    print(f"   ✅ Encontrado na biblioteca: '{tipo_desenho}' (palavra: '{palavra}')")
                    return BIBLIOTECA_DESENHOS.get(tipo_desenho)
        
        return None
    
    def _gerar_desenho_fallback(self, comando):
        """Gera desenho padrão quando Ollama falha - usa biblioteca quando possível"""
        # Tentar pegar da biblioteca, senão retorna mandala
        desenho = self._obter_desenho_da_biblioteca(comando)
        if desenho:
            return desenho
        
        # Fallback final: mandala da biblioteca
        return BIBLIOTECA_DESENHOS.get("mandala")
    
    def obter_ultimo_desenho(self):
        """Retorna o último desenho gerado"""
        return self.ultimo_desenho if self.ultimo_desenho else {}
    
    def esta_processando(self):
        """Verifica se está gerando desenho"""
        return self.processando

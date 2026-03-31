# OlhAI - Gerador de Desenhos com IA
# Converte comandos de voz em SVG via LLM

import ollama
import json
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

class GeradorDesenhos:
    def __init__(self):
        self.modelo = MODELO_LLM
        self.ultimo_desenho = None
        self.processando = False
    
    def gerar_desenho(self, comando):
        """
        Converte comando de voz em instruções SVG
        Retorna: (sucesso, svg_instrucoes)
        """
        if not comando or len(comando) < 3:
            return False, {"erro": "Comando muito curto"}
        
        try:
            self.processando = True
            print(f"🎨 Gerando desenho: '{comando}'...")
            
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
    
    def _gerar_desenho_fallback(self, comando):
        """Gera desenho padrão quando Ollama falha"""
        return {
            "tipo": "padrao",
            "titulo": "Mandala Simples (Fallback)",
            "instrucoes": [
                {"tipo": "circulo", "cx": 250, "cy": 250, "r": 200, "cor": "#FF6B6B", "preenchimento": False, "largura": 2},
                {"tipo": "circulo", "cx": 250, "cy": 250, "r": 150, "cor": "#4ECDC4", "preenchimento": False, "largura": 2},
                {"tipo": "circulo", "cx": 250, "cy": 250, "r": 100, "cor": "#FFE66D", "preenchimento": False, "largura": 2},
                {"tipo": "circulo", "cx": 250, "cy": 250, "r": 50, "cor": "#95E1D3", "preenchimento": True}
            ],
            "animacao": True,
            "duracao": 2
        }
            return False, {"erro": str(erro)}
        
        finally:
            self.processando = False
    
    def obter_ultimo_desenho(self):
        """Retorna o último desenho gerado"""
        return self.ultimo_desenho if self.ultimo_desenho else {}
    
    def esta_processando(self):
        """Verifica se está gerando desenho"""
        return self.processando

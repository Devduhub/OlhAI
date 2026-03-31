# OlhAI - Descritor de Ambiente e Tela

import ollama
import pyautogui
from PIL import Image
import re
import io
import base64
from config import MODELO_LLM

# Prompt para descrição de tela com visão multimodal
MODELO_VISAO = "llava:latest"

# Prompt para descrição de tela com visão multimodal
PROMPT_TELA_VISAO = """Você é OlhAI, assistente de leitura de tela para deficientes visuais brasileiros.
Analise este screenshot e descreva APENAS o conteúdo principal visível.

Responda em português brasileiro, de forma DIRETA e sem introduções.

REGRAS OBRIGATÓRIAS:
- Responda APENAS em português
- NÃO comece com "Vejo", "A imagem mostra", "Entendi" — vá direto ao conteúdo
- UMA FRASE CURTA apenas
- NÃO mencione botões, ícones, menus ou interface
- NÃO use asteriscos, hashes ou markdown

SE FOR YOUTUBE:
- Liste apenas títulos e canais visíveis
- Formato exato: "Vídeo 1, canal: [nome], título: [título]"
- Máximo 3 vídeos
- Termine com: "Qual vídeo você quer assistir?"

SE FOR SPOTIFY:
- Diga apenas: "Tocando agora: [música], de [artista]"
- Termine com: "Quer ouvir alguma?"

SE FOR EMAIL OU MENSAGENS:
- Formato: "Mensagem de [remetente]: [assunto]"
- Máximo 2 mensagens
- Termine com: "Qual quer abrir?"

SE FOR OUTRO APP:
- Nome do app + conteúdo principal em 1 frase
- Termine com: "Como posso ajudar?"

Exemplo correto: "Tocando agora: Bohemian Rhapsody, de Queen. Sugestões: Another One Bites The Dust. Quer ouvir alguma?"
Exemplo ERRADO: "Vejo um app de música tocando..."
"""


class DescritorOlhAI:
    def __init__(self):
        self.modelo = MODELO_LLM
        self.ultima_descricao = "Iniciando sistema OlhAI..."
        self.processando = False
        self._ultimo_contexto = []

    def obter_ultima_descricao(self):
        return self.ultima_descricao

    def esta_processando(self):
        return self.processando

    # ─── UTILITÁRIOS ──────────────────────────────────────────────────────────

    def _contar_pessoas(self, objetos):
        """Conta quantas vezes 'pessoa' aparece na lista de objetos"""
        return objetos.count("pessoa")

    def _limpar_resposta(self, texto):
        """Remove asteriscos, hashes, quebras de linha e lixo do texto"""
        if not texto or len(texto) < 3:
            return ""
        
        # Remove asteriscos e hashes
        texto = re.sub(r'\*+', '', texto)
        texto = re.sub(r'#+\s*', '', texto)
        
        # Remove quebras de linha excessivas
        texto = re.sub(r'\n+', ' ', texto)
        
        # Remove espaços múltiplos
        texto = re.sub(r'\s+', ' ', texto)
        
        # Remove frases inúteis no começo
        frases_ruins = [
            "entendi", "vejo", "a imagem mostra", "entendo", "posso ver",
            "vou descrever", "observe", "nesta imagem", "aqui está",
            "como i can", "i can see", "the image shows"
        ]
        
        texto_lower = texto.lower()
        for frase in frases_ruins:
            if texto_lower.startswith(frase):
                # Se começa com frase ruim, tira
                texto = texto[len(frase):].strip()
                texto_lower = texto.lower()
                if texto.startswith(":"):
                    texto = texto[1:].strip()
                break
        
        return texto.strip()

    # ─── MODO AMBIENTE ────────────────────────────────────────────────────────

    def descrever_ambiente(self, objetos):
        """
        Descreve o ambiente em português baseado nos objetos detectados
        Usa o model LLM local (Ollama) para gerar descrição natural
        """
        if not objetos:
            return False, "Ambiente limpo. Nenhum objeto identificado no momento."

        try:
            self.processando = True

            qtd_pessoas = self._contar_pessoas(objetos)
            objetos_unicos = list(dict.fromkeys(objetos))
            lista_objetos = ", ".join(objetos_unicos)

            # Importa o prompt requerido da config
            from config import PROMPT_DESCRICAO_AMBIENTE
            
            prompt = PROMPT_DESCRICAO_AMBIENTE.format(
                lista_objetos=lista_objetos,
                qtd_pessoas=qtd_pessoas if qtd_pessoas > 0 else "nenhuma"
            )

            mensagens = []
            if self._ultimo_contexto:
                mensagens.append({
                    "role": "assistant",
                    "content": self._ultimo_contexto[-1]
                })
            mensagens.append({"role": "user", "content": prompt})

            resposta = ollama.chat(
                model=self.modelo,
                messages=mensagens,
                stream=False
            )

            descricao = self._limpar_resposta(
                resposta.get("message", {}).get("content", "")
            )

            if descricao:
                self.ultima_descricao = descricao
                self._ultimo_contexto = [descricao]
                print(f"📝 Ambiente: {descricao}")
                return True, descricao

            return False, "Sem resposta do modelo."

        except Exception as erro:
            print(f"❌ Erro ao descrever ambiente: {erro}")
            import traceback
            traceback.print_exc()
            return False, "Não consegui descrever o ambiente agora."
        finally:
            self.processando = False

    # ─── MODO COMPUTADOR (LLaVA) ──────────────────────────────────────────────

    def _capturar_screenshot_base64(self):
        """
        Captura a tela e converte para string base64
        Otimizado para velocidade: resolução baixa + qualidade JPEG reduzida
        """
        import time
        t0 = time.time()
        
        screenshot = pyautogui.screenshot()
        t1 = time.time()

        # Reduz agressivamente para 960px de largura (muito mais rápido!)
        largura, altura = screenshot.size
        nova_largura = min(largura, 960)
        nova_altura = int(altura * nova_largura / largura)
        screenshot = screenshot.resize((nova_largura, nova_altura), Image.LANCZOS)
        t2 = time.time()

        buffer = io.BytesIO()
        # Qualidade JPEG reduzida (70 em vez de 85) = muito mais rápido
        screenshot.save(buffer, format="JPEG", quality=70)
        buffer.seek(0)
        t3 = time.time()

        # Converte para base64 STRING
        b64_string = base64.b64encode(buffer.read()).decode("utf-8")
        t4 = time.time()
        
        print(f"⏱️ Screenshot: {(t1-t0)*1000:.0f}ms | Resize: {(t2-t1)*1000:.0f}ms | JPEG: {(t3-t2)*1000:.0f}ms | B64: {(t4-t3)*1000:.0f}ms | TOTAL: {(t4-t0)*1000:.0f}ms")
        
        return b64_string

    def descrever_tela(self):
        """
        Descreve o conteúdo da tela atual usando visão multimodal (LLaVA)
        Com fallback automático se LLaVA falhar
        """
        import time
        try:
            self.processando = True
            t_inicio = time.time()

            print("📸 Capturando tela para análise visual...")
            b64_string = self._capturar_screenshot_base64()
            t_captura = time.time()

            print(f"🔄 Enviando para LLaVA ({MODELO_VISAO})...")
            
            try:
                resposta = ollama.chat(
                    model=MODELO_VISAO,
                    messages=[{
                        "role": "user",
                        "content": PROMPT_TELA_VISAO,
                        "images": [b64_string]
                    }],
                    stream=False
                )
            except Exception as erro_llava:
                print(f"⚠️ Erro ao conectar com LLaVA: {erro_llava}")
                print(f"⚠️ Usando fallback simples...")
                descricao = self._gerar_descricao_fallback()
                self.ultima_descricao = descricao
                return True, descricao
            
            t_ollama = time.time()
            print(f"⏱️ Captura+Ollama levou: {(t_ollama-t_inicio)*1000:.0f}ms")

            resposta_bruta = resposta.get("message", {}).get("content", "")
            print(f"📝 Resposta bruta: {resposta_bruta[:100]}")

            # Valida se resposta é lixo (caracteres inválidos)
            if self._eh_resposta_invalida(resposta_bruta):
                print(f"❌ Resposta inválida detectada - usando fallback")
                descricao = self._gerar_descricao_fallback()
                self.ultima_descricao = descricao
                return True, descricao

            descricao = self._limpar_resposta(resposta_bruta)

            if descricao and len(descricao) > 5:
                self.ultima_descricao = descricao
                t_fim = time.time()
                print(f"🖥️ Tela (LLaVA): {descricao[:120]}... [TOTAL: {(t_fim-t_inicio)*1000:.0f}ms]")
                return True, descricao

            # Se resposta vazia ou muito curta, usa fallback
            print(f"⚠️ Resposta muito curta - usando fallback")
            descricao = self._gerar_descricao_fallback()
            self.ultima_descricao = descricao
            return True, descricao

        except Exception as erro:
            print(f"❌ Erro LLaVA: {erro}")
            import traceback
            traceback.print_exc()
            # Fallback em caso de erro crítico
            descricao = self._gerar_descricao_fallback()
            self.ultima_descricao = descricao
            return True, descricao
        finally:
            self.processando = False

    def _eh_resposta_invalida(self, texto):
        """
        Verifica se a resposta contém caracteres inválidos/ilegíveis
        Indicativo de erro no modelo ou encoding
        """
        if not texto:
            return True
        
        # Caracteres de controle ou especiais demais
        caracteres_ruins = 0
        for char in texto:
            if ord(char) < 32 and char not in '\n\t\r':
                caracteres_ruins += 1
        
        # Se mais de 30% da resposta é lixo, tá inválida
        percentual_lixo = caracteres_ruins / max(len(texto), 1)
        if percentual_lixo > 0.3:
            print(f"⚠️ {percentual_lixo*100:.1f}% da resposta é lixo")
            return True
        
        # Se resposta é só símbolos estranhos
        if all(ord(c) > 127 or c.isspace() for c in texto):
            return True
        
        return False

    def _gerar_descricao_fallback(self):
        """
        Fallback cuando LLaVA falha: descrição simples da tela
        Útil quando modelo está com problemas
        """
        print("⚠️ LLaVA com problemas - usando fallback simples...")
        
        # Fallback básico: descrever genericamente
        descricoes = [
            "Sistema operacional em funcionamento.",
            "Tela do computador visível.",
            "Aplicativo ou janela aberta.",
            "Conteúdo na tela do desktop.",
            "Modo computador ativado. Como posso ajudar?"
        ]
        
        import random
        return random.choice(descricoes)
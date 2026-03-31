# OlhAI - Descritor de Ambiente e Tela

import ollama
import pyautogui
from PIL import Image
import re
import io
import base64
from config import MODELO_LLM

# Modelo de visão para descrição de tela
MODELO_VISAO = "llava:latest"

# Prompt para descrição de tela com visão multimodal
PROMPT_TELA_VISAO = """Você é OlhAI, assistente de leitura de tela para deficientes visuais brasileiros.
Analise este screenshot e descreva APENAS o conteúdo principal visível na tela.

Regras:
- Responda APENAS em português brasileiro
- NÃO comece com "Vejo", "A imagem mostra", "Entendi" ou introduções
- Vá direto ao conteúdo

Se for YOUTUBE:
- Liste apenas títulos e canais visíveis no centro
- Formato: "Vídeo 1, canal: [nome], título: [título]. Vídeo 2, canal: [nome], título: [título]."
- Máximo 4 vídeos
- Ignore botões, menus, categorias, views, sidebar
- Termine com: "Qual vídeo você quer assistir?"

Se for SPOTIFY:
- Diga o que está tocando e liste até 2 sugestões
- Termine com: "Quer ouvir alguma?"

Se for EMAIL ou MENSAGENS:
- Liste remetente e assunto das mensagens visíveis
- Termine com: "Qual quer abrir?"

Se for outro app:
- Diga o nome do app e descreva o conteúdo principal em 1 frase
- Termine com: "Como posso ajudar?"

NUNCA mencione botões, ícones, menus ou elementos da interface.
NUNCA use bullet points, asteriscos ou formatação markdown.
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
        """Remove asteriscos, hashes e quebras de linha excessivas do texto"""
        texto = re.sub(r'\*+', '', texto)
        texto = re.sub(r'#+\s*', '', texto)
        texto = re.sub(r'\n+', ' ', texto)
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
            return False, "Não consegui descrever o ambiente agora."
        finally:
            self.processando = False

    # ─── MODO COMPUTADOR (LLaVA) ──────────────────────────────────────────────

    def _capturar_screenshot_base64(self):
        """
        Captura a tela e converte para string base64
        Usado para enviar para modelos de visão multimodal
        """
        screenshot = pyautogui.screenshot()

        # Reduz para 1280px de largura para acelerar processamento
        largura, altura = screenshot.size
        nova_largura = min(largura, 1280)
        nova_altura = int(altura * nova_largura / largura)
        screenshot = screenshot.resize((nova_largura, nova_altura), Image.LANCZOS)

        buffer = io.BytesIO()
        screenshot.save(buffer, format="JPEG", quality=85)
        buffer.seek(0)

        # Converte para base64 STRING (não bytes)
        b64_string = base64.b64encode(buffer.read()).decode("utf-8")
        return b64_string

    def descrever_tela(self):
        """
        Descreve o conteúdo da tela atual usando visão multimodal (LLaVA)
        Funciona com qualquer app: YouTube, Spotify, Word, etc.
        """
        try:
            self.processando = True

            print("📸 Capturando tela para análise visual...")
            b64_string = self._capturar_screenshot_base64()

            resposta = ollama.chat(
                model=MODELO_VISAO,
                messages=[{
                    "role": "user",
                    "content": PROMPT_TELA_VISAO,
                    "images": [b64_string]
                }],
                stream=False
            )

            descricao = self._limpar_resposta(
                resposta.get("message", {}).get("content", "")
            )

            if descricao:
                self.ultima_descricao = descricao
                print(f"🖥️ Tela (LLaVA): {descricao[:120]}...")
                return True, descricao

            return False, "Não consegui interpretar a tela."

        except Exception as erro:
            print(f"❌ Erro LLaVA: {erro}")
            return False, "Erro ao analisar a tela."
        finally:
            self.processando = False
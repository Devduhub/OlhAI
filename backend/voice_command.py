# OlhAI - Reconhecimento de Voz e Processamento de Comandos

import threading
import speech_recognition as sr
from config import MODO_PADRAO, MENSAGENS, MODOS_DISPONIVEIS, CONTATO_EMERGENCIA
from emergency import GerenciadorEmergencia

ESTADO_NORMAL = "normal"
ESTADO_AGUARDANDO_CONFIRMACAO_EMERGENCIA = "aguardando_emergencia"


class OuvidorVozOlhAI:

    def __init__(self, callback_mudar_modo=None, callback_falar=None, callback_comando=None):
        self.reconhecedor = sr.Recognizer()
        self.microfone = sr.Microphone()
        self.modo_atual = MODO_PADRAO
        self.ouvindo = False
        self.callback_modo = callback_mudar_modo
        self.callback_falar = callback_falar
        self.callback_comando = callback_comando  # Para processar comandos especiais (desenho)
        self.estado = ESTADO_NORMAL

        # Gerenciador de emergência com acesso ao sistema de voz
        self.emergencia = GerenciadorEmergencia(callback_falar=callback_falar)

        self.reconhecedor.dynamic_energy_threshold = True
        self.reconhecedor.energy_threshold = 300

    # ─── MODO ─────────────────────────────────────────────────────────────────

    def definir_modo(self, novo_modo):
        if novo_modo not in MODOS_DISPONIVEIS:
            return False
        self.modo_atual = novo_modo
        print(f"✓ Modo → {novo_modo}")
        if self.callback_modo:
            self.callback_modo(novo_modo)
        return True

    def obter_modo_atual(self):
        return self.modo_atual

    # ─── VOZ ──────────────────────────────────────────────────────────────────

    def _falar(self, texto):
        if self.callback_falar:
            self.callback_falar(texto)
        else:
            print(f"[VOZ] {texto}")

    # ─── EMERGÊNCIA ───────────────────────────────────────────────────────────

    def _iniciar_fluxo_emergencia(self):
        self.estado = ESTADO_AGUARDANDO_CONFIRMACAO_EMERGENCIA
        nome = CONTATO_EMERGENCIA["nome"]
        self._falar(
            f"Emergência ativada. Deseja ligar para a polícia ou para {nome}?"
        )
        print(f"🚨 Aguardando escolha: polícia ou {nome}")

    def _processar_confirmacao_emergencia(self, comando):
        nome = CONTATO_EMERGENCIA["nome"].lower()

        escolheu_policia = any(p in comando for p in [
            "polícia", "policia", "190", "polícia militar", "pm"
        ])
        escolheu_contato = any(p in comando for p in [
            nome, "contato", "família", "familia", "mãe", "mae", "pai", "familiar"
        ])
        cancelou = any(p in comando for p in [
            "cancela", "cancelar", "não", "nao", "esquece"
        ])

        if escolheu_policia:
            self.estado = ESTADO_NORMAL
            self.emergencia.ligar_policia()

        elif escolheu_contato:
            self.estado = ESTADO_NORMAL
            self.emergencia.ligar_contato_emergencia()

        elif cancelou:
            self.estado = ESTADO_NORMAL
            self._falar("Emergência cancelada.")

        else:
            nome_display = CONTATO_EMERGENCIA["nome"]
            self._falar(
                f"Não entendi. Diga polícia para chamar a polícia, "
                f"ou {nome_display} para ligar pelo WhatsApp."
            )

    # ─── COMANDOS ─────────────────────────────────────────────────────────────

    def _processar_comando(self, texto_comando):
        comando = texto_comando.lower().strip()
        print(f"🎤 Comando: '{comando}'")

        if self.estado == ESTADO_AGUARDANDO_CONFIRMACAO_EMERGENCIA:
            self._processar_confirmacao_emergencia(comando)
            return "confirmacao_emergencia"

        # ── MUDANÇA DE MODO (detecta "modo ...") ──
        if any(c in comando for c in [
            "modo computador", "ativar computador", "abrir computador"
        ]):
            self.definir_modo("computador")
            return "computador"

        if any(c in comando for c in [
            "modo ambiente", "ativar ambiente", "voltar ambiente", "câmera"
        ]):
            self.definir_modo("ambiente")
            return "ambiente"

        if any(c in comando for c in [
            "modo desenho", "ativar desenho", "desenhar modo"
        ]):
            self.definir_modo("desenho")
            return "desenho"

        # ── SE JÁ ESTÁ EM MODO DESENHO, processar comando de desenho ──
        if self.modo_atual == "desenho" and any(c in comando for c in [
            "desenha", "desenhe", "desenhar", "gera", "cria", "pinta", "padrão",
            "mandala", "geométrico", "geometrico", "draw", "create", "make"
        ]):
            print(f"   ✅ Comando de desenho detectado em modo desenho")
            return f"desenho:{texto_comando}"

        # ── EMERGÊNCIA ──
        if any(c in comando for c in [
            "ligar emergência", "ligar emergencia",
            "emergência", "emergencia",
            "socorro", "ajuda urgente",
            "chama a polícia", "chama policia",
            "me ajuda", "preciso de ajuda"
        ]):
            self._iniciar_fluxo_emergencia()
            return "emergencia"

        # ── OUTROS COMANDOS ──
        if any(c in comando for c in [
            "o que você vê", "o que você ve", "descreva", "o que tem aqui"
        ]):
            return "descrever_agora"

        if any(c in comando for c in ["repita", "repete", "fala de novo"]):
            return "repetir"

        return None

    # ─── LOOP ─────────────────────────────────────────────────────────────────

    def _ouvir_e_processar(self):
        print("🎙️ Reconhecimento de voz ativo.")
        self.ouvindo = True

        while self.ouvindo:
            try:
                with self.microfone as source:
                    self.reconhecedor.adjust_for_ambient_noise(source, duration=0.3)
                    audio = self.reconhecedor.listen(
                        source, timeout=5, phrase_time_limit=5
                    )

                try:
                    texto = self.reconhecedor.recognize_google(audio, language="pt-BR")
                    print(f"🎤 [RECONHECIDO] '{texto}'")
                    print(f"   Modo atual: {self.modo_atual}")
                    
                    resultado = self._processar_comando(texto)
                    print(f"   Resultado do processamento: {resultado}")
                    
                    # Se o comando for do tipo desenho:{comando}, passar para callback
                    if resultado and resultado.startswith("desenho:") and self.callback_comando:
                        comando_desenho = resultado.split(":", 1)[1].strip()
                        print(f"🎨 [VOZ] Chamando callback com comando: '{comando_desenho}'")
                        self.callback_comando(comando_desenho)
                    else:
                        if resultado and resultado.startswith("desenho:") and not self.callback_comando:
                            print(f"❌ [VOZ] callback_comando não foi inicializado!")
                        
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as erro:
                    print(f"⚠ Erro no reconhecimento: {erro}")

            except sr.WaitTimeoutError:
                pass
            except Exception as erro:
                print(f"❌ Erro no ouvidor: {erro}")

    # ─── CONTROLE ─────────────────────────────────────────────────────────────

    def iniciar_ouvinte(self):
        if self.ouvindo:
            return
        thread = threading.Thread(target=self._ouvir_e_processar, daemon=True)
        thread.start()
        print("✓ Ouvidor iniciado.")

    def parar_ouvinte(self):
        self.ouvindo = False

    def esta_ouvindo(self):
        return self.ouvindo

    def obter_estado(self):
        return self.estado
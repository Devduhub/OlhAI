# OlhAI - Gerador e Reprodutor de Áudio
# Este módulo gerencia síntese de fala (TTS) e reprodução de áudio

"""
Módulo de áudio do OlhAI
Responsável por: gerar MP3 com edge-tts e reproduzir com pygame
"""

import asyncio
import threading
import queue
import pygame
import edge_tts
import os
from pathlib import Path
from config import VOZ_SISTEMA, ARQUIVO_VOZ_PADRAO


class GerenciadorAudioOlhAI:
    """
    Gerencia geração (TTS) e reprodução de áudio
    Usa fila thread-safe para processar áudio sem bloquear a aplicação
    """

    def __init__(self):
        """Inicializa pygame mixer e fila de áudio"""
        pygame.mixer.init()
        self.fila_audio = queue.Queue()
        self.reproducao_ativa = False
        
        # 👇 Criar pasta temp se não existir
        self.pasta_temp = self._obter_pasta_temp()
        os.makedirs(self.pasta_temp, exist_ok=True)

        # Inicia thread de reprodução em background
        self.thread_reprodutor = threading.Thread(
            target=self._processar_fila_audio, daemon=True
        )
        self.thread_reprodutor.start()
        print("✓ Sistema de áudio inicializado")
    
    def _obter_pasta_temp(self):
        """Retorna caminho absoluto para pasta temp de áudio"""
        # Usar pasta do backend como base
        pasta_backend = Path(__file__).parent
        pasta_audio = pasta_backend / "audio_temp"
        return str(pasta_audio)
    
    def _obter_caminho_audio(self, nome_arquivo=None):
        """Retorna caminho absoluto do arquivo de áudio"""
        if nome_arquivo is None:
            nome_arquivo = ARQUIVO_VOZ_PADRAO
        return os.path.join(self.pasta_temp, nome_arquivo)

    def _processar_fila_audio(self):
        """
        Thread dedicada para reproduzir áudio da fila
        Executa continuamente em background
        """
        while True:
            try:
                # Aguarda arquivo de áudio na fila
                arquivo = self.fila_audio.get()

                # Carrega e reproduz o arquivo
                pygame.mixer.music.load(arquivo)
                self.reproducao_ativa = True
                pygame.mixer.music.play()

                # Aguarda fim da reprodução
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)

                # Libera o arquivo para ser sobrescrito
                pygame.mixer.music.unload()
                self.reproducao_ativa = False

                # Marca tarefa como concluída
                self.fila_audio.task_done()

            except Exception as erro:
                print(f"❌ Erro ao reproduzir áudio: {erro}")
                self.reproducao_ativa = False

    async def _gerar_mp3_async(self, texto, caminho_arquivo):
        """
        Gera arquivo MP3 a partir de texto usando edge-tts (async)
        Params:
            texto: conteúdo a ser convertido em fala
            caminho_arquivo: onde salvar o MP3
        """
        try:
            comunicador = edge_tts.Communicate(texto, voice=VOZ_SISTEMA)
            await comunicador.save(caminho_arquivo)
        except Exception as erro:
            print(f"❌ Erro ao gerar áudio TTS: {erro}")
            raise

    def gerar_audio_sincrono(self, texto, caminho_arquivo):
        """
        Gera MP3 de forma síncrona (usando asyncio.run)
        Params:
            texto: conteúdo a ser convertido em fala
            caminho_arquivo: onde salvar o MP3
        Retorna: bool indicando sucesso
        """
        try:
            asyncio.run(self._gerar_mp3_async(texto, caminho_arquivo))
            return True
        except Exception as erro:
            print(f"❌ Falha ao gerar áudio: {erro}")
            return False

    def falar_imediatamente(self, texto, caminho_arquivo=None):
        """
        Gera áudio e enfileira para reprodução imediata
        Params:
            texto: conteúdo a ser falado
            caminho_arquivo: nome do arquivo MP3 (usa padrão se não informado)
        """
        try:
            # Valida texto
            if not texto or len(texto.strip()) < 3:
                print(f"⚠️ Texto muito curto ou vazio: '{texto}'")
                return
            
            # Valida se texto é basicamente lixo
            if self._eh_texto_invalido(texto):
                print(f"⚠️ Texto inválido, não gerando áudio: '{texto}'")
                return
            
            # 👇 Usar caminho absoluto
            if caminho_arquivo is None:
                caminho_arquivo = self._obter_caminho_audio()
            else:
                caminho_arquivo = self._obter_caminho_audio(caminho_arquivo)
            
            # Gera o arquivo MP3
            sucesso = self.gerar_audio_sincrono(texto, caminho_arquivo)

            if sucesso:
                # Enfileira para reprodução
                self.fila_audio.put(caminho_arquivo)
                print(f"🔊 Áudio enfileirado: {texto[:50]}...")
            else:
                print(f"⚠️ Não foi possível gerar áudio para: {texto}")

        except Exception as erro:
            print(f"❌ Erro ao falar imediatamente: {erro}")

    def _eh_texto_invalido(self, texto):
        """
        Verifica se o texto é lixo (caracteres ilegíveis)
        Evita tentar gerar áudio de sequências aleatórias
        """
        if not texto:
            return True
        
        # Contar caracteres inválidos
        caracteres_invalidos = 0
        for char in texto:
            if ord(char) < 32 and char not in '\n\t\r' or ord(char) > 127:
                caracteres_invalidos += 1
        
        # Se mais de 40% é lixo, não gera áudio
        if len(texto) > 0:
            percentual = caracteres_invalidos / len(texto)
            if percentual > 0.4:
                return True
        
        # Edge case: só espaços em branco
        if texto.strip() == "":
            return True
        
        return False

    def esta_reproduzindo(self):
        """
        Verifica se há reprodução de áudio ativa
        Retorna: bool
        """
        return self.reproducao_ativa

    def obter_tamanho_fila(self):
        """
        Retorna quantos arquivos estão na fila de reprodução
        Retorna: int
        """
        return self.fila_audio.qsize()

    def aguardar_conclusao(self):
        """
        Bloqueia até que toda a fila de áudio seja processada
        Útil para garantir que tudo foi reproduzido antes de encerrar
        """
        self.fila_audio.join()

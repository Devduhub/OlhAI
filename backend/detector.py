# OlhAI - Detector de Objetos com YOLO
# Este módulo gerencia a captura de vídeo e detecção de objetos em tempo real

"""
Módulo de detecção visual usando YOLO
Responsável por capturar frames da câmera ou tela e executar inferência
"""

import cv2
import numpy as np
import pyautogui
from ultralytics import YOLO
from config import (
    CAMINHO_MODELO_YOLO,
    TAMANHO_FRAME,
    ID_CAMERA,
    TRADUCAO_OBJETOS
)


class DetectorOlhAI:
    """
    Classe responsável pela detecção de objetos em imagens
    Utiliza YOLOv8 para análise visual em tempo real
    """

    def __init__(self):
        """Inicializa o detector carregando o modelo YOLO"""
        print("Carregando modelo YOLO para OlhAI...")
        self.modelo = YOLO(CAMINHO_MODELO_YOLO)
        print("✓ Modelo YOLO carregado com sucesso!")
        self.camera = None

    def abrir_camera(self):
        """
        Abre a câmera integrada do dispositivo
        Retorna: cv2.VideoCapture ou None se falhar
        """
        try:
            self.camera = cv2.VideoCapture(ID_CAMERA)
            if not self.camera.isOpened():
                print("⚠ Erro ao abrir câmera")
                return None
            return self.camera
        except Exception as erro:
            print(f"❌ Erro ao abrir câmera: {erro}")
            return None

    def fechar_camera(self):
        """Fecha a câmera corretamente"""
        if self.camera:
            self.camera.release()

    def capturar_frame_camera(self):
        """
        Captura um frame da câmera
        Retorna: frame (np.array) ou None se houver erro
        """
        if not self.camera:
            self.abrir_camera()

        ret, frame = self.camera.read()
        if not ret:
            return None
        return frame

    def capturar_tela(self):
        """
        Captura a tela inteira do computador
        Retorna: frame (np.array) convertido para BGR
        """
        screenshot = pyautogui.screenshot()
        frame = np.array(screenshot)
        # Converte RGB (screenshot) para BGR (OpenCV)
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        return frame

    def redimensionar_frame(self, frame, tamanho=TAMANHO_FRAME):
        """
        Redimensiona o frame para tamanho padrão
        Params:
            frame: imagem original
            tamanho: tupla (largura, altura)
        Retorna: frame redimensionado
        """
        return cv2.resize(frame, tamanho)

    def traduzir_nome_objeto(self, nome_ingles):
        """
        Traduz nome do objeto em inglês para português
        Params:
            nome_ingles: nome original do YOLO
        Retorna: nome em português ou original se não encontrado
        """
        return TRADUCAO_OBJETOS.get(nome_ingles, nome_ingles)

    def detectar_objetos(self, frame):
        """
        Executa detecção de objetos no frame
        Params:
            frame: imagem para análise
        Retorna: tupla (frame_anotado, lista_objetos_em_português)
        """
        # Executa inferência do YOLO
        resultados = self.modelo(frame, verbose=False)

        # Desenha caixas de delimitação no frame
        frame_anotado = resultados[0].plot()

        # Extrai nomes dos objetos detectados (sem duplicatas)
        nomes_ingles = list(
            set([self.modelo.names[int(classe)] for classe in resultados[0].boxes.cls])
        )

        # Traduz para português
        nomes_portugues = [self.traduzir_nome_objeto(nome) for nome in nomes_ingles]

        return frame_anotado, nomes_portugues

from flask import Flask, Response, jsonify
from flask_cors import CORS
import cv2
import threading
import time

from config import HOST_SERVIDOR, PORTA_SERVIDOR, MODO_DEBUG, THREADED, INTERVALO_DESCRICAO, MENSAGENS
from detector import DetectorOlhAI
from describer import DescritorOlhAI
from audio import GerenciadorAudioOlhAI
from voice_command import OuvidorVozOlhAI

aplicacao = Flask(__name__)
CORS(aplicacao, origins=["http://localhost:5173"])

print(MENSAGENS["iniciando"])

detector = DetectorOlhAI()
detector.abrir_camera()
descritor = DescritorOlhAI()
gerenciador_audio = GerenciadorAudioOlhAI()

def callback_mudar_modo(novo_modo):
    if novo_modo == "computador":
        gerenciador_audio.falar_imediatamente(MENSAGENS["modo_computador_ativado"])
    else:
        gerenciador_audio.falar_imediatamente(MENSAGENS["modo_ambiente_ativado"])

ouvidor = OuvidorVozOlhAI(
    callback_mudar_modo=callback_mudar_modo,
    callback_falar=gerenciador_audio.falar_imediatamente
)
ouvidor.iniciar_ouvinte()

estado_sistema = {
    "objetos_detectados": [],
    "descricao_ambiente": "Aguardando análise...",
    "modo_operacao": ouvidor.obter_modo_atual(),
    "timestamp_ultima_analise": 0
}

lock_estado = threading.Lock()

def _em_emergencia():
    """Retorna True se há emergência ativa — pausa análise e áudio."""
    return (
        ouvidor.obter_estado() == "aguardando_emergencia" or
        ouvidor.emergencia.esta_em_andamento()
    )

def _analisar_em_background(objetos, modo):
    # ── Não analisa nem fala durante emergência ──
    if _em_emergencia():
        print("🚨 Emergência ativa — análise pausada")
        return

    if descritor.esta_processando():
        return

    try:
        print(f"🔍 Analisando: modo {modo}")
        if modo == "computador":
            sucesso, descricao = descritor.descrever_tela()
        else:
            sucesso, descricao = descritor.descrever_ambiente(objetos)

        if sucesso:
            # ── Checa novamente antes de falar (emergência pode ter iniciado durante análise) ──
            if _em_emergencia():
                print("🚨 Emergência iniciada durante análise — descartando áudio")
                return

            with lock_estado:
                estado_sistema["descricao_ambiente"] = descricao
                estado_sistema["timestamp_ultima_analise"] = time.time()

            indice = int(time.time()) % 3
            gerenciador_audio.falar_imediatamente(descricao, f"audio_{indice}.mp3")

    except Exception as erro:
        print(f"❌ Erro ao analisar: {erro}")

def _gerar_frames_stream():
    contador_frames = 0

    while True:
        try:
            modo = ouvidor.obter_modo_atual()

            if modo == "computador":
                frame = detector.capturar_tela()
            else:
                frame = detector.capturar_frame_camera()
                if frame is None:
                    continue

            frame_anotado, objetos_detectados = detector.detectar_objetos(frame)

            with lock_estado:
                estado_sistema["objetos_detectados"] = objetos_detectados
                estado_sistema["modo_operacao"] = modo

            contador_frames += 1

            # ── Só dispara análise se não houver emergência ativa ──
            if (
                contador_frames % INTERVALO_DESCRICAO == 0
                and not descritor.esta_processando()
                and not _em_emergencia()
            ):
                print(f"⏱ Frame {contador_frames} | Modo: {modo}")
                if modo == "computador":
                    threading.Thread(
                        target=_analisar_em_background,
                        args=([], modo),
                        daemon=True
                    ).start()
                elif objetos_detectados:
                    threading.Thread(
                        target=_analisar_em_background,
                        args=(objetos_detectados, modo),
                        daemon=True
                    ).start()

            ret, buffer = cv2.imencode(".jpg", frame_anotado)
            frame_bytes = buffer.tobytes()
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")

        except Exception as erro:
            print(f"❌ Erro no stream: {erro}")

# ─── ROTAS ────────────────────────────────────────────────────────────────────

@aplicacao.route("/video")
def rota_video():
    return Response(_gerar_frames_stream(), mimetype="multipart/x-mixed-replace; boundary=frame")

@aplicacao.route("/dados")
def rota_dados():
    with lock_estado:
        return jsonify({
            "objetos_detectados": estado_sistema["objetos_detectados"],
            "descricao_ambiente": estado_sistema["descricao_ambiente"],
            "modo_operacao": estado_sistema["modo_operacao"]
        })

@aplicacao.route("/status")
def rota_status():
    return jsonify({
        "estado": "operacional",
        "voz_ativa": ouvidor.esta_ouvindo(),
        "modo": ouvidor.obter_modo_atual(),
        "estado_voz": ouvidor.obter_estado(),
        "em_emergencia": _em_emergencia(),
        "fila_audio": gerenciador_audio.obter_tamanho_fila()
    })

# ─── INICIALIZAÇÃO ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(MENSAGENS["servidor_iniciando"])
    print(f"🌐 http://{HOST_SERVIDOR}:{PORTA_SERVIDOR}")
    try:
        aplicacao.run(host=HOST_SERVIDOR, port=PORTA_SERVIDOR, debug=MODO_DEBUG, threaded=THREADED)
    except KeyboardInterrupt:
        print("\n⏹ Encerrando OlhAI...")
        ouvidor.parar_ouvinte()
        gerenciador_audio.aguardar_conclusao()
        detector.fechar_camera()
        print("✓ Encerrado.")
# OlhAI - Módulo de Emergência
# Fluxo: abre WhatsApp → busca contato (via clipboard) → seleciona → Ligar → Voz

import os
import time
import threading
import subprocess
import pyautogui
import pyperclip
from dotenv import load_dotenv

from config import CONTATO_EMERGENCIA, NUMERO_POLICIA

# Carrega variáveis de ambiente
load_dotenv()

# ── Resolução base de referência (calibrada no print) ─────────────────────────
BASE_W = 1456
BASE_H = 816

# ── Coordenadas calibradas (base 1456x816) ────────────────────────────────────
COORD_CAMPO_BUSCA = (int(os.getenv("COORD_CAMPO_X", "190")), int(os.getenv("COORD_CAMPO_Y", "94")))
COORD_CONTATO     = (190, 232)   # primeiro resultado após digitar o nome
COORD_BOTAO_LIGAR = (int(os.getenv("COORD_LIGAR_X", "1318")), int(os.getenv("COORD_LIGAR_Y", "53")))
COORD_BOTAO_VOZ   = (int(os.getenv("COORD_VOZ_X", "1155")), int(os.getenv("COORD_VOZ_Y", "144")))

# Script PowerShell agressivo — restaura + traz para frente + força foco
_PS_FOCO = """
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32 {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern IntPtr SetFocus(IntPtr hWnd);
}
"@
$proc = Get-Process | Where-Object { $_.ProcessName -like "*WhatsApp*" } | Select-Object -First 1
if ($proc) {
    $hwnd = $proc.MainWindowHandle
    [Win32]::ShowWindow($hwnd, 9)
    Start-Sleep -Milliseconds 500
    [Win32]::ShowWindow($hwnd, 3)
    Start-Sleep -Milliseconds 300
    [Win32]::BringWindowToTop($hwnd)
    Start-Sleep -Milliseconds 200
    [Win32]::SetForegroundWindow($hwnd)
    Start-Sleep -Milliseconds 200
    [Win32]::SetFocus($hwnd)
}
"""


class GerenciadorEmergencia:

    def __init__(self, callback_falar=None):
        self.callback_falar = callback_falar
        self._em_andamento = False

    # ── Utilitários ───────────────────────────────────────────────────────────

    def _falar(self, texto):
        if self.callback_falar:
            self.callback_falar(texto)
        print(f"[EMERGÊNCIA] {texto}")

    def _escalar(self, x, y):
        larg, alt = pyautogui.size()
        return int(x * larg / BASE_W), int(y * alt / BASE_H)

    def _clicar(self, x, y, descricao=""):
        ex, ey = self._escalar(x, y)
        print(f"🖱️  Clicando em {descricao} ({ex}, {ey})")
        pyautogui.moveTo(ex, ey, duration=0.5)
        time.sleep(0.3)
        pyautogui.click()
        time.sleep(0.3)

    # ── Foco via PowerShell ───────────────────────────────────────────────────

    def _focar_whatsapp(self):
        """Força foco no WhatsApp Desktop via PowerShell (funciona no Windows 11)."""
        try:
            subprocess.run(
                ["powershell", "-Command", _PS_FOCO],
                capture_output=True,
                timeout=8
            )
            time.sleep(1.5)
            print("✅ WhatsApp em foco")
            return True
        except Exception as erro:
            print(f"⚠️  Erro ao focar: {erro}")
            return False

    def _garantir_whatsapp_aberto(self):
        """Abre o WhatsApp se não estiver rodando."""
        resultado = subprocess.run(
            ["powershell", "-Command",
             "Get-Process | Where-Object { $_.ProcessName -like '*WhatsApp*' }"],
            capture_output=True, text=True, timeout=5
        )
        if not resultado.stdout.strip():
            print("📱 WhatsApp não encontrado — abrindo...")
            subprocess.Popen(["start", "whatsapp://"], shell=True)
            time.sleep(4)

    # ── Fluxo principal ───────────────────────────────────────────────────────

    def _buscar_e_selecionar_contato(self, nome_contato):
        """
        Usa pyperclip para colar o nome completo com acentos no campo de busca.
        """
        print(f"🔍 Buscando contato: {nome_contato}")

        # Clica no campo de busca
        self._clicar(COORD_CAMPO_BUSCA[0], COORD_CAMPO_BUSCA[1], "campo de busca")
        time.sleep(0.3)

        # Limpa o campo
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.2)
        pyautogui.press("delete")
        time.sleep(0.2)

        # Cola o nome via clipboard — preserva acentos
        pyperclip.copy(nome_contato)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(2)  # aguarda resultados aparecerem

        # Clica no primeiro resultado da lista
        self._clicar(COORD_CONTATO[0], COORD_CONTATO[1], "contato na lista")
        time.sleep(1.5)

    def _fazer_ligacao_voz(self):
        """Clica em Ligar → dropdown aparece → clica em Voz."""
        self._clicar(COORD_BOTAO_LIGAR[0], COORD_BOTAO_LIGAR[1], "botão Ligar")
        time.sleep(1.2)
        self._clicar(COORD_BOTAO_VOZ[0], COORD_BOTAO_VOZ[1], "opção Voz")
        print("✅ Ligação de voz iniciada!")

    def _executar_ligacao_contato(self, nome):
        try:
            self._garantir_whatsapp_aberto()

            # Tenta focar 2x para garantir que saiu do minimizado
            self._focar_whatsapp()
            self._focar_whatsapp()

            self._buscar_e_selecionar_contato(nome)
            self._focar_whatsapp()  # re-foca após navegar
            self._fazer_ligacao_voz()

        except Exception as erro:
            print(f"❌ Erro: {erro}")
            self._falar(
                f"Erro ao ligar automaticamente. "
                f"Abra o WhatsApp e ligue para {nome} manualmente."
            )
        finally:
            self._em_andamento = False

    # ── API pública ───────────────────────────────────────────────────────────

    def ligar_contato_emergencia(self):
        if self._em_andamento:
            return
        nome = CONTATO_EMERGENCIA["nome"]
        self._falar(f"Ligando para {nome} pelo WhatsApp agora. Aguarde.")
        self._em_andamento = True
        threading.Thread(
            target=self._executar_ligacao_contato,
            args=(nome,),
            daemon=True
        ).start()

    def ligar_policia(self):
        self._falar(
            "Para ligar para a polícia, disque um nove zero no seu celular agora. "
            "Repito: um nove zero."
        )

    def esta_em_andamento(self):
        return self._em_andamento
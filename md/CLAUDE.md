# OlhAI — Assistente de Visão Assistiva

**Assistente de voz para deficientes visuais com detecção de objetos, OCR em tempo real e emergência automática.**

---

## 📋 O que é OlhAI?

Sistema de IA multimodal que oferece:
- 📷 **Modo Ambiente:** Detecta objetos em tempo real via YOLO + LLM
- 🖥️ **Modo Computador:** Lê conteúdo de tela (YouTube, Spotify, emails) com LLaVA
- 🚨 **Modo Emergência:** Ligação automática pelo WhatsApp com um comando de voz

---

## ⚙️ PRÉ-REQUISITOS OBRIGATÓRIOS

### Sistema
- **OS:** Windows 11
- **Python:** 3.11.9+ com `.venv`
- **Node.js:** v24+ com npm 11+

### Serviços Externos
- **Ollama:** Rodando localmente na porta `11434` com modelos:
  - `llama3.2` (processamento de linguagem natural)
  - `llava:latest` (visão multimodal para telas)
- **Google Cloud (opcional):** Se usar Gemini API no futuro, habilitar faturamento

### Hardware
- **Câmera:** Iriun Webcam (celular via Wi-Fi) ou qualquer câmera USB
- **Microfone:** Integrado ou USB
- **WhatsApp Desktop:** Aberto e logado (modo emergência)

### Configuração
- **`.env`** no diretório `/backend` com:
  ```
  CONTATO_NOME=mãe
  CONTATO_NUMERO=+55119XXXXXXXX
  COORD_LIGAR_X=1318
  COORD_LIGAR_Y=53
  COORD_VOZ_X=1155
  COORD_VOZ_Y=144
  ```

---

## 🚀 COMO RODAR

### Terminal 1 — Backend
```bash
cd backend
python server.py
```
**Esperado:** Servidor Flask rodando em `http://localhost:5000`

### Terminal 2 — Frontend
```bash
cd frontend
npm run dev
```
**Esperado:** Vite dev server rodando em `http://localhost:5173`

### Acessar
```
http://localhost:5173
```

---

## 📁 ESTRUTURA DE ARQUIVOS

```
amd hackaton/
├── backend/
│   ├── server.py                 # Flask API principal
│   ├── config.py                 # Configurações e prompts (carrega .env)
│   ├── detector.py               # YOLO para detecção de objetos
│   ├── describer.py              # LLM para descrição em português
│   ├── audio.py                  # TTS e reprodução via pygame
│   ├── voice_command.py           # Reconhecimento de voz e processamento
│   ├── emergency.py              # Automação WhatsApp para emergência
│   ├── .env                      # Variáveis de ambiente (NÃO commitar)
│   ├── .env.example              # Template para .env (commitá-lo)
│   └── yolov8m.pt               # Modelo YOLO pré-treinado
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Interface React principal
│   │   ├── App.css               # Estilos (dark mode moderno)
│   │   └── main.jsx              # Entry point
│   ├── package.json              # Dependências npm
│   └── vite.config.js            # Configuração Vite
│
├── requirements.txt              # Dependências Python
├── TESTE_MANUAL.md              # Checklist de testes pré-commit
├── .gitignore                    # Arquivos ignored pelo Git
└── CLAUDE.md                     # Este arquivo
```

---

## 🔑 VARIÁVEIS DE AMBIENTE

| Variável | Descrição | Exemplo |
|----------|-----------|---------|
| `CONTATO_NOME` | Nome do contato de emergência | `mãe` |
| `CONTATO_NUMERO` | Número WhatsApp com código país | `+55119XXXXXXXX` |
| `COORD_LIGAR_X` | Posição X do botão "Ligar" | `1318` |
| `COORD_LIGAR_Y` | Posição Y do botão "Ligar" | `53` |
| `COORD_VOZ_X` | Posição X da opção "Voz" | `1155` |
| `COORD_VOZ_Y` | Posição Y da opção "Voz" | `144` |

**⚠️ NUNCA commitar `.env` com valores reais** — Use `.env.example` como template

---

## 🏛️ ARQUITETURA

### Backend (Python + Flask)
```
[Câmera/Tela] 
    ↓
[YOLO Detector] → Objetos em português
    ↓
[Descritor LLM] → Texto em português natural
    ↓
[Audio Manager] → MP3 via Edge-TTS → Reprodução Pygame
    ↓
[Flask API] → Frontend recebe via HTTP
    ↓
[Voice Listener] → Reconhecimento de voz Google Cloud
    ↓
[Emergency Handler] → Automação WhatsApp Desktop (PyAutoGUI)
```

### Frontend (React + Vite)
```
[Stream ao vivo] [Câmera MJPEG]
    ↓
[Interface] → Modo, Status, Cards
    ↓
[Polling 1s] → /status, /dados
    ↓
[Estado React] → Descrição, Objetos, Emergência
```

---

## 🔐 SEGURANÇA IMPLEMENTADA

✅ **Dados Sensíveis em `.env`**
- Número de WhatsApp não está hardcoded
- Coordenadas do mouse não expõem localização real da máquina

✅ **CORS Restringido**
- Apenas `localhost:5173` pode acessar API
- Previne requisições de origins desconhecidas

✅ **Não expõe logs sensíveis**
- Sem senhas em console
- Sem dados pessoais em print()

✅ **Python-dotenv carregado** com fallbacks seguros

---

## ⚠️ RISCOS CONHECIDOS PARA PRODUÇÃO (AMD Cloud — abril)

### 🔴 RISCO CRÍTICO: Resolução de Tela Hardcoded
**Problema:** Coordenadas do WhatsApp estão calibradas para 1456×816
**Impacto:** Em diferentes resoluções (Azure, VM), automação falha
**Solução:** Implementar detecção automática de resolução ou permitir calibração por usuário

### 🟡 RISCO MÉDIO: Modelo YOLO Fixo
**Problema:** Usando yolov8m.pt (~50MB) — pesado para cloud
**Impacto:** Deploy lento, espaço em disco crítico
**Solução:** Usar yolov8n.pt (5MB) ou quantização para produção

### 🟡 RISCO MÉDIO: Cloud Expenses (Ollama)
**Problema:** Se migrar para API remota (Gemini, Azure AI), custo por requisição
**Impacto:** 1000 requisições = estimado R$ 2-5/mês em APIs pagas
**Solução:** Manter Ollama local ou usar tier gratuito (Gemini 429 issue no seu memory)

### 🟠 RISCO MENOR: Thread Safety
**Problema:** Lock de thread está implementado mas não testado em carga alta
**Impacto:** Race condition rara (pouco provável)
**Solução:** Testar com >1000 requisições simultâneas antes de produção

---

## 🎯 MELHORIA PRIORITÁRIA (antes de 5 de abril)

### ⭐ #1: DETECTOR DE RESOLUÇÃO DINÂMICO (URGENTE)

**Por quê:** Sua emergência falha em VM/Cloud com outra resolução

**O que fazer:**
```python
# Em emergency.py
def _escalar(self, x, y):
    """Detecta resolução atual e adapta coordenadas"""
    larg_atual, alt_atual = pyautogui.size()
    x_escalado = int(x * larg_atual / BASE_W)
    y_escalado = int(y * alt_atual / BASE_H)
    return x_escalado, y_escalado
```

**Status:** ✅ JÁ IMPLEMENTADO! Veja `emergency.py` linha ~55

**Próximo passo:** Testar em resoluções diferentes:
- 1920×1080 (desktop comum)
- 1280×720 (tablet)
- 2560×1440 (4K)

---

## 📚 REGRAS PARA AGENTES

### ✅ SEMPRE FAZER
- Verificar se `.env` existe antes de rodar backend
- Adicionar imports e remover não-usados automaticamente
- Testar em `localhost` antes de sugerir produção
- Comentar código em português

### ❌ NUNCA FAZER
- Criar arquivos sem necessidade
- Adicionar dependências não declaradas em `requirements.txt`
- Commitar `.env` com valores reais
- Deixar `print()` de debug em produção
- Modificar coordenadas hardcoded sem avisar

---

## 🧪 TESTE MANUAL OBRIGATÓRIO

Antes de fazer qualquer push, execute **TESTE_MANUAL.md** completo:
```bash
python server.py          # Terminal 1
npm run dev              # Terminal 2
# Abrir http://localhost:5173 em browser
```

✅ **Checklist:** Modo Ambiente → Modo Computador → Emergência

---

## 📊 MÉTRICAS DO PROJETO

| Métrica | Valor |
|---------|-------|
| **Linhas de Python** | ~800 |
| **Linhas de React** | ~300 |
| **Linhas de CSS** | ~500 |
| **Dependências Python** | 15 |
| **Dependências NPM** | 4 |
| **Frame rate (Target)** | 30–60 FPS |
| **Latência de Voz→Ação** | <2 segundos |

---

## 🎓 STACK TECNOLÓGICO

- **Backend:** Python 3.11 + Flask
- **Frontend:** React 18 + Vite + CSS3
- **IA:** YOLO v8 + Ollama (llama3.2, llava)
- **Áudio:** Edge-TTS + Pygame
- **Voz:** Google Cloud Speech Recognition
- **Automação:** PyAutoGUI + Pyperclip

---

## 📞 SUPORTE

**Erro:** Câmera não funciona  
→ Verificar Iriun ativo, testar `cv2.VideoCapture(0)` direto

**Erro:** "Não entendi o comando"  
→ Falar mais lentamente, evitar sotaque forte

**Erro:** Ollama timeout  
→ Reiniciar Ollama: `ollama serve` em novo terminal

**Erro:** WhatsApp não abre  
→ Confirmar WhatsApp Desktop instalado (não versão web)

**Erro:** Modo Computador retorna caracteres estranhos `␦` ou não gera áudio  
→ Modelo LLaVA não está disponível. Solução:
```bash
ollama pull llava:latest
ollama pull llama3.2
```
→ Aguarde download (~5GB para LLaVA)
→ Verifique: `ollama list` deve mostrar `llava` e `llama3.2`

---

**Última atualização:** 30 de março de 2026  
**Autor:** Eduardo B Silva  
**GitHub:** https://github.com/Devduhub/olhai

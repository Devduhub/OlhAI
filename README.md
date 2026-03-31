# 👁️ OlhAI - Assistente de Visão Computacional com IA

> Um sistema inteligente de visão assistiva que combina **detecção de objetos com IA**, **reconhecimento de voz** e **desenho assistido por inteligência artificial**.

![Status](https://img.shields.io/badge/status-ativo-brightgreen) ![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![React](https://img.shields.io/badge/react-18%2B-61dafb) ![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎯 O Que é OlhAI?

OlhAI é uma aplicação **full-stack** que funciona como um assistente visual inteligente com três modos principais:

| Modo | Descrição | Atalho de Voz |
|------|-----------|--------------|
| **📷 Ambiente** | Detecta e descreve objetos em tempo real | "modo ambiente" |
| **🖥️ Computador** | Analisa capturas de tela | "modo computador" | ATUALIZAÇÃO EM BREVE !!!!
| **🎨 Desenho** | Cria desenhos SVG via comando de voz | "modo desenho" |

---

## 🚀 Funcionalidades Principais

### 🔍 Detecção de Objetos
- YOLOv8 em tempo real
- Identificação de 80+ classes de objetos
- Análise contínua com FPS otimizado

### 🎤 Interface por Voz
- Reconhecimento de fala contínuo (Google Cloud Speech-to-Text)
- Síntese de voz em português brasileiro
- Compreensão de contexto e intenção
- **Sistema de emergência** (reconhecimento automático de palavras-chave)

### 🤖 Análise com IA
- Modelo local **Ollama** (sem custos)
- Descrições contextuais de ambientes
- Leitura de tela com OCR
- Geração de desenhos via linguagem natural

### 🎨 Modo de Desenho
- Conversão de comando de voz → SVG
- Suporte para: círculos, linhas, retângulos, polígonos, caminhos, texto
- Animações suaves de renderização
- Biblioteca de desenhos pré-configurados (gato, coração, mandala, etc)

### 🚨 Sistema de Emergência
- Detecção automática de palavras-chave ("emergência", "socorro", "polícia")
- Ligação rápida para contato de emergência
- Pausa automática de análise durante emergência

---

## 📋 Pré-requisitos

### Ambientes Suportados
- **SO**: Windows, macOS, Linux
- **Python**: 3.9 ou superior
- **Node.js**: 16 ou superior
- **Camera ou Tela**: Para captura de vídeo
- **Microfone**: Para reconhecimento de voz

### Modelos e APIs Necessários

1. **YOLOv8** (já incluído)
   - Arquivo: `backend/yolov8m.pt` 
   - **Você precisará baixar manualmente** (veja seção de Setup)

2. **Ollama** (IA local)
   - Download: https://ollama.ai
   - Modelo: `llama3.2` (automático na primeira execução)

3. **Google Cloud API** (opcional, só para reconhecimento de voz)
   - Chave JSON salva em `backend/.env`
   - Veja instruções na seção de Configuração

---

## 🛠️ Setup & Instalação

### 1. Clone o Repositório
```bash
git clone https://github.com/seu-usuario/olhai.git
cd olhai
```

### 2. Setup do Backend

```bash
# Criar ambiente virtual
python -m venv .venv

# Ativar ambiente
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Baixar Modelos

#### YOLOv8 (Detecção de Objetos)
```bash
# O modelo será baixado automaticamente na primeira execução
# Ou baixe manualmente:
python -c "from ultralytics import YOLO; YOLO('yolov8m.pt')"
```

#### Ollama (IA Local)
1. Baixe em: https://ollama.ai
2. Execute: `ollama pull llama3.2`
3. (Primeira execução pode levar 3-5 minutos)

### 4. Variáveis de Ambiente

Copie o arquivo de exemplo:
```bash
cp backend/.env.example backend/.env
```

Edite `backend/.env` com seus dados:
```env
# Dados do contato de emergência
CONTATO_NOME=seu_contato
CONTATO_NUMERO=+55119XXXXXXXX

# Google Cloud Speech (opcional)
GOOGLE_APPLICATION_CREDENTIALS=seu_arquivo.json
```

### 5. Setup do Frontend

```bash
cd frontend
npm install
```

---

## ▶️ Como Executar

### Terminal 1 - Backend
```bash
cd backend
python server.py
```

**Esperado:**
```
Iniciando OlhAI...
✓ YOLO carregado
✓ Câmera aberta (ID: 0)
✓ Ollama conectado
✓ Servidor Flask rodando em http://0.0.0.0:5000
```

### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

**Esperado:**
```
VITE v4.x.x ready in 100ms

➜  Local:   http://localhost:5173/
```

### Abra o navegador
```
http://localhost:5173
```

---

## 🎙️ Comandos de Voz Suportados

### Mudar Modo
- "modo ambiente"
- "modo computador"
- "modo desenho"

### Modo Ambiente/Computador
- "o que você vê?"
- "descreva isso"
- "repita"

### Modo Desenho
- "desenha um gato"
- "cria uma mandala"
- "gera um coração"
- "padrão geométrico"

### Emergência (Qualquer modo)
- "emergência!" ou "socorro!"
- "preciso de ajuda"
- "chama a polícia"

---

## 📁 Estrutura do Projeto

```
olhai/
├── backend/
│   ├── server.py              # Servidor Flask principal
│   ├── config.py              # Configurações centralizadas
│   ├── detector.py            # YOLOv8 + captura de vídeo
│   ├── describer.py           # Análise com Ollama
│   ├── voice_command.py       # Reconhecimento de voz
│   ├── audio.py               # Síntese de fala
│   ├── drawer.py              # Gerador de desenhos SVG
│   ├── emergency.py           # Sistema de emergência
│   ├── requirements.txt        # Dependências Python
│   ├── .env.example            # Exemplo de variáveis
│   └── yolov8m.pt            # Modelo (baixar manualmente)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Componente principal
│   │   ├── DrawingCanvas.jsx  # Renderizador SVG
│   │   ├── App.css            # Estilos
│   │   └── main.jsx           # Entry point
│   ├── package.json           # Dependências Node
│   └── vite.config.js         # Config Vite
│
├── README.md                  # Este arquivo
├── .gitignore                 # Arquivos ignorados
└── requirements.txt           # Todas as dependências

```

---

## 🔧 Configurações Avançadas

### Ajustar Frequência de Análise
Em `backend/config.py`:
```python
INTERVALO_DESCRICAO = 30  # Frames entre análises (30 = análise a cada segundo)
```

### Mudar Modelo de IA
Em `backend/config.py`:
```python
MODELO_LLM = "llama3.2"  # ou "mistral", "neural-chat", etc
```

### Otimizar para CPU Lenta
Em `backend/config.py`:
```python
TAMANHO_FRAME = (640, 360)  # Reduzir de 854x480
TEMPERATURA_LLM = 0.5        # IA menos criativa, mais rápida
```

---

## 🐛 Troubleshooting

### Erro: "Modelo yolov8m.pt não encontrado"
```bash
python -c "from ultralytics import YOLO; YOLO('yolov8m.pt')"
```

### Erro: "Ollama not responding"
1. Verifique se Ollama está rodando: `ollama serve`
2. Teste a conexão: `curl http://localhost:11434/api/tags`

### Erro: "Câmera não funciona"
```python
# Em backend/config.py, mude ID da câmera:
ID_CAMERA = 0  # Tente 0, 1, 2...
```

### Erro: "Microfone não funciona"
```bash
# Instale dependência do áudio
pip install sounddevice
```

---

## 📊 Performance & Requisitos

| Componente | Requisito Mínimo | Recomendado |
|-----------|-----------------|------------|
| **CPU** | Dual-core 2.0 GHz | Quad-core 3.0 GHz |
| **RAM** | 4 GB | 8 GB+ |
| **GPU** | Não necessária | NVIDIA CUDA (opcional) |
| **Armazenamento** | 5 GB | 10 GB |
| **Internet** | Não (tudo local) | Apenas para setup |

**Nota:** Sistema funciona 100% offline após download dos modelos. Sem custos com APIs!

---

## 🔒 Segurança & Privacidade

### ✅ O que é Seguro
- ✓ Todos os modelos rodam **localmente**
- ✓ Nenhum dado enviado para servidor externo
- ✓ Nenhuma telemetria ou rastreamento
- ✓ Variáveis sensíveis em `.env` (nunca commitadas)
- ✓ Código aberto para auditoria

### ⚠️ Considerações
- Certifique-se de ter `backend/.env` no `.gitignore`
- Nunca compartilhe sua chave Google Cloud
- Camera permanece ligada durante operação normal

---

## 🚀 Deploy

### Vercel (Frontend)
```bash
cd frontend
npm run build
vercel deploy
```

### Railway ou Render (Backend)
```bash
# Push para seu repositório
git push origin main

# No painel do Railway/Render:
# - Conectar repositório
# - Set environment variables (copiar .env)
# - Deploy automático
```

---

## 📝 Contribuindo

Quer contribuir? Legal! 🎉

1. Fork o projeto
2. Crie uma branch: `git checkout -b feature/melhoria`
3. Commit suas mudanças: `git commit -m "Add: nova feature"`
4. Push: `git push origin feature/melhoria`
5. Abra um Pull Request

---

## 📚 Tecnologias Utilizadas

### Backend
- **Python 3.9+** — Linguagem principal
- **Flask** — Web framework
- **YOLOv8** — Detecção de objetos
- **Ollama** — LLM local
- **Google Cloud Speech-to-Text** — Reconhecimento de voz
- **OpenCV** — Processamento de vídeo
- **pyttsx3 / azure-cognitiveservices-speech** — Síntese de voz

### Frontend
- **React 18** — UI framework
- **Vite** — Build tool (super rápido)
- **CSS3** — Estilos com animações
- **Fetch API** — Comunicação com backend

---

## 📄 Licença

Este projeto está sob a licença **MIT**. Veja [LICENSE](LICENSE) para detalhes.

---

## 👥 Autor

Desenvolvido por **Eduardo** 
- GitHub: [@Devduhub](https://github.com/Devduhub)
- LinkedIn: [Automatizadu](https://www.linkedin.com/in/automatizadu/)

---

## 🙏 Agradecimentos

- **Comunidade Ollama** pela IA local incrível
- **YOLOv8** pelo modelo de detecção rápido
- **Google Cloud** pelo reconhecimento de voz
- Todos que testaram e deram feedback!

---

## 📞 Suporte

Encontrou um bug? Tem uma sugestão?

1. Abra uma [Issue](https://github.com/Devduhub/olhai/issues)
2. Descreva o problema
3. Inclua seu `backend/config.py` (sem `.env`!)

---

**Última atualização:** 31 de março de 2026  
**Versão:** 1.0.0 — Release Público

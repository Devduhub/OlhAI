# OlhAI - Configurações gerais do sistema

import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

# ===== CONFIGURAÇÕES DO YOLO =====
CAMINHO_MODELO_YOLO = "yolov8m.pt"
TAMANHO_FRAME = (854, 480)

# ===== CONFIGURAÇÕES DE VOZ E ÁUDIO =====
VOZ_SISTEMA = "pt-BR-FranciscaNeural"
ARQUIVO_VOZ_PADRAO = "voz_sistema.mp3"
INTERVALO_DESCRICAO = 30  # Reduzido de 90 para 30 frames = análise 3x mais frequente
QUANTIDADE_ARQUIVOS_AUDIO = 3

# ===== CÂMERA =====
ID_CAMERA = 0

# ===== MODOS DE OPERAÇÃO =====
MODOS_DISPONIVEIS = ["ambiente", "computador", "desenho"]
MODO_PADRAO = "ambiente"

# ===== LLM =====
MODELO_LLM = "llama3.2"
TEMPERATURA_LLM = 0.7
# OTIMIZAÇÕES APLICADAS:
# - Screenshot reduzido para 960px (vs 1280px)
# - JPEG qualidade 70 (vs 85)
# - Timeout Ollama: 10s (vs 30s)
# - Análise a cada 30 frames (vs 90 frames)
# = Resposta 2-3x MAIS RÁPIDA!

# ===== SERVIDOR =====
HOST_SERVIDOR = "0.0.0.0"
PORTA_SERVIDOR = 5000
MODO_DEBUG = False
THREADED = True

# ===== EMERGÊNCIA =====
CONTATO_EMERGENCIA = {
    "nome": os.getenv("CONTATO_NOME", "Contato"),
    "numero": os.getenv("CONTATO_NUMERO", "")
}
NUMERO_POLICIA = "190"
NUMERO_SAMU = "192"
NUMERO_BOMBEIROS = "193"

# ===== TRADUÇÃO DE OBJETOS =====
TRADUCAO_OBJETOS = {
    "person": "pessoa",
    "bed": "cama",
    "chair": "cadeira",
    "couch": "sofá",
    "bottle": "garrafa",
    "laptop": "notebook",
    "cell phone": "celular",
    "tv": "televisão",
    "dining table": "mesa",
    "desk": "mesa",
    "book": "livro",
    "cup": "xícara",
    "keyboard": "teclado",
    "mouse": "mouse",
    "monitor": "monitor",
    "door": "porta",
    "window": "janela",
    "car": "carro",
    "bus": "ônibus",
    "truck": "caminhão",
    "motorcycle": "moto",
    "bicycle": "bicicleta",
    "dog": "cachorro",
    "cat": "gato",
    "backpack": "mochila",
    "handbag": "bolsa",
    "suitcase": "mala",
    "clock": "relógio",
    "remote": "controle remoto",
    "scissors": "tesoura",
    "toothbrush": "escova de dentes",
    "umbrella": "guarda-chuva",
    "tie": "gravata",
    "shoes": "sapato",
    "knife": "faca",
    "fork": "garfo",
    "spoon": "colher",
    "bowl": "tigela",
    "banana": "banana",
    "apple": "maçã",
    "orange": "laranja",
    "pizza": "pizza",
    "cake": "bolo",
    "refrigerator": "geladeira",
    "oven": "fogão",
    "sink": "pia",
    "toilet": "vaso sanitário",
    "potted plant": "planta",
    "vase": "vaso",
    "fire hydrant": "hidrante",
    "stop sign": "placa de pare",
    "bench": "banco",
    "traffic light": "semáforo",
}

# ===== PROMPTS =====
PROMPT_DESCRICAO_AMBIENTE = """Você é o OlhAI, assistente de voz para deficientes visuais.

Lista exata de objetos detectados pela câmera: {lista_objetos}
Pessoas detectadas: {qtd_pessoas}

Sua tarefa: dizer em voz alta apenas o que foi detectado acima. Nada mais.

Regras OBRIGATÓRIAS:
- Use NO MÁXIMO 1 frase curta
- Mencione apenas os objetos da lista acima — NUNCA invente ou suponha outros
- NÃO descreva distâncias, cores, tamanhos ou detalhes que não estão na lista
- NÃO use palavras como "simples", "confortável", "agradável" ou qualquer adjetivo de ambiente
- NÃO invente contexto — você só sabe o que está na lista
- Fale em português natural, como se avisasse alguém rapidamente o que tem na frente

Exemplos corretos:
- "Há uma pessoa, uma cama e um teclado à vista."
- "Detectei uma pessoa e uma cadeira."
- "Vejo uma cama, uma garrafa e um notebook."

Exemplos PROIBIDOS:
- "Estamos em um quarto confortável..." (inventou contexto)
- "À esquerda há uma pessoa a 2 metros..." (inventou distância)
- "O ambiente parece ser um escritório..." (suposição)
"""

PROMPT_DESCRICAO_TELA = """Você é o OlhAI, assistente de acessibilidade para deficientes visuais brasileiros.

Texto extraído da tela:
{texto_tela}

Responda DIRETAMENTE sem introduções, sem "entendi as regras", sem explicações.

Se for YOUTUBE:
- Liste os vídeos no formato exato: "Vídeo 1, canal: nome do canal, título: título do vídeo. Vídeo 2, canal: nome do canal, título: título do vídeo."
- Máximo 3 vídeos
- Ignore botões, menus, categorias, visualizações
- No final diga apenas: "Qual vídeo você quer assistir?"

Se for SPOTIFY ou MÚSICA:
- Diga: "Tocando agora: nome da música, de artista."
- Liste até 2 sugeridas no mesmo formato
- No final: "Quer ouvir alguma?"

Se for EMAIL ou MENSAGENS:
- Diga: "Mensagem 1, de remetente: assunto. Mensagem 2..."
- Máximo 3 mensagens
- No final: "Qual quer abrir?"

Se for outro app:
- Diga o nome do app e o conteúdo principal em 1 frase
- No final: "Como posso ajudar?"

NUNCA diga frases como "entendi", "vou identificar", "aqui estão", "com prazer".
NUNCA use asteriscos, listas com traço ou formatação.
Vá direto ao conteúdo.
"""

# ===== MENSAGENS DO SISTEMA =====
MENSAGENS = {
    "iniciando": "Iniciando sistema OlhAI...",
    "modelo_carregado": "Modelo de visão carregado com sucesso!",
    "modo_ambiente_ativado": "Modo ambiente ativado. Descrevendo o que está ao seu redor.",
    "modo_computador_ativado": "Modo computador ativado. Vou descrever o que está na tela.",
    "reconhecimento_ativo": "Reconhecimento de voz ativo.",
    "servidor_iniciando": "Iniciando servidor OlhAI...",
    "emergencia_pergunta": "Você disse emergência. Deseja ligar para a polícia ou para a {nome}?",
    "ligando_policia": "Ligando para a polícia agora.",
    "ligando_contato": "Ligando para a {nome} agora.",
    "emergencia_cancelada": "Chamada de emergência cancelada.",
    "comando_nao_entendido": "Não entendi o comando. Diga modo ambiente, modo computador ou ligar emergência.",
}
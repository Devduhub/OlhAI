# OlhAI — Teste Manual Pré-Commit

**Data:** 30 de março de 2026  
**Testador:** Eduardo  
**Versão:** 1.0  
**Resolução:** 1456x816

---

## ✅ PRÉ-REQUISITOS (antes de começar)

- [ ] Ollama rodando na porta 11434 com modelo `llama3.2`
- [ ] Câmera Iriun conectada e transmitindo via Wi-Fi
- [ ] WhatsApp Desktop aberto e logado
- [ ] Backend: `python server.py` rodando na porta 5000
- [ ] Frontend: `npm run dev` rodando na porta 5173
- [ ] `.env` configurado com CONTATO_NOME=mãe e CONTATO_NUMERO correto
- [ ] Microfone testado e funcionando (SpeechRecognition)

---

## 🌍 MODO AMBIENTE (Câmera do Mundo Real)

### 1. Inicialização da Câmera
- [ ] Acessar http://localhost:5173 → interface carrega
- [ ] Stream de câmera Iriun aparece no box esquerdo
- [ ] Badge "AO VIVO" e "AMBIENTE" aparecem no overlay
- [ ] Status de conexão mostra "Sistema ativo" (verde)

### 2. Detecção de Objetos (YOLO)
- [ ] Apontar câmera para objetos conhecidos (cadeira, pessoa, tela, garrafa)
- [ ] Tags aparecem na seção "Objetos detectados"
- [ ] Objetos estão em PORTUGUÊS (ex: "cadeira", não "chair")
- [ ] Contador de objetos atualiza corretamente

### 3. Descrição Automática (LLM Ollama)
- [ ] Sistema aguarda ~90 frames antes de gerar descrição
- [ ] Spinner "Analisando..." aparece durante processamento
- [ ] Descrição em português aparece no card "Descrição da IA"
- [ ] Descrição NÃO tem asteriscos `*` ou `#` ou markdown
- [ ] Descrição é uma FRASE ÚNICA (máximo 1 linha)

### 4. Áudio Automático (TTS + Edge-TTS)
- [ ] Áudio toca automaticamente após descrição
- [ ] VOZ é em português brasileiro (clara, neutra)
- [ ] Pode ouvir sem travamentos ou delays

---

## 🖥️ MODO COMPUTADOR (Leitura de Tela)

### 1. Ativar Modo Computador (Voz)
- [ ] Falar: "modo computador"
- [ ] Badge na interface muda para "🖥️ COMPUTADOR" (verde claro)
- [ ] Áudio confirma: "Modo computador ativado..."

### 2. OCR + Descrição de Tela (LLaVA)
- [ ] Abrir aplicativo com conteúdo (ex: YouTube, Spotify, Bloco de Notas)
- [ ] Sistema captura tela a cada 90 frames
- [ ] Descrição aparece: **YouTube** → lista vídeos em formato exato
- [ ] **Spotify** → fala música tocando e sugestões
- [ ] **Bloco de Notas** → lê texto ou descreve conteúdo
- [ ] SEM asteriscos ou formatação markdown

### 3. Testar com Telas Diferentes
- [ ] YouTube: "Qual vídeo você quer assistir?" ✓
- [ ] Spotify: "Quer ouvir alguma?" ✓
- [ ] Gmail/Mensagens: "Qual quer abrir?" ✓
- [ ] Outros apps: descrição genérica correta ✓

### 4. Voltar para Modo Ambiente
- [ ] Falar: "modo ambiente"
- [ ] Badge volta para "📷 AMBIENTE" (azul claro)
- [ ] Stream volta a mostrar câmera Iriun

---

## 🚨 MODO EMERGÊNCIA

### 1. Ativar Emergência (Voz)
- [ ] Falar: "emergência" ou "socorro" ou "ajuda urgente"
- [ ] Alerta pulsante vermelho aparece no topo
- [ ] Card de emergência PULSA em vermelho (animação contínua)
- [ ] Áudio pergunta: "Você disse emergência. Deseja ligar para a polícia ou para mãe?"

### 2. Escolher Contato (Confirmação por Voz)
- [ ] Falar: "mãe"
- [ ] Sistema confirma: "Ligando para mãe pelo WhatsApp agora. Aguarde."
- [ ] WhatsApp Desktop vem para frente
- [ ] Sistema busca contato "mãe" no campo de busca

### 3. Fluxo de Ligação Automático
- [ ] WhatsApp carrega e mostra chat de "mãe"
- [ ] Mouse se move para botão "Ligar" (canto superior)
- [ ] Clica em "Ligar"
- [ ] Dropdown aparece com opção "Voz"
- [ ] Clica em "Voz"
- [ ] **Aparece "Ligação de voz" — confirmando que ligação foi iniciada** ✓

### 4. Cancelar Emergência
- [ ] Com alerta pulsante ainda ativo, falar: "cancelar"
- [ ] Áudio confirma: "Emergência cancelada."
- [ ] Alerta desaparece
- [ ] Sistema volta para modo normal

### 5. Opção de Ligar para Polícia
- [ ] Ativar emergência novo
- [ ] Falar: "polícia" ou "190"
- [ ] Áudio instrui: "Disque um nove zero no seu celular agora. Repito: um nove zero."
- [ ] Sistema não abre WhatsApp (correto para polícia)

---

## ⚠️ EDGE CASES (Testar cada um)

### O que acontece se Ollama não estiver rodando?
- [ ] Sistema não trava
- [ ] Mensagem de erro aparece em console
- [ ] Interface continua responsiva
- [ ] Status continua mostrando "Sistema ativo"

### O que acontece se câmera Iriun desconectar?
- [ ] Stream para
- [ ] Pode reativar reconexão sem restart
- [ ] Interface não trava

### O que acontece se WhatsApp Desktop não está aberto?
- [ ] Sistema tenta abrir automaticamente via `whatsapp://`
- [ ] Aguarda 4 segundos
- [ ] Tenta conexão novamente

### O que acontece se microfone não reconhece comando?
- [ ] Sistema silenciosamente ignore (sem erro)
- [ ] Continua aguardando próximo comando
- [ ] Não travamento

### O que acontece se LLM demora >10 segundos?
- [ ] Frontend mantém spinner "Analisando..."
- [ ] Interface continua responsiva
- [ ] Não há timeout abruptu

### O que acontece se falar algo que não é comando?
- [ ] Sistema ignora silenciosamente
- [ ] Continua ouvindo próximo comando

---

## 🎯 FLUXO COMPLETO (Teste End-to-End)

1. **Iniciar:** Ambiente ligando, câmera transmitindo
2. **Descrever:** Espera áudio da IA descrevendo ambiente
3. **Computador:** Muda para modo computador, captura tela
4. **YouTube:** Abre YouTube, sistema lê e nomeia vídeos
5. **Emergência:** Volta a ambiente, dispara emergência, liga para mãe
6. **Cancelar:** Cancela durante confirmação
7. **Normal:** Volta ao modo ambiente sem erros

---

## 📋 TEMPLATE DE RESULTADO

```
TESTE RESULTADO: ✅ PASSOU / ❌ FALHOU / ⚠️ PARCIAL

Observação: [se houver algo suspeito]
```

---

## ✔️ CHECKLIST FINAL

- [ ] Todos os pré-requisitos foram verificados
- [ ] Modo Ambiente funciona 100%
- [ ] Modo Computador funciona 100%
- [ ] Emergência funciona 100%
- [ ] Nenhum edge case trou o sistema
- [ ] Fluxo completo funcionou sem erros
- [ ] Pronto para upload ao GitHub ✓

---

**Assinado:** ________________________  
**Data:** ________________________  
**OK para Commit:** ✅ SIM / ❌ NÃO

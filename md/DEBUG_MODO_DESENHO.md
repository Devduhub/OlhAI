# 🐛 Debug - Modo Desenho

## O que foi corrigido:

### ✅ Problema 1: Análise contínua em modo desenho
**ANTES:** Sistema descrzia o ambiente mesmo em modo desenho  
**AGORA:** Verifica `if modo == "desenho": return` e para a análise

### ✅ Problema 2: Comandos de desenho não eram reconhecidos
**ANTES:** Ordem de condições errada em `_processar_comando()`  
**AGORA:** 
1. Primeiro verifica mudança de MODO
2. Depois verifica comandos específicos do MODO
3. APÓS confirmar que está em modo desenho, processa desenho

---

## 🔍 Como Testar e Debugar

### Passo 1: Reiniciar o backend
```bash
cd backend
python server.py
```

**Esperado no console:**
```
✓ Sistema iniciado
✓ Ouvidor iniciado
🎙️ Reconhecimento de voz ativo.
* Running on http://localhost:5000
```

### Passo 2: Abrir frontend em novo navegador
```
http://localhost:5173
```

### Passo 3: Testar sequência completa

#### 🎤 FALE: "modo desenho"
**Esperado no console:**
```
🎤 [RECONHECIDO] 'modo desenho'
   Modo atual: ambiente
🎤 Comando: 'modo desenho'
   Resultado do processamento: desenho
✓ Modo → desenho
Modo desenho ativado. Fale um comando para desenhar.
```

**No navegador:** Badge muda para "🎨 Desenho" (rosa)

---

#### 🎤 FALE: "desenha um gato"
**Esperado no console:**
```
🎤 [RECONHECIDO] 'desenha um gato'
   Modo atual: desenho
🎤 Comando: 'desenha um gato'
   ✅ Comando de desenho detectado em modo desenho
   Resultado do processamento: desenho:desenha um gato
🎨 [VOZ] Chamando callback com comando: 'desenha um gato'
🎨 [CALLBACK] Processando comando: 'desenha um gato'
   Título: Gato Geométrico
   Formas: 12
✅ [CALLBACK] Desenho gerado com sucesso!
Desenhando: Gato Geométrico
```

**No navegador:** SVG animado aparece com gato desenhado

---

## ⚠️ Se Algo Não Funcionar

### Cenário 1: Fala "desenha um gato" mas nada aparece
**Causas possíveis:**

#### A) Modo não mudou para "desenho"
```
Checar console:
  ❌ Se não ver "Modo atual: desenho" 
  → Fale CLARO "MODO DESENHO"
  → Aguarde 2 segundos
  → Veja se badge muda no navegador
```

#### B) Comando não foi reconhecido
```
Checar console:
  ❌ Se ver "Resultado do processamento: None"
  → Fale devagar: "DE-SEN-HA UM GA-TO"
  → Evite sotaque muito forte
  → Tente "gera um desenho" ou "cria uma mandala"
```

#### C) Callback não foi chamado
```
Checar console:
  ❌ Se NÃO ver "🎨 [VOZ] Chamando callback"
  → Pode ser que `callback_comando` não foi inicializado
  → Reinicie backend: python server.py
```

#### D) Ollama está lento
```
Checar console:
  ✓ Se ver "🎨 [CALLBACK] Processando..."
  → Sistema está funcionando, mas demorando
  → Aguarde 10-15 segundos (Ollama aquecendo modelo)
  → Se passar de 30 seg, reinicie Ollama: ollama serve
```

---

### Cenário 2: Modo desenho ativo mas sistema continua falando
**Solução:** Backend não foi reiniciado com fix  
```bash
# Parar backend (Ctrl+C)
# Reiniciar:
python server.py
```

---

## 🔧 Logs Importantes

Procure por estas mensagens no console:

| Log | Significa | Ação |
|-----|-----------|------|
| `🎤 [RECONHECIDO] '...'` | Voz foi capturada | OK |
| `   Modo atual: desenho` | Sistema em modo certo | OK |
| `✅ Comando de desenho detectado` | Reconheceu padrão | OK |
| `🎨 [VOZ] Chamando callback` | Enviou para backend | OK |
| `🎨 [CALLBACK] Processando` | Backend recebeu | OK |
| `✅ [CALLBACK] Desenho gerado` | SVG criado com sucesso | ✅ FUNCIONA |
| `❌ [VOZ] callback_comando não foi` | Precisa reiniciar | ❌ ERRO |
| `❌ [CALLBACK] Erro ao gerar` | Ollama falhou | ⚠️ LENTO |

---

## 🚀 Comandos para Testar

Após dizer "modo desenho", teste estes:

```
✅ "desenha um gato"
✅ "desenha um rosto"
✅ "gera uma árvore"
✅ "cria uma mandala"
✅ "padrão geométrico"
✅ "desenha um coração"
✅ "gera um triangulo"
```

---

## 📊 Pipeline Completo (Debug)

```
VOCÊ FALA
    ↓
🎤 Google Cloud Speech Recognition
    ↓
🎤 [VOZ] voice_command.py._ouvir_e_processar()
    └─ Imprime: "🎤 [RECONHECIDO]"
    ↓
🎤 _processar_comando()
    └─ Imprime: "🎤 Comando: '...'"
    └─ Verifica se modo é "desenho"
    └─ Imprime: "✅ Comando de desenho detectado"
    ↓
🎨 Retorna: "desenho:desenha um gato"
    ↓
🎨 callback_processar_desenho() é chamado
    └─ Imprime: "🎨 [VOZ] Chamando callback"
    ↓
🎨 server.py callback_processar_desenho()
    └─ Imprime: "🎨 [CALLBACK] Processando"
    ↓
🎨 GeradorDesenhos.gerar_desenho()
    └─ Chama Ollama llama3.2
    └─ Imprime: "✅ Desenho gerado"
    ↓
📡 Frontend pooling /desenho/status a cada 1 segundo
    └─ Pega JSON com instrucções
    ↓
🖼️ React DrawingCanvas.jsx renderiza
    └─ SVG com animação suave
    ↓
✅ SUCESSO - Desenho na tela!
```

---

## 💡 Dicas

1. **Abrir console do navegador** (F12) → Tab "Console"
   - Vira mais fácil ver erros de rede
   - Verificar se `/desenho/status` está retornando dados

2.  **Ver logs do backend em tempo real**
   - Deixar terminal aberto lado a lado
   - Tipo um "radar" do que está acontecendo

3. **Ollama pode estar demorar**
   - Primeira vez pode levar 30 segundos
   - Sistema está buscando e carregando modelo
   - Normal!

---

**Commit:** 1c98dd0  
**Status:** 🟢 Sistema corrigido e pronto para teste final

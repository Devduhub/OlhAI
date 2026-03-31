import { useState, useEffect, useRef } from "react"
import "./App.css"
import { DrawingCanvas } from "./DrawingCanvas"

export default function App() {
  const [objetos, setObjetos] = useState([])
  const [descricao, setDescricao] = useState("Iniciando sistema...")
  const [conectado, setConectado] = useState(false)
  const [modo, setModo] = useState("ambiente")
  const [estadoVoz, setEstadoVoz] = useState("normal")
  const [processando, setProcessando] = useState(false)
  const [animando, setAnimando] = useState(false)
  const [desenho, setDesenho] = useState(null)
  const [estaDesenhando, setEstaDesenhando] = useState(false)
  const descricaoRef = useRef("")
  const desenhoRef = useRef(null)  // 👈 Guardar referência ao desenho anterior

  useEffect(() => {
    const buscarDados = async () => {
      try {
        // 👇 Em modo desenho, SÓ buscar status do desenho (não descrever ou detectar)
        const modoAtual = modo
        const promises = [
          modoAtual !== "desenho" ? fetch("http://localhost:5000/dados") : null,
          modoAtual !== "desenho" ? fetch("http://localhost:5000/status") : null,
          fetch("http://localhost:5000/desenho/status")
        ].filter(Boolean)

        const respostas = await Promise.all(promises)
        let dados = { objetos_detectados: [], descricao_ambiente: "" }
        let status = { estado_voz: "normal", fila_audio: 0 }
        
        // Parse responses (order: dados, status, desenho)
        let idxResDesenho = respostas.length - 1
        let idxResStatus = null
        let idxResDados = null
        
        if (modoAtual !== "desenho") {
          idxResDados = 0
          idxResStatus = 1
          dados = await respostas[0].json()
          status = await respostas[1].json()
        }
        
        const statusDesenho = await respostas[idxResDesenho].json()

        // Atualizar estado (menos em modo desenho)
        if (modoAtual !== "desenho") {
          setObjetos(dados.objetos_detectados)
          setDescricao(dados.descricao_ambiente)
          descricaoRef.current = dados.descricao_ambiente
        }
        
        setModo(dados.modo_operacao || modoAtual)
        setEstadoVoz(status.estado_voz || "normal")
        setProcessando(status.fila_audio > 0)
        setEstaDesenhando(statusDesenho.processando)
        
        // 👇 SÓ atualizar desenho se REALMENTE mudou (comparar com ref anterior)
        if (statusDesenho.ultimo_desenho && Object.keys(statusDesenho.ultimo_desenho).length > 0) {
          const desenhoJSON = JSON.stringify(statusDesenho.ultimo_desenho)
          if (desenhoRef.current !== desenhoJSON) {
            desenhoRef.current = desenhoJSON
            setDesenho(statusDesenho.ultimo_desenho)
            console.log("✏️ Novo desenho atualizado")
          }
        }

        setConectado(true)

        // Anima a descrição só quando muda
        if (dados.descricao_ambiente !== descricaoRef.current) {
          descricaoRef.current = dados.descricao_ambiente
          setAnimando(true)
          setTimeout(() => {
            setDescricao(dados.descricao_ambiente)
            setAnimando(false)
          }, 300)
        }
      } catch {
        setConectado(false)
      }
    }

    buscarDados()
    const intervalo = setInterval(buscarDados, 1000)
    return () => clearInterval(intervalo)
  }, [])

  const emergenciaAtiva = estadoVoz === "aguardando_emergencia"

  return (
    <div className={`app ${emergenciaAtiva ? "emergencia-ativa" : ""}`}>

      {/* ALERTA DE EMERGÊNCIA */}
      {emergenciaAtiva && (
        <div className="alerta-emergencia">
          <span className="alerta-icone">🚨</span>
          <span>Emergência ativada — diga <strong>polícia</strong> ou o nome do contato</span>
          <span className="alerta-icone">🚨</span>
        </div>
      )}

      <header>
        <div className="logo">
          <div className="logo-icon">
            <span className="olho">👁</span>
          </div>
          <span className="logo-texto">OlhAI</span>
          <span className="logo-sub">visão assistiva</span>
        </div>

        <div className="header-direita">
          {/* Badge do modo atual */}
          <div className={`badge-modo ${modo}`}>
            <span className="badge-dot" />
            {modo === "ambiente" ? "📷 Ambiente" : modo === "computador" ? "🖥️ Computador" : "🎨 Desenho"}
          </div>

          {/* Status de conexão */}
          <div className={`status ${conectado ? "online" : "offline"}`}>
            <span className="status-dot" />
            {conectado ? "Sistema ativo" : "Desconectado"}
          </div>
        </div>
      </header>

      <main>
        {/* CÂMERA OU DESENHO */}
        {modo === "desenho" ? (
          <div className="camera-box drawing-mode">
            {desenho ? (
              <DrawingCanvas 
                instrucoes={desenho.instrucoes} 
                titulo={desenho.titulo}
                animacao={desenho.animacao !== false}
                duracao={desenho.duracao || 3}
              />
            ) : (
              <div className="drawing-placeholder">
                <span className="drawing-icon">🎨</span>
                <p>Modo de desenho ativo</p>
                <p className="drawing-hint">Fale um comando para desenhar:</p>
                <p className="drawing-examples">"desenha um gato" ou "cria uma mandala"</p>
              </div>
            )}
          </div>
        ) : (
          <div className="camera-box">
            <img src="http://localhost:5000/video" alt="Câmera ao vivo" />

            <div className="camera-overlay-top">
              <div className="rec-badge">
                <span className="rec-dot" />
                AO VIVO
              </div>
              <div className={`modo-badge ${modo}`}>
                {modo === "ambiente" ? "AMBIENTE" : modo === "computador" ? "COMPUTADOR" : "DESENHO"}
              </div>
            </div>

            {processando && (
              <div className="processando-overlay">
                <div className="processando-spinner" />
                <span>Analisando...</span>
              </div>
            )}
          </div>
        )}

        {/* PAINEL DIREITO — Não mostrar em modo desenho */}
        {modo !== "desenho" && (
        <div className="painel">

          {/* DESCRIÇÃO */}
          <div className="card card-descricao">
            <div className="card-header">
              <h2>Descrição da IA</h2>
              {processando && <div className="thinking-dots"><span/><span/><span/></div>}
            </div>
            <p className={`descricao ${animando ? "fade-out" : "fade-in"}`}>
              {descricao}
            </p>
          </div>

          {/* OBJETOS */}
          <div className="card">
            <div className="card-header">
              <h2>Objetos detectados</h2>
              {objetos.length > 0 && (
                <span className="contador">{objetos.length}</span>
              )}
            </div>
            <div className="objetos">
              {objetos.length === 0 ? (
                <span className="vazio">Nenhum objeto no momento</span>
              ) : (
                objetos.map((obj, i) => (
                  <span key={i} className="tag" style={{ animationDelay: `${i * 50}ms` }}>
                    {obj}
                  </span>
                ))
              )}
            </div>
          </div>

          {/* COMANDOS DE VOZ */}
          <div className="card card-comandos">
            <h2>Comandos de voz</h2>
            <ul className="comandos-lista">
              <li><kbd>modo ambiente</kbd> câmera do mundo real</li>
              <li><kbd>modo computador</kbd> lê a tela</li>
              <li><kbd>modo desenho</kbd> desenhos com IA</li>
              <li><kbd>descreva</kbd> descreve agora</li>
              <li><kbd>repita</kbd> repete a descrição</li>
              <li><kbd className="emergencia-kbd">emergência</kbd> aciona socorro</li>
            </ul>
          </div>

          {/* CONTATO DE EMERGÊNCIA */}
          <div className={`card card-emergencia ${emergenciaAtiva ? "pulsando" : ""}`}>
            <h2>Emergência</h2>
            <div className="emergencia-info">
              <div className="emergencia-item">
                <span className="emergencia-icone">👮</span>
                <div>
                  <span className="emergencia-label">Polícia</span>
                  <span className="emergencia-numero">190</span>
                </div>
              </div>
              <div className="emergencia-item">
                <span className="emergencia-icone">👩</span>
                <div>
                  <span className="emergencia-label">Contato salvo</span>
                  <span className="emergencia-numero">Mãe</span>
                </div>
              </div>
            </div>
            {emergenciaAtiva && (
              <p className="emergencia-instrucao">
                Diga <strong>polícia</strong> ou <strong>mãe</strong>
              </p>
            )}
          </div>

        </div>
        )}

      </main>

      <footer>
        <span>OlhAI · AMD Hackathon 2026 · lablab.ai</span>
        <span>Faixa 3 — Visão e IA Multimodal</span>
      </footer>
    </div>
  )
}

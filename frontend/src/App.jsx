import { useState, useEffect, useRef } from "react"
import "./App.css"

export default function App() {
  const [objetos, setObjetos] = useState([])
  const [descricao, setDescricao] = useState("Iniciando sistema...")
  const [conectado, setConectado] = useState(false)
  const [modo, setModo] = useState("ambiente")
  const [estadoVoz, setEstadoVoz] = useState("normal")
  const [processando, setProcessando] = useState(false)
  const [animando, setAnimando] = useState(false)
  const descricaoRef = useRef("")

  useEffect(() => {
    const buscarDados = async () => {
      try {
        const [resDados, resStatus] = await Promise.all([
          fetch("http://localhost:5000/dados"),
          fetch("http://localhost:5000/status")
        ])
        const dados = await resDados.json()
        const status = await resStatus.json()

        setObjetos(dados.objetos_detectados)
        setModo(dados.modo_operacao)
        setEstadoVoz(status.estado_voz || "normal")
        setProcessando(status.fila_audio > 0)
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
            {modo === "ambiente" ? "📷 Ambiente" : "🖥️ Computador"}
          </div>

          {/* Status de conexão */}
          <div className={`status ${conectado ? "online" : "offline"}`}>
            <span className="status-dot" />
            {conectado ? "Sistema ativo" : "Desconectado"}
          </div>
        </div>
      </header>

      <main>
        {/* CÂMERA */}
        <div className="camera-box">
          <img src="http://localhost:5000/video" alt="Câmera ao vivo" />

          <div className="camera-overlay-top">
            <div className="rec-badge">
              <span className="rec-dot" />
              AO VIVO
            </div>
            <div className={`modo-badge ${modo}`}>
              {modo === "ambiente" ? "AMBIENTE" : "COMPUTADOR"}
            </div>
          </div>

          {processando && (
            <div className="processando-overlay">
              <div className="processando-spinner" />
              <span>Analisando...</span>
            </div>
          )}
        </div>

        {/* PAINEL DIREITO */}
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
      </main>

      <footer>
        <span>OlhAI · AMD Hackathon 2026 · lablab.ai</span>
        <span>Faixa 3 — Visão e IA Multimodal</span>
      </footer>
    </div>
  )
}

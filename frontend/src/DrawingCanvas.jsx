import { useEffect, useRef, useState } from 'react';

/**
 * Componente para renderizar desenhos SVG gerados por IA
 * Recebe um objeto com instruções e renderiza com animação suave
 */
export function DrawingCanvas({ instrucoes, titulo, animacao = true, duracao = 3 }) {
  const svgRef = useRef(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!instrucoes || !Array.isArray(instrucoes)) return;

    try {
      setError(null);
      renderizarDesenho(instrucoes, animacao, duracao);
    } catch (err) {
      setError(`Erro ao renderizar: ${err.message}`);
      console.error('Erro DrawingCanvas:', err);
    }
  }, [instrucoes, animacao, duracao]);

  const renderizarDesenho = (formas, comAnimacao, tempoTotal) => {
    const svg = svgRef.current;
    if (!svg) return;

    // Limpar SVG anterior
    while (svg.firstChild) {
      svg.removeChild(svg.firstChild);
    }

    // Criar grupo para animação
    const grupo = document.createElementNS('http://www.w3.org/2000/svg', 'g');

    formas.forEach((forma, indice) => {
      const elemento = criarElementoSVG(forma);
      if (elemento) {
        grupo.appendChild(elemento);

        // Adicionar animação de draw se habilitado
        if (comAnimacao && forma.tipo !== 'texto') {
          adicionarAnimacaoDraw(elemento, indice, formas.length, tempoTotal);
        }
      }
    });

    svg.appendChild(grupo);
  };

  const criarElementoSVG = (forma) => {
    const ns = 'http://www.w3.org/2000/svg';
    let elemento = null;

    switch (forma.tipo) {
      case 'circulo': {
        elemento = document.createElementNS(ns, 'circle');
        elemento.setAttribute('cx', forma.cx || 0);
        elemento.setAttribute('cy', forma.cy || 0);
        elemento.setAttribute('r', forma.r || 10);
        elemento.setAttribute('fill', forma.preenchimento !== false ? forma.cor || '#FF5733' : 'none');
        elemento.setAttribute('stroke', forma.cor || '#FF5733');
        elemento.setAttribute('stroke-width', forma.largura || 2);
        break;
      }

      case 'linha': {
        elemento = document.createElementNS(ns, 'line');
        elemento.setAttribute('x1', forma.x1 || 0);
        elemento.setAttribute('y1', forma.y1 || 0);
        elemento.setAttribute('x2', forma.x2 || 100);
        elemento.setAttribute('y2', forma.y2 || 100);
        elemento.setAttribute('stroke', forma.cor || '#000');
        elemento.setAttribute('stroke-width', forma.largura || 2);
        break;
      }

      case 'retangulo': {
        elemento = document.createElementNS(ns, 'rect');
        elemento.setAttribute('x', forma.x || 0);
        elemento.setAttribute('y', forma.y || 0);
        elemento.setAttribute('width', forma.largura || 100);
        elemento.setAttribute('height', forma.altura || 100);
        elemento.setAttribute('fill', forma.preenchimento !== false ? forma.cor || '#3498db' : 'none');
        elemento.setAttribute('stroke', forma.cor || '#3498db');
        elemento.setAttribute('stroke-width', forma.largura_borda || 2);
        break;
      }

      case 'poligono': {
        elemento = document.createElementNS(ns, 'polygon');
        elemento.setAttribute('points', forma.pontos || '0,0 100,0 50,100');
        elemento.setAttribute('fill', forma.preenchimento !== false ? forma.cor || '#e74c3c' : 'none');
        elemento.setAttribute('stroke', forma.cor || '#e74c3c');
        elemento.setAttribute('stroke-width', forma.largura || 2);
        break;
      }

      case 'caminho':
      case 'path': {
        elemento = document.createElementNS(ns, 'path');
        elemento.setAttribute('d', forma.d || forma.caminho || 'M 0 0');
        elemento.setAttribute('fill', forma.preenchimento !== false ? forma.cor || '#9b59b6' : 'none');
        elemento.setAttribute('stroke', forma.cor || '#9b59b6');
        elemento.setAttribute('stroke-width', forma.largura || 2);
        elemento.setAttribute('stroke-linecap', 'round');
        elemento.setAttribute('stroke-linejoin', 'round');
        break;
      }

      case 'texto': {
        elemento = document.createElementNS(ns, 'text');
        elemento.setAttribute('x', forma.x || 0);
        elemento.setAttribute('y', forma.y || 0);
        elemento.setAttribute('font-size', forma.tamanho || 24);
        elemento.setAttribute('fill', forma.cor || '#000');
        elemento.setAttribute('font-family', forma.fonte || 'Arial, sans-serif');
        elemento.setAttribute('text-anchor', forma.alinhamento || 'start');
        elemento.textContent = forma.texto || '';
        break;
      }

      default:
        console.warn(`Tipo de forma desconhecido: ${forma.tipo}`);
        return null;
    }

    return elemento;
  };

  const adicionarAnimacaoDraw = (elemento, indice, total, tempoTotal) => {
    // Apenas animar strokes (círculos, linhas, polígonos, caminhos)
    const tempoInicio = (indice / total) * tempoTotal * 1000;
    const tempoDuracao = (tempoTotal / total) * 1000;

    elemento.style.opacity = '0';
    elemento.style.animation = `fadeIn ${tempoDuracao}ms ease-in-out ${tempoInicio}ms forwards`;

    // Se tiver stroke-dasharray, adicionar animação de desenho
    const strokeDash = elemento.getAttribute('stroke-dasharray');
    if (!strokeDash && (elemento.tagName.includes('circle') || elemento.tagName.includes('path'))) {
      const len = elemento.getTotalLength?.() || 0;
      if (len > 0) {
        elemento.setAttribute('stroke-dasharray', `${len} ${len}`);
        elemento.setAttribute('stroke-dashoffset', len);
        elemento.style.animation = `drawStroke ${tempoDuracao}ms ease-out ${tempoInicio}ms forwards`;
      }
    }
  };

  return (
    <div className="drawing-canvas-container">
      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
          }
          to {
            opacity: 1;
          }
        }

        @keyframes drawStroke {
          from {
            stroke-dashoffset: var(--dash-len, 1000);
          }
          to {
            stroke-dashoffset: 0;
          }
        }

        .drawing-canvas-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          width: 100%;
          height: 100%;
          background: linear-gradient(135deg, rgba(0,0,0,0.1) 0%, rgba(0,0,0,0.05) 100%);
          border-radius: 12px;
          overflow: hidden;
        }

        .drawing-title {
          font-size: 1.2rem;
          font-weight: 600;
          color: #fff;
          margin-bottom: 8px;
          text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        }

        svg {
          max-width: 100%;
          max-height: 100%;
          width: auto;
          height: auto;
          drop-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }

        .error-message {
          color: #ff6b6b;
          font-size: 0.9rem;
          margin-top: 8px;
        }

        .loading {
          color: #aaa;
          font-size: 1rem;
        }
      `}</style>

      {titulo && <div className="drawing-title">{titulo}</div>}

      <svg
        ref={svgRef}
        viewBox="0 0 500 500"
        width="450"
        height="450"
        style={{
          backgroundColor: 'rgba(255, 255, 255, 0.05)',
          border: '1px solid rgba(255, 255, 255, 0.1)',
        }}
      />

      {error && <div className="error-message">{error}</div>}
    </div>
  );
}

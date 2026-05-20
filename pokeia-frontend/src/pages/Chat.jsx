import { useState, useRef, useEffect } from 'react'
import { chat } from '../services/api'

function Chat() {
  const [jogo, setJogo] = useState('')
  const [incluirLendarios, setIncluirLendarios] = useState(false)
  const [incluirLocalizacao, setIncluirLocalizacao] = useState(true)
  const [mensagens, setMensagens] = useState([])
  const [inputMsg, setInputMsg] = useState('')
  const [carregando, setCarregando] = useState(false)
  const [resultado, setResultado] = useState(null)
  const [chatIniciado, setChatIniciado] = useState(false)
  const [cardAberto, setCardAberto] = useState(null)
  const [erro, setErro] = useState(null)
  const fimChat = useRef(null)

  useEffect(() => {
    fimChat.current?.scrollIntoView({ behavior: 'smooth' })
  }, [mensagens, carregando])

  async function iniciarChat() {
    if (!jogo.trim()) return
    setChatIniciado(true)
    setCarregando(true)
    setErro(null)

    try {
      const msgInicial = { role: 'user', content: 'Olá, quero montar um time!' }
      const dados = await chat({
        jogo,
        mensagens: [msgInicial],
        incluir_lendarios: incluirLendarios,
        incluir_localizacao: incluirLocalizacao
      })

      if (dados.detail) {
        setErro(dados.detail + ' — a conversa continua, tente gerar o time novamente.')
        return
      }

      setMensagens([
        msgInicial,
        { role: 'assistant', content: dados.mensagem }
      ])
    } catch (e) {
      setErro('Erro ao conectar com o servidor.')
      setChatIniciado(false)
    } finally {
      setCarregando(false)
    }
  }

  async function enviarMensagem() {
    if (!inputMsg.trim() || carregando) return

    const novaMensagem = { role: 'user', content: inputMsg.trim() }
    const novasMensagens = [...mensagens, novaMensagem]

    setMensagens(novasMensagens)
    setInputMsg('')
    setCarregando(true)
    setErro(null)

    try {
      const dados = await chat({
        jogo,
        mensagens: novasMensagens,
        incluir_lendarios: incluirLendarios,
        incluir_localizacao: incluirLocalizacao
      })

      if (dados.detail) {
        setErro(dados.detail)
        return
      }

      const respostaIA = { role: 'assistant', content: dados.mensagem }
      setMensagens(prev => [...prev, respostaIA])

      if (dados.finalizado) {
        setResultado(dados)
      }

    } catch (e) {
      setErro('Erro ao conectar com o servidor.')
    } finally {
      setCarregando(false)
    }
  }

  function resetarChat() {
    setMensagens([])
    setResultado(null)
    setChatIniciado(false)
    setCardAberto(null)
    setErro(null)
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">

      {/* Configurações */}
      <div className="bg-gray-800 border border-gray-700 rounded-xl p-6 mb-6">
        <h2 className="text-lg font-medium text-white mb-5">Configurar chat</h2>
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="flex flex-col gap-1">
            <label className="text-xs text-gray-400">Jogo</label>
            <input
              value={jogo}
              onChange={(e) => setJogo(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !chatIniciado && iniciarChat()}
              disabled={chatIniciado}
              placeholder="ex: scarlet, red, sword..."
              className="border border-gray-600 rounded-lg px-3 py-2 text-sm bg-gray-700 text-white placeholder-gray-500 focus:outline-none focus:border-gray-400 disabled:opacity-50"
            />
          </div>
          <div className="flex items-end gap-6 pb-1">
            <label className="flex items-center gap-2 text-sm text-gray-300 cursor-pointer">
              <input
                type="checkbox"
                checked={incluirLendarios}
                onChange={(e) => setIncluirLendarios(e.target.checked)}
                disabled={chatIniciado}
                className="w-4 h-4"
              />
              Lendários
            </label>
            <label className="flex items-center gap-2 text-sm text-gray-300 cursor-pointer">
              <input
                type="checkbox"
                checked={incluirLocalizacao}
                onChange={(e) => setIncluirLocalizacao(e.target.checked)}
                disabled={chatIniciado}
                className="w-4 h-4"
              />
              Localização
            </label>
          </div>
        </div>

        {!chatIniciado ? (
          <button
            onClick={iniciarChat}
            disabled={!jogo.trim() || carregando}
            className="w-full mt-2 bg-white text-gray-900 py-2.5 rounded-lg text-sm font-medium hover:bg-gray-100 disabled:opacity-50 transition-colors"
          >
            Iniciar chat
          </button>
        ) : (
          <button
            onClick={resetarChat}
            className="text-xs text-gray-500 hover:text-gray-300 mt-2"
          >
            Resetar conversa
          </button>
        )}

        {erro && <p className="text-red-400 text-sm mt-3">{erro}</p>}
      </div>

      {/* Chat */}
      {chatIniciado && (
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6 mb-6">
          <div className="flex flex-col gap-4 min-h-48 max-h-96 overflow-y-auto mb-4 pr-1">
            {mensagens.filter(m => m.role !== 'user' || m.content !== 'Olá, quero montar um time!').map((msg, i) => (
              <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-xs lg:max-w-md px-4 py-2 rounded-xl text-sm leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-white text-gray-900'
                    : 'bg-gray-700 text-gray-200'
                }`}>
                  {msg.content}
                </div>
              </div>
            ))}

            {carregando && (
              <div className="flex justify-start">
                <div className="bg-gray-700 text-gray-400 px-4 py-2 rounded-xl text-sm">
                  digitando...
                </div>
              </div>
            )}

            <div ref={fimChat} />
          </div>

          <div className="flex gap-2">
            <input
              value={inputMsg}
              onChange={(e) => setInputMsg(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && enviarMensagem()}
              disabled={carregando || !!resultado}
              placeholder={resultado ? 'Time finalizado!' : 'Digite sua mensagem...'}
              className="flex-1 border border-gray-600 rounded-lg px-3 py-2 text-sm bg-gray-700 text-white placeholder-gray-500 focus:outline-none focus:border-gray-400 disabled:opacity-50"
            />
            <button
              onClick={enviarMensagem}
              disabled={carregando || !!resultado}
              className="px-4 py-2 bg-white text-gray-900 rounded-lg text-sm font-medium hover:bg-gray-100 disabled:opacity-50"
            >
              Enviar
            </button>
          </div>
        </div>
      )}

      {/* Time finalizado */}
      {resultado && (
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
          <h2 className="text-lg font-medium text-white mb-2">Time sugerido</h2>
          <p className="text-sm text-gray-400 mb-5">{resultado.time_sugerido?.estrategia_geral}</p>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {resultado.time_sugerido?.time.map((pokemon) => (
              <div key={pokemon.pokemon} className="bg-gray-700 rounded-xl p-4 flex flex-col items-center text-center">
                <img
                  src={`https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.id}.png`}
                  alt={pokemon.pokemon}
                  className="w-20 h-20 object-contain"
                  style={{ imageRendering: 'pixelated' }}
                  onError={(e) => e.target.style.display = 'none'}
                />
                <p className="text-sm font-medium capitalize mt-1 text-white">{pokemon.pokemon}</p>
                <p className="text-xs text-gray-400 mb-2">{pokemon.papel}</p>
                <div className="flex flex-wrap gap-1 justify-center mb-2">
                  {pokemon.tipos?.map(tipo => (
                    <span key={tipo} className="text-xs bg-blue-900 text-blue-300 px-2 py-0.5 rounded-full">{tipo}</span>
                  ))}
                </div>
                <p className="text-xs text-gray-400 italic mb-2">{pokemon.destaques}</p>
                <div className="text-xs text-gray-400">{pokemon.movimentos?.join(' · ')}</div>
                <p className="text-xs text-gray-500 mt-1">Item: {pokemon.item}</p>

                {pokemon.localizacao && (
                  <>
                    <button
                      onClick={() => setCardAberto(cardAberto === pokemon.pokemon ? null : pokemon.pokemon)}
                      className="mt-3 text-xs text-gray-500 hover:text-gray-300"
                    >
                      {cardAberto === pokemon.pokemon ? 'Fechar ▲' : 'Ver localização ▼'}
                    </button>
                    {cardAberto === pokemon.pokemon && (
                      <div className="mt-3 w-full text-left border-t border-gray-600 pt-3">
                        <p className="text-xs text-gray-400"><span className="font-medium text-gray-300">Capturar:</span> {pokemon.localizacao.pokemon_base}</p>
                        <p className="text-xs text-gray-400 mt-1"><span className="font-medium text-gray-300">Local:</span> {pokemon.localizacao.localizacao}</p>
                        <p className="text-xs text-gray-400 mt-1"><span className="font-medium text-gray-300">Evolução:</span>{' '}
                          {Array.isArray(pokemon.localizacao.evolucao)
                            ? pokemon.localizacao.evolucao.join(' → ')
                            : pokemon.localizacao.evolucao}
                        </p>
                      </div>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 border-t border-gray-700 pt-4">
            <div className="bg-gray-700 rounded-lg p-4">
              <p className="text-xs text-gray-400 mb-1">Maior fraqueza</p>
              <p className="text-lg font-medium capitalize text-white">{resultado.analise?.maior_fraqueza}</p>
            </div>
            <div className="bg-gray-700 rounded-lg p-4">
              <p className="text-xs text-gray-400 mb-1">Maior vantagem</p>
              <p className="text-lg font-medium capitalize text-white">{resultado.analise?.maior_vantagem}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Chat
import { useState } from 'react'
import { compararTimes } from '../services/api'

function CompararTimes() {
  const [timeA, setTimeA] = useState('')
  const [timeB, setTimeB] = useState('')
  const [resultado, setResultado] = useState(null)
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState(null)
  const [sprites, setSprites] = useState({})

  async function buscarSprite(nome) {
    try {
      const res = await fetch(`https://pokeapi.co/api/v2/pokemon/${nome}`)
      const dados = await res.json()
      return dados.id
    } catch {
      return null
    }
  }

  async function handleSubmit() {
    const listaA = timeA.split(',').map(p => p.trim().toLowerCase()).filter(p => p)
    const listaB = timeB.split(',').map(p => p.trim().toLowerCase()).filter(p => p)

    if (listaA.length === 0 || listaB.length === 0) {
      setErro('Preencha os dois times antes de continuar.')
      return
    }

    setCarregando(true)
    setErro(null)
    setResultado(null)
    setSprites({})

    try {
      const dados = await compararTimes({ time_a: listaA, time_b: listaB })
      if (dados.detail) {
        setErro(dados.detail)
      } else {
        const idsSprites = {}
        for (const matchup of dados.matchups) {
          const id = await buscarSprite(matchup.adversario)
          if (id) idsSprites[matchup.adversario] = id
        }
        setSprites(idsSprites)
        setResultado(dados)
      }
    } catch (e) {
      setErro('Erro ao conectar com o servidor.')
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">

      <div className="bg-gray-800 border border-gray-700 rounded-xl p-6 mb-6">
        <h2 className="text-lg font-medium text-white mb-5">Comparar times</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div className="flex flex-col gap-1">
            <label className="text-xs text-gray-400">Meu time</label>
            <textarea
              value={timeA}
              onChange={(e) => setTimeA(e.target.value)}
              placeholder="charizard, gengar, alakazam..."
              rows={3}
              className="border border-gray-600 rounded-lg px-3 py-2 text-sm bg-gray-700 text-white placeholder-gray-500 focus:outline-none focus:border-gray-400 resize-none"
            />
            <p className="text-xs text-gray-600">Separe os nomes por vírgula</p>
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs text-gray-400">Time adversário</label>
            <textarea
              value={timeB}
              onChange={(e) => setTimeB(e.target.value)}
              placeholder="blastoise, onix, slowbro..."
              rows={3}
              className="border border-gray-600 rounded-lg px-3 py-2 text-sm bg-gray-700 text-white placeholder-gray-500 focus:outline-none focus:border-gray-400 resize-none"
            />
            <p className="text-xs text-gray-600">Separe os nomes por vírgula</p>
          </div>
        </div>

        {erro && <p className="text-red-400 text-sm mb-3">{erro}</p>}

        <button
          onClick={handleSubmit}
          disabled={carregando}
          className="w-full bg-white text-gray-900 py-2.5 rounded-lg text-sm font-medium hover:bg-gray-100 disabled:opacity-50 transition-colors"
        >
          {carregando ? 'Analisando...' : 'Analisar matchups'}
        </button>
      </div>

      {resultado && (
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
          <h2 className="text-lg font-medium text-white mb-2">Matchups recomendados</h2>
          <p className="text-sm text-gray-400 mb-5">Use estes Pokémons quando o adversário enviar cada um dos seus.</p>

          <div className="flex flex-col gap-3">
            {resultado.matchups.map((matchup) => (
              <div key={matchup.adversario} className="bg-gray-700 rounded-xl p-4 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  {sprites[matchup.adversario] && (
                    <img
                      src={`https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${sprites[matchup.adversario]}.png`}
                      alt={matchup.adversario}
                      className="w-12 h-12 object-contain"
                      style={{ imageRendering: 'pixelated' }}
                    />
                  )}
                  <div>
                    <p className="text-sm font-medium capitalize text-white">{matchup.adversario}</p>
                    <div className="flex gap-1 mt-1 flex-wrap">
                      {matchup.tipos_adversario.map(tipo => (
                        <span key={tipo} className="text-xs bg-blue-900 text-blue-300 px-2 py-0.5 rounded-full">{tipo}</span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2 flex-wrap justify-end">
                  <span className="text-xs text-gray-500">usar:</span>
                  {matchup.counters.map((counter) => (
                    <span key={counter.pokemon} className="text-xs bg-green-900 text-green-300 px-3 py-1 rounded-full capitalize">
                      {counter.pokemon}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default CompararTimes
import { useState } from 'react'

// jsDelivr primeiro (CDN de verdade), raw.githubusercontent como segunda tentativa
const FONTES = [
  (id) => `https://cdn.jsdelivr.net/gh/PokeAPI/sprites@master/sprites/pokemon/${id}.png`,
  (id) => `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${id}.png`,
]

function Pokebola({ className }) {
  return (
    <svg viewBox="0 0 100 100" className={`${className} text-gray-500`} aria-hidden="true">
      <circle cx="50" cy="50" r="40" fill="none" stroke="currentColor" strokeWidth="6" />
      <line x1="10" y1="50" x2="38" y2="50" stroke="currentColor" strokeWidth="6" />
      <line x1="62" y1="50" x2="90" y2="50" stroke="currentColor" strokeWidth="6" />
      <circle cx="50" cy="50" r="12" fill="none" stroke="currentColor" strokeWidth="6" />
    </svg>
  )
}

function PokemonSprite({ id, alt, className = 'w-20 h-20' }) {
  const [estado, setEstado] = useState({ id, tentativa: 0 })

  // Se o id mudar, recomeça pela primeira fonte
  if (estado.id !== id) {
    setEstado({ id, tentativa: 0 })
  }

  const tentativa = estado.id === id ? estado.tentativa : 0

  if (!id || tentativa >= FONTES.length) {
    return (
      <div className={`${className} flex items-center justify-center`} title={alt}>
        <Pokebola className="w-3/5 h-3/5" />
      </div>
    )
  }

  return (
    <img
      src={FONTES[tentativa](id)}
      alt={alt}
      className={`${className} object-contain`}
      style={{ imageRendering: 'pixelated' }}
      onError={() => setEstado({ id, tentativa: tentativa + 1 })}
    />
  )
}

export default PokemonSprite

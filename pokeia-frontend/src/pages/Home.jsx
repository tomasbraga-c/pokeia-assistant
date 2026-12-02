import { useNavigate } from 'react-router-dom'
import PokemonSprite from '../components/PokemonSprite'

function Home() {
  const navigate = useNavigate()

  const cards = [
    {
      titulo: 'Sugerir time',
      descricao: 'Informe o jogo e estilo. A IA monta o time com movimentos, itens e localização.',
      rota: '/sugerir',
      spriteId: 212,
      cor: 'bg-purple-900'
    },
    {
      titulo: 'Chat interativo',
      descricao: 'Converse com a IA e monte seu time progressivamente através de perguntas.',
      rota: '/chat',
      spriteId: 25,
      cor: 'bg-yellow-900'
    },
    {
      titulo: 'Comparar times',
      descricao: 'Insira dois times e descubra os melhores matchups e counters para cada batalha.',
      rota: '/comparar',
      spriteId: 9,
      cor: 'bg-blue-900'
    }
  ]

  return (
    <div className="max-w-4xl mx-auto px-6 py-16 text-center">
      <h1 className="text-2xl md:text-4xl font-medium mb-4 text-white">Monte o seu time Pokemon perfeito!</h1>
      <p className="text-base text-gray-400 mb-12 max-w-lg mx-auto">
        Descreva seu estilo de jogo e deixe a inteligência artificial sugerir o time ideal para você.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-stretch">
        {cards.map((card) => (
          <div
            key={card.rota}
            onClick={() => navigate(card.rota)}
            className="bg-gray-800 border border-gray-700 rounded-xl p-8 text-left cursor-pointer hover:border-gray-500 transition-colors h-full"
          >
            <div className="mb-3">
              <PokemonSprite id={card.spriteId} alt={card.titulo} />
            </div>
            <h3 className="text-base font-medium mb-2 text-white">{card.titulo}</h3>
            <p className="text-sm text-gray-400 leading-relaxed">{card.descricao}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Home
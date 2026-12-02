import { createRouter, createWebHistory } from 'vue-router'
import PaginaLogin from './modulos/autenticacao/PaginaLogin.vue'
import { servicoAuth } from './modulos/autenticacao/servicoAuth'
import PaginaInicial from './modulos/inicio/PaginaInicial.vue'

// Tela pública de cadastro: a página completa é entregue na T-02-10;
// aqui a rota já existe e o link navega.
const PaginaCadastro = {
  name: 'PaginaCadastro',
  template: `
    <main>
      <h1>Cadastro de organização</h1>
      <p>A tela pública de cadastro de organização será publicada nesta rota.</p>
    </main>
  `,
}

const rotas = [
  {
    path: '/login',
    name: 'login',
    component: PaginaLogin,
    meta: { publica: true },
  },
  {
    path: '/cadastro',
    name: 'cadastro',
    component: PaginaCadastro,
    meta: { publica: true },
  },
  {
    path: '/',
    name: 'inicio',
    component: PaginaInicial,
  },
]

/**
 * Guarda centralizada de autenticação.
 * - Rotas não públicas exigem sessão confirmada contra /auth/me/.
 * - Usuário já autenticado em /login vai direto para a área interna.
 */
function guardaAutenticacao(roteador) {
  roteador.beforeEach(async (para) => {
    if (para.meta.publica) {
      if (para.name === 'login' && (await servicoAuth.sessaoValida())) {
        return { name: 'inicio' }
      }
      return true
    }
    if (!(await servicoAuth.sessaoValida())) {
      return { name: 'login' }
    }
    return true
  })
}

/** Fábrica de roteador — permite injetar history em testes. */
export function criarRoteador(history) {
  const roteador = createRouter({
    history,
    routes: rotas,
  })
  guardaAutenticacao(roteador)
  return roteador
}

export const roteador = criarRoteador(createWebHistory())

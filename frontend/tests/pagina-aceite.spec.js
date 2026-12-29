import { flushPromises, mount } from '@vue/test-utils'
import Aura from '@primeuix/themes/aura'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../src/App.vue'
import PaginaAceiteConvite from '../src/modulos/autenticacao/PaginaAceiteConvite.vue'
import { servicoAuth } from '../src/modulos/autenticacao/servicoAuth'
import { criarRoteador } from '../src/roteador'

const TOKEN = '123e4567-e89b-42d3-a456-426614174000'
const SENHA = 'senha-sintetica-forte-abc1'

function respostaJson(status, corpo) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(corpo),
  }
}

/** Stub de fetch roteado pelos endpoints reais do convite. */
function simularApiConvite({
  statusGet = 200,
  corpoGet = null,
  statusPost = 201,
  corpoPost = null,
  rejeitarPost = false,
} = {}) {
  const chamadas = []
  const corpoGetFinal = corpoGet ?? { organizacao: 'Clínica Sintética', email: 'c***@example.com' }
  const corpoPostFinal = corpoPost ?? {
    detalhe: 'Conta ativada com sucesso.',
    conta_existente: false,
    organizacao: 'Clínica Sintética',
  }
  vi.stubGlobal(
    'fetch',
    vi.fn((url, opcoes = {}) => {
      chamadas.push({ url, opcoes })
      if (/\/auth\/convite\/[^/]+\/aceitar\/$/.test(url)) {
        if (rejeitarPost) {
          return Promise.reject(new Error('rede'))
        }
        return Promise.resolve(respostaJson(statusPost, corpoPostFinal))
      }
      if (/\/auth\/convite\/[^/]+\/$/.test(url)) {
        return Promise.resolve(respostaJson(statusGet, corpoGetFinal))
      }
      return Promise.resolve(respostaJson(404, {}))
    }),
  )
  return chamadas
}

function plugins() {
  return [[PrimeVue, { theme: { preset: Aura } }]]
}

async function montarAceite(token = TOKEN) {
  const history = createMemoryHistory()
  const roteador = criarRoteador(history)
  await roteador.push(`/convite/${token}`)
  await roteador.isReady()
  const componente = mount(PaginaAceiteConvite, {
    global: { plugins: [roteador, ...plugins()] },
  })
  await flushPromises()
  return { componente, roteador }
}

async function preencherAceiteValido(componente) {
  await componente.get('#campo-nome').setValue('Responsável Sintético')
  await componente.get('#campo-senha').setValue(SENHA)
  await componente.get('#campo-confirmacao-senha').setValue(SENHA)
}

beforeEach(() => {
  globalThis.sessionStorage.clear()
  servicoAuth.limparSessao()
})

afterEach(() => {
  servicoAuth.limparSessao()
  globalThis.sessionStorage.clear()
  vi.unstubAllGlobals()
})

describe('tela de aceite de convite — estrutura', () => {
  it('carrega o convite pelo token e exibe organização, e-mail mascarado e formulário', async () => {
    const chamadas = simularApiConvite()
    const { componente } = await montarAceite()

    const chamadaGet = chamadas.find((c) => /\/auth\/convite\/[^/]+\/$/.test(c.url))
    expect(chamadaGet).toBeDefined()
    expect(chamadaGet.url).toContain(`/auth/convite/${TOKEN}/`)
    expect(chamadaGet.opcoes.method).toBeUndefined()

    expect(componente.get('h1').text()).toBe('Ative sua conta')
    expect(componente.get('.nome-organizacao').text()).toBe('Clínica Sintética')
    expect(componente.text()).toContain('Convite enviado para c***@example.com')
    expect(componente.get('#campo-nome').exists()).toBe(true)
    expect(componente.get('#campo-senha').exists()).toBe(true)
    expect(componente.get('#campo-confirmacao-senha').exists()).toBe(true)
    expect(componente.get('button[type="submit"]').text()).toContain('Ativar conta')
  })

  it('segue a composição visual split marca+card do Design System', async () => {
    simularApiConvite()
    const { componente } = await montarAceite()

    expect(componente.get('main').classes()).toContain('pagina-aceite')
    expect(componente.get('.area-marca').exists()).toBe(true)
    expect(componente.get('.area-formulario').exists()).toBe(true)
    expect(componente.get('img.simbolo').attributes('src')).toBe('/gratiacare-symbol-color.svg')
    expect(componente.get('.wordmark').text()).toBe('GratiaCare')
    expect(componente.text()).toContain('Onde a tecnologia encontra o cuidado.')
    expect(componente.findAll('.grafismo path').map((onda) => onda.attributes('fill'))).toEqual([
      'var(--gc-teal-claro)',
      'var(--gc-teal-claro)',
    ])
  })

  it('a rota /convite/:token é pública e acessível sem sessão', async () => {
    simularApiConvite()
    const history = createMemoryHistory()
    const roteador = criarRoteador(history)
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })

    await roteador.push(`/convite/${TOKEN}`)
    await roteador.isReady()
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('aceite-convite')
    expect(roteador.currentRoute.value.params.token).toBe(TOKEN)
  })
})

describe('tela de aceite de convite — aceite válido', () => {
  it('envia nome, senha e confirmação ao endpoint real e exibe confirmação com login', async () => {
    const chamadas = simularApiConvite()
    const { componente } = await montarAceite()

    await preencherAceiteValido(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    const chamadaPost = chamadas.find((c) => /\/auth\/convite\/[^/]+\/aceitar\/$/.test(c.url))
    expect(chamadaPost).toBeDefined()
    expect(chamadaPost.opcoes.method).toBe('POST')
    expect(JSON.parse(chamadaPost.opcoes.body)).toEqual({
      nome: 'Responsável Sintético',
      senha: SENHA,
      confirmacao_senha: SENHA,
    })

    expect(componente.get('h1').text()).toBe('Conta ativada!')
    expect(componente.get('[role="status"]').text()).toContain('Conta ativada com sucesso.')
    expect(componente.get('[role="status"]').text()).toContain('Clínica Sintética')
    expect(componente.get('.botao-login').attributes('href')).toBe('/login')
    expect(componente.text()).not.toContain('conta existente')
  })

  it('orienta o login com a senha atual quando a API informa conta existente', async () => {
    simularApiConvite({
      statusPost: 200,
      corpoPost: {
        detalhe: 'Conta ativada com sucesso.',
        conta_existente: true,
        organizacao: 'Clínica Sintética',
      },
    })
    const { componente } = await montarAceite()

    await preencherAceiteValido(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.text()).toContain('vinculada à sua conta existente')
    expect(componente.text()).toContain('senha que você já utiliza')
    expect(componente.get('.botao-login').attributes('href')).toBe('/login')
  })
})

describe('tela de aceite de convite — validação e erros', () => {
  it('não envia quando a confirmação diverge e exibe validação em português', async () => {
    const chamadas = simularApiConvite()
    const { componente } = await montarAceite()

    await componente.get('#campo-nome').setValue('Responsável Sintético')
    await componente.get('#campo-senha').setValue(SENHA)
    await componente.get('#campo-confirmacao-senha').setValue('outra-senha-divergente-1')
    await componente.get('#campo-confirmacao-senha').trigger('blur')
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.erro-campo').text()).toContain('confirmação de senha não confere')
    expect(chamadas.some((c) => /\/aceitar\/$/.test(c.url))).toBe(false)
  })

  it('exibe erro claro quando o convite já foi utilizado no carregamento', async () => {
    simularApiConvite({ statusGet: 410, corpoGet: { detalhe: 'Convite já utilizado.' } })
    const { componente } = await montarAceite()

    expect(componente.get('h1').text()).toBe('Convite indisponível')
    expect(componente.get('[role="alert"]').text()).toContain('Convite já utilizado.')
    expect(componente.find('form').exists()).toBe(false)
    expect(componente.get('.botao-login').attributes('href')).toBe('/login')
  })

  it('exibe erro claro quando o token não existe no carregamento', async () => {
    simularApiConvite({ statusGet: 404, corpoGet: { detalhe: 'Convite não encontrado.' } })
    const { componente } = await montarAceite()

    expect(componente.get('h1').text()).toBe('Convite indisponível')
    expect(componente.get('[role="alert"]').text()).toContain('Convite não encontrado.')
    expect(componente.find('form').exists()).toBe(false)
  })

  it('mostra mensagem da API quando o aceite retorna validação 400', async () => {
    simularApiConvite({
      statusPost: 400,
      corpoPost: { senha: ['Esta senha é muito comum.'] },
    })
    const { componente } = await montarAceite()

    await preencherAceiteValido(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain('Esta senha é muito comum.')
    expect(componente.get('h1').text()).toBe('Ative sua conta')
  })

  it('substitui o formulário por erro claro quando o token é consumido durante o aceite', async () => {
    simularApiConvite({ statusPost: 410, corpoPost: { detalhe: 'Convite já utilizado.' } })
    const { componente } = await montarAceite()

    await preencherAceiteValido(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('h1').text()).toBe('Convite indisponível')
    expect(componente.get('[role="alert"]').text()).toContain('Convite já utilizado.')
    expect(componente.find('form').exists()).toBe(false)
  })

  it('informa falha de conexão sem apagar os dados digitados', async () => {
    simularApiConvite({ rejeitarPost: true })
    const { componente } = await montarAceite()

    await preencherAceiteValido(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Não foi possível conectar ao servidor.',
    )
    expect(componente.get('#campo-nome').element.value).toBe('Responsável Sintético')
    expect(componente.get('#campo-senha').element.value).toBe(SENHA)
  })
})

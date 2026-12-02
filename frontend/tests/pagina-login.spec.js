import { flushPromises, mount } from '@vue/test-utils'
import Aura from '@primeuix/themes/aura'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../src/App.vue'
import PaginaLogin from '../src/modulos/autenticacao/PaginaLogin.vue'
import { servicoAuth } from '../src/modulos/autenticacao/servicoAuth'
import { criarRoteador } from '../src/roteador'

function respostaJson(status, corpo) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(corpo),
  }
}

/** Stub de fetch roteado pelos endpoints reais de autenticação. */
function simularApi({ loginOk = true, meOk = false } = {}) {
  const chamadas = []
  vi.stubGlobal(
    'fetch',
    vi.fn((url, opcoes = {}) => {
      chamadas.push({ url, opcoes })
      if (/\/auth\/login\/$/.test(url)) {
        return Promise.resolve(
          loginOk
            ? respostaJson(200, { token: 'token-de-teste' })
            : respostaJson(400, { detalhe: 'Credenciais inválidas.' }),
        )
      }
      if (/\/auth\/me\/$/.test(url)) {
        return Promise.resolve(
          meOk
            ? respostaJson(200, { id: 1, email: 'sintetico@teste.dev' })
            : respostaJson(401, { detalhe: 'não autenticado' }),
        )
      }
      if (/\/auth\/logout\/$/.test(url)) {
        return Promise.resolve(respostaJson(204, null))
      }
      return Promise.resolve(respostaJson(404, {}))
    }),
  )
  return chamadas
}

function plugins() {
  return [[PrimeVue, { theme: { preset: Aura } }]]
}

async function montarLogin(roteador) {
  const componente = mount(PaginaLogin, {
    global: { plugins: [roteador, ...plugins()] },
  })
  await roteador.push('/login')
  await roteador.isReady()
  await flushPromises()
  return componente
}

function novoRoteador(rotaInicial) {
  const history = createMemoryHistory()
  const roteador = criarRoteador(history)
  history.push(rotaInicial)
  return roteador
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

describe('tela de login — estrutura', () => {
  it('exibe campos de e-mail e senha, botão Entrar e caminho para cadastro', async () => {
    simularApi()
    const componente = await montarLogin(novoRoteador('/login'))

    expect(componente.get('#campo-email').exists()).toBe(true)
    expect(componente.get('#campo-senha').exists()).toBe(true)
    expect(componente.get('button[type="submit"]').text()).toContain('Entrar')
    expect(componente.get('.link-cadastro').attributes('href')).toBe('/cadastro')
    expect(componente.text()).toContain('Onde a tecnologia encontra o cuidado.')
  })

  it('preserva a marca, os ícones e a ausência de funcionalidades sem suporte', async () => {
    simularApi()
    const componente = await montarLogin(novoRoteador('/login'))

    expect(componente.get('img.simbolo').attributes('src')).toBe('/gratiacare-symbol-color.svg')
    expect(componente.get('.wordmark').text()).toBe('GratiaCare')
    expect(componente.findAll('.campo-entrada > svg.icone-campo')).toHaveLength(2)
    expect(componente.findAll('.grafismo path').map((onda) => onda.attributes('fill'))).toEqual([
      'var(--gc-teal-claro)',
      'var(--gc-teal-claro)',
    ])
    expect(componente.findAll('.grafismo path').map((onda) => onda.attributes('opacity'))).toEqual([
      '0.14',
      '0.1',
    ])
    expect(componente.text()).not.toMatch(/Esqueceu sua senha|Lembrar/i)
    expect(componente.find('input[type="checkbox"]').exists()).toBe(false)
  })

  it('alterna a visibilidade da senha pelo ícone com nome acessível', async () => {
    simularApi()
    const componente = await montarLogin(novoRoteador('/login'))
    await componente.get('#campo-senha').setValue('senha-sintetica')

    expect(componente.get('#campo-senha').attributes('type')).toBe('password')
    await componente.get('button[aria-label="Mostrar senha"]').trigger('click')
    expect(componente.get('#campo-senha').attributes('type')).toBe('text')
    expect(componente.get('#campo-senha').element.value).toBe('senha-sintetica')
    await componente.get('button[aria-label="Ocultar senha"]').trigger('click')
    expect(componente.get('#campo-senha').attributes('type')).toBe('password')
    expect(componente.get('#campo-senha').element.value).toBe('senha-sintetica')
  })

  it('navega para /cadastro ao clicar no link de cadastro', async () => {
    simularApi()
    const roteador = novoRoteador('/login')
    const componente = await montarLogin(roteador)

    await componente.get('.link-cadastro').trigger('click')
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('cadastro')
  })
})

describe('tela de login — fluxo válido', () => {
  it('envia credenciais ao endpoint real, guarda o token e redireciona para /', async () => {
    const chamadas = simularApi({ loginOk: true })
    const roteador = novoRoteador('/login')
    const componente = await montarLogin(roteador)

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-sintetica')
    await componente.get('form').trigger('submit')
    await flushPromises()

    const chamadaLogin = chamadas.find((c) => /\/auth\/login\/$/.test(c.url))
    expect(chamadaLogin).toBeDefined()
    expect(chamadaLogin.opcoes.method).toBe('POST')
    const corpo = JSON.parse(chamadaLogin.opcoes.body)
    expect(corpo).toEqual({ email: 'sintetico@teste.dev', senha: 'senha-sintetica' })

    expect(servicoAuth.obterToken()).toBe('token-de-teste')
    expect(servicoAuth.cabecalhosAuth().Authorization).toBe('Token token-de-teste')
    expect(roteador.currentRoute.value.name).toBe('inicio')
  })

  it('desabilita o botão durante o envio e não duplica a requisição', async () => {
    let resolver
    vi.stubGlobal(
      'fetch',
      vi.fn(
        () =>
          new Promise((resolve) => {
            resolver = resolve
          }),
      ),
    )
    const componente = await montarLogin(novoRoteador('/login'))

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-sintetica')
    await componente.get('form').trigger('submit')

    const botao = componente.get('button[type="submit"]')
    expect(botao.element.disabled).toBe(true)

    resolver(respostaJson(200, { token: 'token-de-teste' }))
    await flushPromises()

    const chamadasLogin = globalThis.fetch.mock.calls.filter((c) => /\/auth\/login\/$/.test(c[0]))
    expect(chamadasLogin).toHaveLength(1)
  })
})

describe('tela de login — fluxo inválido', () => {
  it('exibe mensagem, preserva o e-mail, limpa a senha e não guarda token', async () => {
    simularApi({ loginOk: false })
    const componente = await montarLogin(novoRoteador('/login'))

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-errada')
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain('E-mail ou senha incorretos.')
    expect(componente.get('#campo-email').element.value).toBe('sintetico@teste.dev')
    expect(componente.get('#campo-senha').element.value).toBe('')
    expect(servicoAuth.obterToken()).toBeNull()
  })

  it('informa erro de conexão sem apagar o e-mail', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('rede')))
    const componente = await montarLogin(novoRoteador('/login'))

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-sintetica')
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Não foi possível conectar ao servidor.',
    )
    expect(componente.get('#campo-email').element.value).toBe('sintetico@teste.dev')
    expect(servicoAuth.obterToken()).toBeNull()
  })
})

describe('guarda de autenticação', () => {
  it('redireciona / para /login quando não há sessão válida', async () => {
    simularApi({ meOk: false })
    const roteador = novoRoteador('/')
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.isReady()
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('login')
  })

  it('consulta /auth/me/ para confirmar a sessão antes de liberar /', async () => {
    // Token persistido na sessão da aba (simula recarregamento da página)
    globalThis.sessionStorage.setItem('gratiacare.token', 'token-de-teste')
    const chamadas = simularApi({ meOk: true })
    const roteador = novoRoteador('/')
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.isReady()
    await flushPromises()

    const chamadaMe = chamadas.find((c) => /\/auth\/me\/$/.test(c.url))
    expect(chamadaMe).toBeDefined()
    expect(chamadaMe.opcoes.headers.Authorization).toBe('Token token-de-teste')
    expect(roteador.currentRoute.value.name).toBe('inicio')
  })

  it('usuário autenticado em /login é redirecionado para /', async () => {
    simularApi({ loginOk: true, meOk: true })
    const roteador = novoRoteador('/login')

    // Simula sessão já estabelecida por um login anterior
    await servicoAuth.entrar('sintetico@teste.dev', 'senha-sintetica')
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.isReady()
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('inicio')
  })

  it('token persistido inválido é limpo do storage e / redireciona para login', async () => {
    globalThis.sessionStorage.setItem('gratiacare.token', 'token-expirado')
    simularApi({ meOk: false })
    const roteador = novoRoteador('/')
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.isReady()
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('login')
    expect(globalThis.sessionStorage.getItem('gratiacare.token')).toBeNull()
    expect(servicoAuth.obterToken()).toBeNull()
  })

  it('sair limpa o token do storage e da memória', async () => {
    const chamadas = simularApi({ loginOk: true, meOk: true })
    await servicoAuth.entrar('sintetico@teste.dev', 'senha-sintetica')
    expect(servicoAuth.obterToken()).toBe('token-de-teste')

    await servicoAuth.sair()

    expect(servicoAuth.obterToken()).toBeNull()
    expect(globalThis.sessionStorage.getItem('gratiacare.token')).toBeNull()
    const chamadaLogout = chamadas.find((c) => /\/auth\/logout\/$/.test(c.url))
    expect(chamadaLogout).toBeDefined()
    expect(chamadaLogout.opcoes.headers.Authorization).toBe('Token token-de-teste')
  })

  it('segundo submit durante o carregamento não gera requisição duplicada', async () => {
    let resolver
    vi.stubGlobal(
      'fetch',
      vi.fn(
        () =>
          new Promise((resolve) => {
            resolver = resolve
          }),
      ),
    )
    const componente = await montarLogin(novoRoteador('/login'))

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-sintetica')
    await componente.get('form').trigger('submit')
    // tentativa de reenvio enquanto a primeira ainda está em andamento
    await componente.get('form').trigger('submit')

    resolver(respostaJson(200, { token: 'token-de-teste' }))
    await flushPromises()

    const chamadasLogin = globalThis.fetch.mock.calls.filter((c) => /\/auth\/login\/$/.test(c[0]))
    expect(chamadasLogin).toHaveLength(1)
  })

  it('rotas públicas /login e /cadastro são acessíveis sem sessão', async () => {
    simularApi({ meOk: false })
    const roteador = novoRoteador('/login')
    mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.isReady()
    await flushPromises()
    expect(roteador.currentRoute.value.name).toBe('login')

    await roteador.push('/cadastro')
    await flushPromises()
    expect(roteador.currentRoute.value.name).toBe('cadastro')
  })
})

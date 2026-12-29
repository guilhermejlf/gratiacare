import Aura from '@primeuix/themes/aura'
import { flushPromises, mount } from '@vue/test-utils'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../src/App.vue'
import { servicoAuth } from '../src/modulos/autenticacao/servicoAuth'
import PaginaInicial from '../src/modulos/inicio/PaginaInicial.vue'
import { criarRoteador } from '../src/roteador'

const CONTEXTO_BASE = {
  organizacoes: [
    {
      id: 1,
      nome: 'Clínica Sintética Um',
      unidades: [
        { id: 11, nome: 'Unidade Matriz' },
        { id: 12, nome: 'Unidade Anexo' },
      ],
    },
    {
      id: 2,
      nome: 'Clínica Sintética Dois',
      unidades: [{ id: 21, nome: 'Unidade Central' }],
    },
  ],
  contexto_ativo: {
    organizacao: { id: 1, nome: 'Clínica Sintética Um' },
    unidade: { id: 11, nome: 'Unidade Matriz' },
  },
}

function respostaJson(status, corpo) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(corpo),
  }
}

function clonar(valor) {
  return JSON.parse(JSON.stringify(valor))
}

/** Stub de fetch roteado pelos endpoints reais usados na área interna. */
function simularApi({
  saudeOk = true,
  contexto = CONTEXTO_BASE,
  contextoFalha = false,
  statusPostContexto = 200,
  corpoPostContexto = null,
  loginOk = true,
} = {}) {
  const chamadas = []
  vi.stubGlobal(
    'fetch',
    vi.fn((url, opcoes = {}) => {
      chamadas.push({ url, opcoes })
      if (/\/saude\/$/.test(url)) {
        return Promise.resolve(
          saudeOk
            ? respostaJson(200, { status: 'disponivel', banco: 'conectado' })
            : respostaJson(500, { detalhe: 'erro' }),
        )
      }
      if (/\/auth\/contexto\/$/.test(url) && opcoes.method === 'POST') {
        if (statusPostContexto !== 200) {
          return Promise.resolve(respostaJson(statusPostContexto, corpoPostContexto))
        }
        if (corpoPostContexto) {
          return Promise.resolve(respostaJson(200, corpoPostContexto))
        }
        const corpo = JSON.parse(opcoes.body)
        const organizacao = contexto.organizacoes.find((item) => item.id === corpo.organizacao_id)
        const unidade = organizacao?.unidades.find((item) => item.id === corpo.unidade_id) ?? null
        return Promise.resolve(
          respostaJson(200, {
            contexto_ativo: {
              organizacao: { id: organizacao.id, nome: organizacao.nome },
              unidade: unidade && { id: unidade.id, nome: unidade.nome },
            },
          }),
        )
      }
      if (/\/auth\/contexto\/$/.test(url)) {
        if (contextoFalha) {
          return Promise.resolve(respostaJson(500, { detalhe: 'erro' }))
        }
        return Promise.resolve(respostaJson(200, clonar(contexto)))
      }
      if (/\/auth\/login\/$/.test(url)) {
        return Promise.resolve(
          loginOk
            ? respostaJson(200, { token: 'token-de-teste' })
            : respostaJson(400, { detalhe: 'Credenciais inválidas.' }),
        )
      }
      if (/\/auth\/me\/$/.test(url)) {
        return Promise.resolve(respostaJson(200, { id: 1, email: 'sintetico@teste.dev' }))
      }
      return Promise.resolve(respostaJson(404, {}))
    }),
  )
  return chamadas
}

function plugins() {
  return [[PrimeVue, { theme: { preset: Aura } }]]
}

async function montarInicial() {
  const componente = mount(PaginaInicial)
  await flushPromises()
  return componente
}

beforeEach(() => {
  globalThis.sessionStorage.clear()
  servicoAuth.limparSessao()
  globalThis.sessionStorage.setItem('gratiacare.token', 'token-de-teste')
})

afterEach(() => {
  servicoAuth.limparSessao()
  globalThis.sessionStorage.clear()
  vi.unstubAllGlobals()
})

describe('tela inicial — estado da API', () => {
  it('Tela inicial exibe o produto: a tela exibe o nome "GratiaCare"', async () => {
    simularApi()

    const componente = await montarInicial()

    expect(componente.get('h1').text()).toBe('GratiaCare')
  })

  it('Tela inicial mostra o estado da API: a tela exibe o estado retornado pelo endpoint de saúde da API', async () => {
    simularApi()

    const componente = await montarInicial()

    expect(componente.get('.estado-api').text()).toContain('disponivel')
    expect(componente.get('.estado-api').text()).toContain('conectado')
  })

  it('consulta o endpoint de saúde a partir da base configurada', async () => {
    simularApi()

    await montarInicial()

    expect(globalThis.fetch).toHaveBeenCalledWith(expect.stringMatching(/\/saude\/$/))
  })

  it('informa indisponibilidade quando a API falha', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('rede')))

    const componente = await montarInicial()

    expect(componente.get('.estado-api').text()).toContain('API indisponível')
  })

  it('informa indisponibilidade quando a API responde com erro HTTP', async () => {
    simularApi({ saudeOk: false })

    const componente = await montarInicial()

    expect(componente.get('.estado-api').text()).toContain('API indisponível')
    expect(componente.text()).not.toContain('Estado da API: disponivel')
  })

  it('exibe estado de carregamento antes da resposta da API', () => {
    vi.stubGlobal('fetch', vi.fn().mockReturnValue(new Promise(() => {})))

    const componente = mount(PaginaInicial)

    expect(componente.get('.estado-api').text()).toContain('Consultando a API...')
  })
})

describe('área interna — contexto de trabalho', () => {
  it('exibe organização e unidade do contexto ativo no cabeçalho', async () => {
    simularApi()

    const componente = await montarInicial()

    expect(componente.get('.contexto-ativo .nome-organizacao').text()).toBe('Clínica Sintética Um')
    expect(componente.get('.contexto-ativo .nome-unidade').text()).toBe('Unidade Matriz')
  })

  it('alimenta o seletor com organizações e unidades autorizadas do GET /auth/contexto/', async () => {
    const chamadas = simularApi()

    const componente = await montarInicial()

    const chamadaGet = chamadas.find((c) => /\/auth\/contexto\/$/.test(c.url) && !c.opcoes.method)
    expect(chamadaGet).toBeDefined()
    expect(chamadaGet.opcoes.headers.Authorization).toBe('Token token-de-teste')

    const seletor = componente.get('#seletor-contexto')
    expect(seletor.element.value).toBe('org:1:unidade:11')
    const textos = componente.findAll('option').map((opcao) => opcao.text())
    expect(textos).toContain('Clínica Sintética Um — Unidade Matriz')
    expect(textos).toContain('Clínica Sintética Um — Unidade Anexo')
    expect(textos).toContain('Clínica Sintética Dois — Unidade Central')
    expect(textos).toContain('Clínica Sintética Dois — Sem unidade específica')
  })

  it('alterna para outra organização via POST /auth/contexto/ e atualiza o cabeçalho', async () => {
    const chamadas = simularApi()
    const componente = await montarInicial()

    await componente.get('#seletor-contexto').setValue('org:2')
    await flushPromises()

    const chamadaPost = chamadas.find(
      (c) => /\/auth\/contexto\/$/.test(c.url) && c.opcoes.method === 'POST',
    )
    expect(chamadaPost).toBeDefined()
    expect(chamadaPost.opcoes.headers.Authorization).toBe('Token token-de-teste')
    expect(JSON.parse(chamadaPost.opcoes.body)).toEqual({ organizacao_id: 2 })
    expect(componente.get('.contexto-ativo .nome-organizacao').text()).toBe(
      'Clínica Sintética Dois',
    )
    expect(componente.get('.contexto-ativo .nome-unidade').text()).toBe('Sem unidade específica')
    expect(componente.get('.mensagem-status').text()).toContain('Contexto atualizado com sucesso.')
  })

  it('alterna para outra unidade autorizada enviando organizacao_id e unidade_id', async () => {
    const chamadas = simularApi()
    const componente = await montarInicial()

    await componente.get('#seletor-contexto').setValue('org:1:unidade:12')
    await flushPromises()

    const chamadaPost = chamadas.find(
      (c) => /\/auth\/contexto\/$/.test(c.url) && c.opcoes.method === 'POST',
    )
    expect(JSON.parse(chamadaPost.opcoes.body)).toEqual({ organizacao_id: 1, unidade_id: 12 })
    expect(componente.get('.contexto-ativo .nome-unidade').text()).toBe('Unidade Anexo')
  })

  it('exibe erro da API e restaura a seleção quando a alternância é negada', async () => {
    simularApi({
      statusPostContexto: 403,
      corpoPostContexto: { detail: 'Você não possui autorização ativa nesta unidade.' },
    })
    const componente = await montarInicial()

    await componente.get('#seletor-contexto').setValue('org:1:unidade:12')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Você não possui autorização ativa nesta unidade.',
    )
    expect(componente.get('.contexto-ativo .nome-unidade').text()).toBe('Unidade Matriz')
    expect(componente.get('#seletor-contexto').element.value).toBe('org:1:unidade:11')
  })

  it('informa quando ainda não há contexto ativo selecionado', async () => {
    simularApi({ contexto: { ...clonar(CONTEXTO_BASE), contexto_ativo: null } })

    const componente = await montarInicial()

    expect(componente.get('.contexto-ativo').text()).toContain('Nenhum contexto selecionado')
    expect(componente.get('#seletor-contexto').element.value).toBe('')
  })

  it('informa falha ao carregar o contexto sem impedir o estado da API', async () => {
    simularApi({ contextoFalha: true })

    const componente = await montarInicial()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Não foi possível carregar o contexto de trabalho.',
    )
    expect(componente.get('.estado-api').text()).toContain('disponivel')
  })

  it('após login o usuário é direcionado à área interna com o contexto carregado', async () => {
    globalThis.sessionStorage.clear()
    servicoAuth.limparSessao()
    const chamadas = simularApi()
    const roteador = criarRoteador(createMemoryHistory())
    const componente = mount(App, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await roteador.push('/login')
    await roteador.isReady()
    await flushPromises()

    await componente.get('#campo-email').setValue('sintetico@teste.dev')
    await componente.get('#campo-senha').setValue('senha-sintetica')
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('inicio')
    expect(chamadas.some((c) => /\/auth\/contexto\/$/.test(c.url) && !c.opcoes.method)).toBe(true)
    expect(componente.get('.contexto-ativo .nome-organizacao').text()).toBe('Clínica Sintética Um')
  })
})

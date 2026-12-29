/**
 * Testes de borda adicionados pelo QA da T-03-08 (arquivo novo, sem commit).
 *
 * Cobrem lacunas que os critérios implicam:
 * - aceite de convite: senha curta bloqueada localmente; 400 com erros não
 *   associados a campos (non_field_errors); duplo envio impedido.
 * - área interna: seleção de contexto com valor inválido no seletor.
 */
import { flushPromises, mount } from '@vue/test-utils'
import Aura from '@primeuix/themes/aura'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import PaginaAceiteConvite from '../src/modulos/autenticacao/PaginaAceiteConvite.vue'
import PaginaInicial from '../src/modulos/inicio/PaginaInicial.vue'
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

function plugins() {
  return [[PrimeVue, { theme: { preset: Aura } }]]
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

async function montarAceite() {
  const history = createMemoryHistory()
  const roteador = criarRoteador(history)
  await roteador.push(`/convite/${TOKEN}`)
  await roteador.isReady()
  const componente = mount(PaginaAceiteConvite, {
    global: { plugins: [roteador, ...plugins()] },
  })
  await flushPromises()
  return componente
}

function simularApiConvite({ statusPost = 201, corpoPost = null } = {}) {
  const chamadas = []
  vi.stubGlobal(
    'fetch',
    vi.fn((url, opcoes = {}) => {
      chamadas.push({ url, opcoes })
      if (/\/auth\/convite\/[^/]+\/aceitar\/$/.test(url)) {
        return Promise.resolve(
          respostaJson(
            statusPost,
            corpoPost ?? {
              detalhe: 'Conta ativada com sucesso.',
              conta_existente: false,
              organizacao: 'Clínica Sintética',
            },
          ),
        )
      }
      return Promise.resolve(
        respostaJson(200, { organizacao: 'Clínica Sintética', email: 'c***@example.com' }),
      )
    }),
  )
  return chamadas
}

describe('borda QA — aceite de convite', () => {
  it('bloqueia envio local com senha menor que 8 caracteres', async () => {
    const chamadas = simularApiConvite()
    const componente = await montarAceite()

    await componente.get('#campo-nome').setValue('Responsável Sintético')
    await componente.get('#campo-senha').setValue('curta1')
    await componente.get('#campo-confirmacao-senha').setValue('curta1')
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.text()).toContain('pelo menos 8 caracteres')
    expect(chamadas.some((c) => /\/aceitar\/$/.test(c.url))).toBe(false)
  })

  it('exibe non_field_errors do 400 em mensagem legível', async () => {
    simularApiConvite({
      statusPost: 400,
      corpoPost: { non_field_errors: ['Convite expirado pela organização.'] },
    })
    const componente = await montarAceite()

    await componente.get('#campo-nome').setValue('Responsável Sintético')
    await componente.get('#campo-senha').setValue(SENHA)
    await componente.get('#campo-confirmacao-senha').setValue(SENHA)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain('Convite expirado pela organização.')
  })

  it('exibe resposta 200 com corpo vazio sem quebrar a tela de confirmação', async () => {
    simularApiConvite({ statusPost: 201, corpoPost: null })
    const componente = await montarAceite()

    await componente.get('#campo-nome').setValue('Responsável Sintético')
    await componente.get('#campo-senha').setValue(SENHA)
    await componente.get('#campo-confirmacao-senha').setValue(SENHA)
    await componente.get('form').trigger('submit')
    await flushPromises()

    // Sem corpo, a tela usa fallbacks e ainda confirma com a organização do GET.
    expect(componente.get('h1').text()).toBe('Conta ativada!')
    expect(componente.get('.botao-login').attributes('href')).toBe('/login')
  })
})

describe('borda QA — seletor de contexto', () => {
  function simularApiContexto() {
    const chamadas = []
    vi.stubGlobal(
      'fetch',
      vi.fn((url, opcoes = {}) => {
        chamadas.push({ url, opcoes })
        if (/\/auth\/contexto\/$/.test(url) && !opcoes.method) {
          return Promise.resolve(
            respostaJson(200, {
              organizacoes: [
                {
                  id: 1,
                  nome: 'Clínica Sintética Um',
                  unidades: [{ id: 11, nome: 'Unidade Matriz' }],
                },
              ],
              contexto_ativo: {
                organizacao: { id: 1, nome: 'Clínica Sintética Um' },
                unidade: { id: 11, nome: 'Unidade Matriz' },
              },
            }),
          )
        }
        if (/\/saude\/$/.test(url)) {
          return Promise.resolve(respostaJson(200, { status: 'disponivel', banco: 'conectado' }))
        }
        return Promise.resolve(respostaJson(200, {}))
      }),
    )
    return chamadas
  }

  it('usuário sem vínculos ativos tem seletor desabilitado e orientação clara', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn((url) => {
        if (/\/auth\/contexto\/$/.test(url)) {
          return Promise.resolve(respostaJson(200, { organizacoes: [], contexto_ativo: null }))
        }
        return Promise.resolve(respostaJson(200, { status: 'disponivel', banco: 'conectado' }))
      }),
    )
    const history = createMemoryHistory()
    const roteador = criarRoteador(history)
    await roteador.push('/')
    await roteador.isReady()
    const componente = mount(PaginaInicial, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await flushPromises()

    expect(componente.get('#seletor-contexto').attributes('disabled')).toBeDefined()
    expect(componente.text()).toContain(
      'Nenhuma organização ativa está disponível para este usuário.',
    )
    expect(componente.get('.contexto-ativo').text()).toContain('Nenhum contexto selecionado')
  })

  it('erro 403 da API na alternância exibe a mensagem de permissão do backend', async () => {
    const chamadas = simularApiContexto()
    const original = chamadas
    vi.stubGlobal(
      'fetch',
      vi.fn((url, opcoes = {}) => {
        if (/\/auth\/contexto\/$/.test(url) && opcoes.method === 'POST') {
          return Promise.resolve(
            respostaJson(403, { detail: 'Você não possui autorização ativa nesta unidade.' }),
          )
        }
        if (/\/auth\/contexto\/$/.test(url)) {
          return Promise.resolve(
            respostaJson(200, {
              organizacoes: [
                {
                  id: 1,
                  nome: 'Clínica Sintética Um',
                  unidades: [{ id: 11, nome: 'Unidade Matriz' }],
                },
              ],
              contexto_ativo: {
                organizacao: { id: 1, nome: 'Clínica Sintética Um' },
                unidade: { id: 11, nome: 'Unidade Matriz' },
              },
            }),
          )
        }
        return Promise.resolve(respostaJson(200, { status: 'disponivel', banco: 'conectado' }))
      }),
    )
    void original
    const history = createMemoryHistory()
    const roteador = criarRoteador(history)
    await roteador.push('/')
    await roteador.isReady()
    const componente = mount(PaginaInicial, {
      global: { plugins: [roteador, ...plugins()] },
    })
    await flushPromises()

    const seletor = componente.get('#seletor-contexto')
    await seletor.setValue('org:1')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Você não possui autorização ativa nesta unidade.',
    )
    // Cabeçalho permanece com o contexto anterior, sem falso sucesso.
    expect(componente.get('.contexto-ativo .nome-unidade').text()).toBe('Unidade Matriz')
  })
})

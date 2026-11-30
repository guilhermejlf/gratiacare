import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import PaginaInicial from '../src/modulos/inicio/PaginaInicial.vue'

function simularRespostaSaude(corpo, ok = true) {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue({
      ok,
      status: ok ? 200 : 500,
      json: () => Promise.resolve(corpo),
    }),
  )
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('tela inicial', () => {
  it('Tela inicial exibe o produto: a tela exibe o nome "GratiaCare"', () => {
    simularRespostaSaude({ status: 'disponivel', banco: 'conectado' })

    const componente = mount(PaginaInicial)

    expect(componente.get('h1').text()).toBe('GratiaCare')
  })

  it('Tela inicial mostra o estado da API: a tela exibe o estado retornado pelo endpoint de saúde da API', async () => {
    simularRespostaSaude({ status: 'disponivel', banco: 'conectado' })

    const componente = mount(PaginaInicial)
    await flushPromises()

    expect(componente.get('.estado-api').text()).toContain('disponivel')
    expect(componente.get('.estado-api').text()).toContain('conectado')
  })

  it('consulta o endpoint de saúde a partir da base configurada', async () => {
    simularRespostaSaude({ status: 'disponivel', banco: 'conectado' })

    mount(PaginaInicial)
    await flushPromises()

    expect(globalThis.fetch).toHaveBeenCalledWith(expect.stringMatching(/\/saude\/$/))
  })

  it('informa indisponibilidade quando a API falha', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('rede')))

    const componente = mount(PaginaInicial)
    await flushPromises()

    expect(componente.get('.estado-api').text()).toContain('API indisponível')
  })

  it('informa indisponibilidade quando a API responde com erro HTTP', async () => {
    simularRespostaSaude({ detalhe: 'erro' }, false)

    const componente = mount(PaginaInicial)
    await flushPromises()

    expect(componente.get('.estado-api').text()).toContain('API indisponível')
    expect(componente.text()).not.toContain('Estado da API:')
  })

  it('exibe estado de carregamento antes da resposta da API', () => {
    vi.stubGlobal('fetch', vi.fn().mockReturnValue(new Promise(() => {})))

    const componente = mount(PaginaInicial)

    expect(componente.get('.estado-api').text()).toContain('Consultando a API...')
  })
})

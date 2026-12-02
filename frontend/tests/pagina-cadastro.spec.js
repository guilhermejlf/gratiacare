import { flushPromises, mount } from '@vue/test-utils'
import Aura from '@primeuix/themes/aura'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import PaginaCadastro from '../src/modulos/cadastro/PaginaCadastro.vue'
import { criarRoteador } from '../src/roteador'

const CNPJ_VALIDO = '11.222.333/0001-81'
const CPF_VALIDO = '529.982.247-25'

function respostaJson(status, corpo) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(corpo),
  }
}

/** Stub de fetch roteado pelo endpoint real de cadastro público. */
function simularApi({ sucesso = true, corpoErro = null, rejeitar = false } = {}) {
  const chamadas = []
  vi.stubGlobal(
    'fetch',
    vi.fn((url, opcoes = {}) => {
      chamadas.push({ url, opcoes })
      if (rejeitar) {
        return Promise.reject(new Error('rede'))
      }
      if (/\/organizacoes\/cadastro-publico\/$/.test(url)) {
        return Promise.resolve(
          sucesso
            ? respostaJson(201, { organizacao_id: 7, unidade_id: 9 })
            : respostaJson(400, corpoErro ?? { documento: ['Já existe organização cadastrada com este documento.'] }),
        )
      }
      return Promise.resolve(respostaJson(404, {}))
    }),
  )
  return chamadas
}

function plugins() {
  return [[PrimeVue, { theme: { preset: Aura } }]]
}

async function montarCadastro() {
  const history = createMemoryHistory()
  const roteador = criarRoteador(history)
  history.push('/cadastro')
  const componente = mount(PaginaCadastro, {
    global: { plugins: [roteador, ...plugins()] },
  })
  await roteador.push('/cadastro')
  await roteador.isReady()
  await flushPromises()
  return { componente, roteador }
}

function botaoContinuar(componente) {
  return componente.findAll('button').find((botao) => botao.text().includes('Continuar'))
}

async function preencherEtapaOrganizacao(componente, { documento = CNPJ_VALIDO } = {}) {
  await componente.get('#campo-documento').setValue(documento)
  await componente.get('#campo-nome').setValue('Consultório Teste Sintético')
}

async function irParaConfirmacao(componente) {
  await preencherEtapaOrganizacao(componente)
  await botaoContinuar(componente).trigger('click')
  await componente.get('#campo-nome-unidade').setValue('Unidade Matriz Teste')
  await botaoContinuar(componente).trigger('click')
  await componente.get('#campo-nome-responsavel').setValue('Maria Sintética')
  await componente.get('#campo-email-responsavel').setValue('maria.sintetica@teste.dev')
  await botaoContinuar(componente).trigger('click')
  await flushPromises()
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('tela de cadastro — estrutura', () => {
  it('exibe os campos de organização, stepper de 4 etapas e caminho para login', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    expect(componente.get('h1').text()).toBe('Cadastre sua organização')
    expect(componente.text()).toContain(
      'Preencha os dados para iniciar seu cadastro no GratiaCare.',
    )
    expect(componente.findAll('.stepper-etapa')).toHaveLength(4)
    expect(componente.text()).toMatch(/Organização.*Unidade.*Responsável.*Confirmação/s)
    expect(componente.get('#campo-documento').exists()).toBe(true)
    expect(componente.get('#campo-nome').exists()).toBe(true)
    expect(componente.findAll('input[name="natureza"]')).toHaveLength(2)
    expect(componente.get('.link-login').attributes('href')).toBe('/login')
    expect(componente.get('img.simbolo').attributes('src')).toBe('/gratiacare-symbol-color.svg')
    expect(componente.get('.wordmark').text()).toBe('GratiaCare')
  })

  it('alterna CPF/CNPJ com rótulo, máscara e placeholder conforme a natureza', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    expect(componente.get('label[for="campo-documento"]').text()).toContain('CNPJ')
    await componente.get('#campo-documento').setValue('11222333000181')
    expect(componente.get('#campo-documento').element.value).toBe(CNPJ_VALIDO)

    const radioAutonomo = componente
      .findAll('input[name="natureza"]')
      .find((radio) => radio.attributes('value') === 'autonomo')
    await radioAutonomo.setValue()

    expect(componente.get('label[for="campo-documento"]').text()).toContain('CPF')
    expect(componente.get('#campo-documento').attributes('placeholder')).toBe('000.000.000-00')
    await componente.get('#campo-documento').setValue('52998224725')
    expect(componente.get('#campo-documento').element.value).toBe(CPF_VALIDO)
  })
})

describe('tela de cadastro — validação por etapa', () => {
  it('não avança com campos obrigatórios vazios e exibe mensagens nos campos', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await componente.get('#campo-nome').setValue('Nome Digitado Preservado')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()

    expect(componente.findAll('.erro-campo').length).toBeGreaterThan(0)
    expect(componente.findAll('.stepper-etapa')[0].classes()).toContain('ativa')
    expect(componente.get('#campo-nome').element.value).toBe('Nome Digitado Preservado')
    expect(globalThis.fetch).not.toHaveBeenCalled()
  })

  it('rejeita documento inválido e preserva o que foi digitado', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await componente.get('#campo-documento').setValue('12345678000100')
    await componente.get('#campo-nome').setValue('Consultório Teste Sintético')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()

    expect(componente.get('.erro-campo').text()).toContain('CNPJ válido')
    expect(componente.findAll('.stepper-etapa')[0].classes()).toContain('ativa')
    expect(componente.get('#campo-documento').element.value).toContain('12.345.678/0001-00')
  })

  it('avança somente com a etapa válida e volta preservando os dados', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await preencherEtapaOrganizacao(componente)
    await botaoContinuar(componente).trigger('click')
    await flushPromises()
    expect(componente.findAll('.stepper-etapa')[1].classes()).toContain('ativa')

    // etapa 2 inválida: não avança
    await botaoContinuar(componente).trigger('click')
    await flushPromises()
    expect(componente.findAll('.stepper-etapa')[1].classes()).toContain('ativa')
    expect(componente.get('.erro-campo').text()).toContain('nome da unidade')

    await componente.get('#campo-nome-unidade').setValue('Unidade Matriz Teste')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()
    expect(componente.findAll('.stepper-etapa')[2].classes()).toContain('ativa')

    // voltar preserva dados digitados nas etapas anteriores
    await componente.get('.botao-voltar').trigger('click')
    await componente.get('.botao-voltar').trigger('click')
    await flushPromises()
    expect(componente.findAll('.stepper-etapa')[0].classes()).toContain('ativa')
    expect(componente.get('#campo-documento').element.value).toBe(CNPJ_VALIDO)
    expect(componente.get('#campo-nome').element.value).toBe('Consultório Teste Sintético')
  })

  it('rejeita CPF inválido quando a natureza é profissional autônomo', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    const radioAutonomo = componente
      .findAll('input[name="natureza"]')
      .find((radio) => radio.attributes('value') === 'autonomo')
    await radioAutonomo.setValue()

    await componente.get('#campo-documento').setValue('11144477700') // DV inválido
    await componente.get('#campo-nome').setValue('Consultório Autônomo Teste')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()

    expect(componente.get('.erro-campo').text()).toContain('CPF válido')
    expect(componente.findAll('.stepper-etapa')[0].classes()).toContain('ativa')
    expect(globalThis.fetch).not.toHaveBeenCalled()
  })

  it('aceita CPF válido para autônomo e envia natureza autonomo no payload', async () => {
    const chamadas = simularApi()
    const { componente } = await montarCadastro()

    const radioAutonomo = componente
      .findAll('input[name="natureza"]')
      .find((radio) => radio.attributes('value') === 'autonomo')
    await radioAutonomo.setValue()

    await componente.get('#campo-documento').setValue('52998224725')
    await componente.get('#campo-nome').setValue('Consultório Autônomo Teste')
    await botaoContinuar(componente).trigger('click')
    await componente.get('#campo-nome-unidade').setValue('Consultório Único')
    await botaoContinuar(componente).trigger('click')
    await componente.get('#campo-nome-responsavel').setValue('João Sintético')
    await componente.get('#campo-email-responsavel').setValue('joao.sintetico@teste.dev')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()

    expect(componente.get('.resumo').text()).toContain('Profissional autônomo')
    await componente.get('form').trigger('submit')
    await flushPromises()

    const chamada = chamadas.find((c) => /\/organizacoes\/cadastro-publico\/$/.test(c.url))
    expect(JSON.parse(chamada.opcoes.body)).toEqual({
      natureza: 'autonomo',
      documento: CPF_VALIDO,
      nome: 'Consultório Autônomo Teste',
      nome_unidade: 'Consultório Único',
      nome_responsavel: 'João Sintético',
      email_responsavel: 'joao.sintetico@teste.dev',
    })
    expect(componente.text()).toContain('Cadastro enviado!')
  })

  it('rejeita e-mail inválido na etapa do responsável', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await preencherEtapaOrganizacao(componente)
    await botaoContinuar(componente).trigger('click')
    await componente.get('#campo-nome-unidade').setValue('Unidade Matriz Teste')
    await botaoContinuar(componente).trigger('click')
    await componente.get('#campo-nome-responsavel').setValue('Maria Sintética')
    await componente.get('#campo-email-responsavel').setValue('email-invalido')
    await botaoContinuar(componente).trigger('click')
    await flushPromises()

    expect(componente.get('.erro-campo').text()).toContain('e-mail válido')
    expect(componente.findAll('.stepper-etapa')[2].classes()).toContain('ativa')
  })
})

describe('tela de cadastro — envio', () => {
  it('exibe o resumo na etapa 4 e envia o payload real, mostrando a confirmação', async () => {
    const chamadas = simularApi()
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)

    expect(componente.findAll('.stepper-etapa')[3].classes()).toContain('ativa')
    const resumo = componente.get('.resumo').text()
    expect(resumo).toContain('Pessoa jurídica')
    expect(resumo).toContain(CNPJ_VALIDO)
    expect(resumo).toContain('Consultório Teste Sintético')
    expect(resumo).toContain('Unidade Matriz Teste')
    expect(resumo).toContain('Maria Sintética')
    expect(resumo).toContain('maria.sintetica@teste.dev')

    await componente.get('form').trigger('submit')
    await flushPromises()

    const chamada = chamadas.find((c) => /\/organizacoes\/cadastro-publico\/$/.test(c.url))
    expect(chamada).toBeDefined()
    expect(chamada.opcoes.method).toBe('POST')
    expect(JSON.parse(chamada.opcoes.body)).toEqual({
      natureza: 'juridica',
      documento: CNPJ_VALIDO,
      nome: 'Consultório Teste Sintético',
      nome_unidade: 'Unidade Matriz Teste',
      nome_responsavel: 'Maria Sintética',
      email_responsavel: 'maria.sintetica@teste.dev',
    })

    expect(componente.text()).toContain('Cadastro enviado! Você receberá um convite por e-mail.')
    expect(componente.get('.link-login').attributes('href')).toBe('/login')
  })

  it('exibe erro de documento duplicado e preserva o formulário', async () => {
    simularApi({
      sucesso: false,
      corpoErro: { documento: ['Já existe organização cadastrada com este documento.'] },
    })
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Já existe organização cadastrada com este documento.',
    )
    // formulário preservado: voltar à etapa 1 mantém os dados
    await componente.get('.botao-voltar').trigger('click')
    await componente.get('.botao-voltar').trigger('click')
    await componente.get('.botao-voltar').trigger('click')
    await flushPromises()
    expect(componente.get('#campo-documento').element.value).toBe(CNPJ_VALIDO)
    expect(componente.get('#campo-nome').element.value).toBe('Consultório Teste Sintético')
  })

  it('informa falha de comunicação sem perder os dados', async () => {
    simularApi({ rejeitar: true })
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain(
      'Não foi possível conectar ao servidor.',
    )
    expect(componente.text()).not.toContain('Cadastro enviado!')
  })

  it('exibe mensagem de erro 400 com formato {"detail": [...]}', async () => {
    simularApi({
      sucesso: false,
      corpoErro: { detail: ['Organização já cadastrada.'] },
    })
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)
    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(componente.get('.mensagem-erro').text()).toContain('Organização já cadastrada.')
    expect(componente.text()).not.toContain('Cadastro enviado!')
  })

  it('voltar da etapa de confirmação preserva os dados do responsável', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)
    expect(componente.findAll('.stepper-etapa')[3].classes()).toContain('ativa')

    await componente.get('.botao-voltar').trigger('click')
    await flushPromises()

    expect(componente.findAll('.stepper-etapa')[2].classes()).toContain('ativa')
    expect(componente.get('#campo-nome-responsavel').element.value).toBe('Maria Sintética')
    expect(componente.get('#campo-email-responsavel').element.value).toBe(
      'maria.sintetica@teste.dev',
    )
  })

  it('não dispara envio fora da etapa de confirmação', async () => {
    simularApi()
    const { componente } = await montarCadastro()

    await componente.get('form').trigger('submit')
    await flushPromises()

    expect(globalThis.fetch).not.toHaveBeenCalled()
  })

  it('bloqueia envio duplicado durante a requisição', async () => {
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
    const { componente } = await montarCadastro()

    await irParaConfirmacao(componente)
    await componente.get('form').trigger('submit')

    const botao = componente.get('button[type="submit"]')
    expect(botao.element.disabled).toBe(true)
    await componente.get('form').trigger('submit')

    resolver(respostaJson(201, { organizacao_id: 7, unidade_id: 9 }))
    await flushPromises()

    const chamadasCadastro = globalThis.fetch.mock.calls.filter((c) =>
      /\/organizacoes\/cadastro-publico\/$/.test(c[0]),
    )
    expect(chamadasCadastro).toHaveLength(1)
  })
})

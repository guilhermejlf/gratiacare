import { mount } from '@vue/test-utils'
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { afterEach, describe, expect, it, vi } from 'vitest'
import PaginaInicial from '../src/modulos/inicio/PaginaInicial.vue'
import temaGratiaCare from '../src/styles/primevue-theme'

const diretorioTestes = dirname(fileURLToPath(import.meta.url))
const diretorioSrc = join(diretorioTestes, '..', 'src')
const tokensCss = readFileSync(join(diretorioSrc, 'styles', 'tokens.css'), 'utf8')
const tipografiaCss = readFileSync(join(diretorioSrc, 'styles', 'typography.css'), 'utf8')

function valorToken(nome) {
  const expressao = new RegExp(`${nome}\\s*:\\s*([^;]+);`)
  return tokensCss.match(expressao)?.[1].trim()
}

function listarArquivos(diretorio) {
  return readdirSync(diretorio).flatMap((entrada) => {
    const caminho = join(diretorio, entrada)
    if (statSync(caminho).isDirectory()) {
      return listarArquivos(caminho)
    }
    return [caminho]
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('design system', () => {
  it('define os tokens oficiais de cor, espaçamento e raio', () => {
    const valoresEsperados = {
      '--gc-azul-institucional': '#10264B',
      '--gc-teal-principal': '#008C9A',
      '--gc-teal-claro': '#43C3D1',
      '--gc-azul-secundario': '#24466D',
      '--gc-fundo': '#F3F7FA',
      '--gc-superficie': '#FFFFFF',
      '--gc-borda': '#DCE5ED',
      '--gc-texto-principal': '#24364B',
      '--gc-texto-secundario': '#64748B',
      '--gc-desabilitado': '#A8B4C2',
      '--gc-sucesso': '#16A36A',
      '--gc-atencao': '#E9A23B',
      '--gc-erro': '#D94B4B',
      '--gc-informacao': '#2785C7',
      '--gc-espacamento-xs': '4px',
      '--gc-espacamento-sm': '8px',
      '--gc-espacamento-md': '12px',
      '--gc-espacamento-lg': '16px',
      '--gc-espacamento-xl': '24px',
      '--gc-espacamento-2xl': '32px',
      '--gc-espacamento-3xl': '48px',
      '--gc-espacamento-4xl': '64px',
      '--gc-raio-sm': '8px',
      '--gc-raio-md': '12px',
      '--gc-raio-lg': '16px',
    }

    for (const [nome, valorEsperado] of Object.entries(valoresEsperados)) {
      expect(valorToken(nome)).toBe(valorEsperado)
    }
  })

  it('aplica a hierarquia tipográfica ao título da tela inicial', () => {
    vi.stubGlobal('fetch', vi.fn().mockReturnValue(new Promise(() => {})))
    const estilo = globalThis.document.createElement('style')
    estilo.textContent = `${tokensCss}\n${tipografiaCss}`
    globalThis.document.head.appendChild(estilo)

    const componente = mount(PaginaInicial, { attachTo: globalThis.document.body })
    const titulo = componente.get('h1').element
    const estiloComputado = globalThis.getComputedStyle(titulo)

    expect(estiloComputado.fontFamily).toContain('Manrope')
    expect(estiloComputado.fontSize).toBe('32px')
    expect(estiloComputado.fontWeight).toBe('700')
  })

  it('usa o teal oficial como cor primária do preset do PrimeVue', () => {
    expect(temaGratiaCare.semantic.primary[500]).toBe('var(--gc-teal-principal)')
    expect(temaGratiaCare.semantic.colorScheme.light.primary.color).toBe('{primary.500}')
  })

  it('não permite hexadecimal de cor fora de styles/tokens.css', () => {
    const expressaoHexadecimal =
      /#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/
    const arquivosComHexadecimal = listarArquivos(diretorioSrc)
      .filter((arquivo) => !arquivo.replaceAll('\\', '/').endsWith('/styles/tokens.css'))
      .filter((arquivo) => expressaoHexadecimal.test(readFileSync(arquivo, 'utf8')))

    expect(arquivosComHexadecimal).toEqual([])
  })

  it('a varredura de hexadecimal não é vacuosa e detecta hex real', () => {
    const caminhos = listarArquivos(diretorioSrc).map((arquivo) =>
      arquivo.replaceAll('\\', '/'),
    )

    expect(caminhos.some((caminho) => caminho.endsWith('/App.vue'))).toBe(true)
    expect(caminhos.some((caminho) => caminho.endsWith('/styles/tokens.css'))).toBe(true)
    expect(
      caminhos.some((caminho) =>
        caminho.endsWith('/modulos/inicio/PaginaInicial.vue'),
      ),
    ).toBe(true)

    const expressaoHexadecimal =
      /#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/
    expect(expressaoHexadecimal.test('.erro { color: #B91C1C; }')).toBe(true)
    expect(expressaoHexadecimal.test('.erro { color: var(--gc-erro); }')).toBe(false)
  })
})

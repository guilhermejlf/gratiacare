import Aura from '@primeuix/themes/aura'
import { flushPromises, mount } from '@vue/test-utils'
import PrimeVue from 'primevue/config'
import { describe, expect, it } from 'vitest'
import App from '../src/App.vue'

function montarComponente() {
  return mount(App, {
    global: {
      plugins: [
        [
          PrimeVue,
          {
            theme: {
              preset: Aura,
            },
          },
        ],
      ],
    },
  })
}

describe('componente inicial', () => {
  it('renderiza o conteúdo inicial em português', () => {
    const componente = montarComponente()

    expect(componente.get('h1').text()).toBe('GratiaCare')
    expect(componente.text()).toContain('Esqueleto do frontend em Vue 3')
  })

  it('mantém o botão desabilitado quando o nome está vazio', () => {
    const componente = montarComponente()

    expect(componente.get('button').element.disabled).toBe(true)
  })

  it('mantém o botão desabilitado com nome abaixo do mínimo', async () => {
    const componente = montarComponente()

    await componente.get('input').setValue('ab')
    await flushPromises()

    expect(componente.get('button').element.disabled).toBe(true)
  })

  it('habilita o botão quando o nome atinge o mínimo', async () => {
    const componente = montarComponente()

    await componente.get('input').setValue('abc')
    await flushPromises()

    expect(componente.get('button').element.disabled).toBe(false)
  })

  it('mantém o botão desabilitado quando o nome tem só espaços', async () => {
    const componente = montarComponente()

    await componente.get('input').setValue('   ')
    await flushPromises()

    expect(componente.get('button').element.disabled).toBe(true)
  })
})

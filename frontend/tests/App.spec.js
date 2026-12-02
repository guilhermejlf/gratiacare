import Aura from '@primeuix/themes/aura'
import { flushPromises, mount } from '@vue/test-utils'
import PrimeVue from 'primevue/config'
import { createMemoryHistory } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../src/App.vue'
import { servicoAuth } from '../src/modulos/autenticacao/servicoAuth'
import { criarRoteador } from '../src/roteador'

beforeEach(() => {
  globalThis.sessionStorage.clear()
  servicoAuth.limparSessao()
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('sem rede')))
})

afterEach(() => {
  servicoAuth.limparSessao()
  globalThis.sessionStorage.clear()
  vi.unstubAllGlobals()
})

describe('componente raiz', () => {
  it('renderiza a rota atual via RouterView', async () => {
    const roteador = criarRoteador(createMemoryHistory())
    mount(App, {
      global: {
        plugins: [roteador, [PrimeVue, { theme: { preset: Aura } }]],
      },
    })
    await roteador.push('/login')
    await roteador.isReady()
    await flushPromises()

    expect(roteador.currentRoute.value.name).toBe('login')
  })
})

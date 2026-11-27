import Aura from '@primeuix/themes/aura'
import PrimeVue from 'primevue/config'
import { createApp } from 'vue'
import App from './App.vue'
import { armazem } from './armazem'

const aplicacao = createApp(App)

aplicacao.use(armazem)
aplicacao.use(PrimeVue, {
  theme: {
    preset: Aura,
  },
})
aplicacao.mount('#app')

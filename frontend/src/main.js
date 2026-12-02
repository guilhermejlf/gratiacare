import '@fontsource/inter/latin-400.css'
import '@fontsource/inter/latin-500.css'
import '@fontsource/inter/latin-600.css'
import '@fontsource/inter/latin-700.css'
import '@fontsource/manrope/latin-400.css'
import '@fontsource/manrope/latin-500.css'
import '@fontsource/manrope/latin-600.css'
import '@fontsource/manrope/latin-700.css'
import PrimeVue from 'primevue/config'
import { createApp } from 'vue'
import App from './App.vue'
import { armazem } from './armazem'
import { roteador } from './roteador'
import temaGratiaCare from './styles/primevue-theme'
import './styles/tokens.css'
import './styles/typography.css'
import './styles/global.css'

const aplicacao = createApp(App)

aplicacao.use(armazem)
aplicacao.use(roteador)
aplicacao.use(PrimeVue, {
  theme: {
    preset: temaGratiaCare,
  },
})
aplicacao.mount('#app')

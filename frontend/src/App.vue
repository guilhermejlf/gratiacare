<template>
  <main class="conteudo-inicial">
    <PaginaInicial />
    <p>Esqueleto do frontend em Vue 3.</p>

    <form class="formulario-inicial" @submit.prevent>
      <label for="nome-demonstracao">Nome de demonstração</label>
      <input
        id="nome-demonstracao"
        v-model.trim="nomeDemonstracao"
        type="text"
        autocomplete="off"
      />
      <small>Use apenas dados sintéticos.</small>
      <Botao type="submit" label="Continuar" :disabled="validacao.$invalid" />
    </form>
  </main>
</template>

<script setup>
import useVuelidate from '@vuelidate/core'
import { minLength, required } from '@vuelidate/validators'
import Botao from 'primevue/button'
import { computed, ref } from 'vue'
import PaginaInicial from './modulos/inicio/PaginaInicial.vue'

const nomeDemonstracao = ref('')
const regras = computed(() => ({
  nomeDemonstracao: {
    required,
    minLength: minLength(3),
  },
}))
const validacao = useVuelidate(regras, { nomeDemonstracao })
</script>

<style scoped>
.conteudo-inicial {
  display: grid;
  gap: var(--gc-espacamento-lg);
  margin: var(--gc-espacamento-3xl) auto;
  max-width: 32rem;
  padding: 0 var(--gc-espacamento-lg);
}

.formulario-inicial {
  display: grid;
  gap: var(--gc-espacamento-md);
}

.formulario-inicial input {
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
  padding: var(--gc-espacamento-sm) var(--gc-espacamento-md);
}
</style>

<template>
  <section class="pagina-inicial">
    <h1>GratiaCare</h1>
    <p v-if="carregando" class="estado-api">Consultando a API...</p>
    <p v-else-if="erro" class="estado-api estado-api-erro">API indisponível</p>
    <p v-else class="estado-api">
      Estado da API: {{ estado.status }} — banco {{ estado.banco }}
    </p>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { buscarSaude } from './servicoApi'

const estado = ref(null)
const carregando = ref(true)
const erro = ref(false)

onMounted(async () => {
  try {
    estado.value = await buscarSaude()
  } catch {
    erro.value = true
  } finally {
    carregando.value = false
  }
})
</script>

<style scoped>
.pagina-inicial {
  display: grid;
  gap: var(--gc-espacamento-sm);
}

.estado-api-erro {
  color: var(--gc-erro);
}
</style>

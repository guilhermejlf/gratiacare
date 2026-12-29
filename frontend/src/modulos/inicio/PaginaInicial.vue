<template>
  <section class="pagina-inicial">
    <header class="topo-interno">
      <div class="marca-interna">
        <img class="simbolo" :src="urlSimboloMarca" alt="" aria-hidden="true" />
        <h1>GratiaCare</h1>
      </div>

      <div class="contexto-ativo" aria-live="polite">
        <span class="rotulo-contexto">Contexto ativo</span>
        <template v-if="carregandoContexto">
          <strong>Carregando contexto...</strong>
        </template>
        <template v-else-if="contextoAtivo">
          <strong class="nome-organizacao">{{ contextoAtivo.organizacao.nome }}</strong>
          <span class="nome-unidade">
            {{ contextoAtivo.unidade?.nome ?? 'Sem unidade específica' }}
          </span>
        </template>
        <template v-else>
          <strong>Nenhum contexto selecionado</strong>
          <span class="nome-unidade">Escolha uma organização para começar.</span>
        </template>
      </div>
    </header>

    <section class="cartao-contexto" aria-labelledby="titulo-contexto">
      <div class="texto-contexto">
        <h2 id="titulo-contexto">Organização e unidade</h2>
        <p>Alterne entre as organizações e unidades às quais você possui acesso.</p>
      </div>

      <div class="campo-seletor">
        <label for="seletor-contexto">Selecionar contexto</label>
        <select
          id="seletor-contexto"
          v-model="valorSelecionado"
          :disabled="carregandoContexto || selecionando || organizacoes.length === 0"
          @change="alternarContexto"
        >
          <option value="" disabled>Selecione uma organização ou unidade</option>
          <optgroup
            v-for="organizacao in organizacoes"
            :key="organizacao.id"
            :label="organizacao.nome"
          >
            <option :value="valorOpcao(organizacao.id, null)">
              {{ organizacao.nome }} — Sem unidade específica
            </option>
            <option
              v-for="unidade in organizacao.unidades"
              :key="unidade.id"
              :value="valorOpcao(organizacao.id, unidade.id)"
            >
              {{ organizacao.nome }} — {{ unidade.nome }}
            </option>
          </optgroup>
        </select>
      </div>

      <p v-if="erroContexto" class="mensagem-erro" role="alert">{{ erroContexto }}</p>
      <p v-else-if="selecionando" class="mensagem-status" role="status">Alternando contexto...</p>
      <p v-else-if="mensagemContexto" class="mensagem-status" role="status">
        {{ mensagemContexto }}
      </p>
      <p v-else-if="!carregandoContexto && organizacoes.length === 0" class="mensagem-status">
        Nenhuma organização ativa está disponível para este usuário.
      </p>
    </section>

    <section class="cartao-saude" aria-label="Estado da API">
      <h2>Estado da API</h2>
      <p v-if="carregando" class="estado-api">Consultando a API...</p>
      <p v-else-if="erro" class="estado-api estado-api-erro">API indisponível</p>
      <p v-else class="estado-api">Estado da API: {{ estado.status }} — banco {{ estado.banco }}</p>
    </section>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ErroContexto, servicoAuth } from '../autenticacao/servicoAuth'
import { buscarSaude } from './servicoApi'

// Servido de public/ — o SVG da marca carrega os hex da identidade visual.
const urlSimboloMarca = '/gratiacare-symbol-color.svg'

const estado = ref(null)
const carregando = ref(true)
const erro = ref(false)

const organizacoes = ref([])
const contextoAtivo = ref(null)
const valorSelecionado = ref('')
const carregandoContexto = ref(true)
const selecionando = ref(false)
const erroContexto = ref('')
const mensagemContexto = ref('')

function valorOpcao(organizacaoId, unidadeId) {
  return unidadeId === null || unidadeId === undefined
    ? `org:${organizacaoId}`
    : `org:${organizacaoId}:unidade:${unidadeId}`
}

function valorDoContexto(contexto) {
  if (!contexto?.organizacao) {
    return ''
  }
  return valorOpcao(contexto.organizacao.id, contexto.unidade?.id ?? null)
}

function interpretarValor(valor) {
  const partes = valor.split(':')
  const organizacaoId = Number(partes[1])
  const unidadeId = partes[2] === 'unidade' ? Number(partes[3]) : null
  if (partes[0] !== 'org' || !Number.isInteger(organizacaoId) || organizacaoId < 1) {
    return null
  }
  if (unidadeId !== null && (!Number.isInteger(unidadeId) || unidadeId < 1)) {
    return null
  }
  return { organizacaoId, unidadeId }
}

async function carregarContexto() {
  carregandoContexto.value = true
  erroContexto.value = ''
  try {
    const dados = await servicoAuth.listarContexto()
    organizacoes.value = Array.isArray(dados?.organizacoes) ? dados.organizacoes : []
    contextoAtivo.value = dados?.contexto_ativo ?? null
    valorSelecionado.value = valorDoContexto(contextoAtivo.value)
  } catch {
    erroContexto.value = 'Não foi possível carregar o contexto de trabalho.'
  } finally {
    carregandoContexto.value = false
  }
}

async function alternarContexto() {
  if (selecionando.value) {
    return
  }
  const selecao = interpretarValor(valorSelecionado.value)
  if (selecao === null) {
    erroContexto.value = 'Seleção de contexto inválida.'
    return
  }
  selecionando.value = true
  erroContexto.value = ''
  mensagemContexto.value = ''
  try {
    const resposta = await servicoAuth.selecionarContexto(selecao.organizacaoId, selecao.unidadeId)
    contextoAtivo.value = resposta?.contexto_ativo ?? null
    valorSelecionado.value = valorDoContexto(contextoAtivo.value)
    mensagemContexto.value = 'Contexto atualizado com sucesso.'
  } catch (erro) {
    valorSelecionado.value = valorDoContexto(contextoAtivo.value)
    erroContexto.value =
      erro instanceof ErroContexto
        ? erro.message
        : 'Não foi possível alternar o contexto. Tente novamente.'
  } finally {
    selecionando.value = false
  }
}

async function carregarSaude() {
  try {
    estado.value = await buscarSaude()
  } catch {
    erro.value = true
  } finally {
    carregando.value = false
  }
}

onMounted(() => {
  carregarSaude()
  carregarContexto()
})
</script>

<style scoped>
.pagina-inicial {
  display: grid;
  gap: var(--gc-espacamento-xl);
  min-height: 100vh;
  padding: var(--gc-espacamento-xl);
  background: var(--gc-fundo);
}

.topo-interno {
  display: flex;
  gap: var(--gc-espacamento-lg);
  align-items: center;
  justify-content: space-between;
  padding: var(--gc-espacamento-lg) var(--gc-espacamento-xl);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-card);
}

.marca-interna {
  display: flex;
  gap: var(--gc-espacamento-md);
  align-items: center;
}

.marca-interna h1 {
  margin: 0;
  color: var(--gc-azul-institucional);
}

.simbolo {
  width: 2.5rem;
  height: auto;
}

.contexto-ativo {
  display: grid;
  gap: var(--gc-espacamento-xs);
  min-width: min(22rem, 100%);
  text-align: right;
}

.rotulo-contexto {
  color: var(--gc-texto-secundario);
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.nome-organizacao {
  color: var(--gc-azul-institucional);
}

.nome-unidade {
  color: var(--gc-texto-secundario);
  font-size: 0.875rem;
}

.cartao-contexto,
.cartao-saude {
  display: grid;
  gap: var(--gc-espacamento-md);
  align-content: start;
  padding: var(--gc-espacamento-xl);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-card);
}

.texto-contexto h2,
.cartao-saude h2 {
  margin: 0;
  color: var(--gc-azul-institucional);
}

.texto-contexto p {
  margin: var(--gc-espacamento-xs) 0 0;
  color: var(--gc-texto-secundario);
}

.campo-seletor {
  display: grid;
  gap: var(--gc-espacamento-xs);
  max-width: 34rem;
}

.campo-seletor label {
  font-size: 0.875rem;
  font-weight: 500;
}

.campo-seletor select {
  width: 100%;
  min-height: 3rem;
  padding: 0 var(--gc-espacamento-md);
  font: inherit;
  color: var(--gc-texto-principal);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
}

.campo-seletor select:focus {
  border-color: var(--gc-teal-principal);
  outline: none;
}

.campo-seletor select:disabled {
  color: var(--gc-desabilitado);
  background: var(--gc-fundo);
}

.mensagem-erro,
.mensagem-status {
  margin: 0;
  padding: var(--gc-espacamento-md);
  font-size: 0.875rem;
  border-radius: var(--gc-raio-campo);
}

.mensagem-erro {
  color: var(--gc-erro);
  background: color-mix(in srgb, var(--gc-erro) 8%, transparent);
  border: 1px solid var(--gc-erro);
}

.mensagem-status {
  color: var(--gc-texto-secundario);
  background: var(--gc-fundo);
  border: 1px solid var(--gc-borda);
}

.estado-api {
  margin: 0;
}

.estado-api-erro {
  color: var(--gc-erro);
}

@media (max-width: 48rem) {
  .pagina-inicial {
    padding: var(--gc-espacamento-md);
  }

  .topo-interno {
    align-items: flex-start;
    flex-direction: column;
  }

  .contexto-ativo {
    width: 100%;
    text-align: left;
  }
}
</style>

<template>
  <main class="pagina-cadastro">
    <section class="area-marca">
      <div class="marca-conteudo">
        <img class="simbolo" :src="urlSimboloMarca" alt="" aria-hidden="true" />
        <p class="wordmark" aria-label="GratiaCare">
          <span class="wordmark-gratia">Gratia</span><span class="wordmark-care">Care</span>
        </p>
        <p class="slogan">Onde a tecnologia encontra o cuidado.</p>
      </div>
      <svg
        class="grafismo"
        viewBox="0 0 560 180"
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <path
          d="M0 180 C120 90 260 55 560 95 L560 180 Z"
          fill="var(--gc-teal-claro)"
          opacity="0.14"
        />
        <path
          d="M0 180 C170 110 340 70 560 130 L560 180 Z"
          fill="var(--gc-teal-claro)"
          opacity="0.1"
        />
      </svg>
    </section>

    <section class="area-formulario">
      <div v-if="enviado" class="cartao-cadastro cartao-sucesso">
        <h1 class="titulo">Cadastro enviado!</h1>
        <p class="auxiliar" role="status">
          Cadastro enviado! Você receberá um convite por e-mail.
        </p>
        <p class="texto-login">
          Já tenho acesso?
          <RouterLink class="link-login" to="/login"> Entrar </RouterLink>
        </p>
      </div>

      <form v-else class="cartao-cadastro" novalidate @submit.prevent="confirmar">
        <h1 class="titulo">Cadastre sua organização</h1>
        <p class="auxiliar">Preencha os dados para iniciar seu cadastro no GratiaCare.</p>

        <ol class="stepper" aria-label="Etapas do cadastro">
          <li
            v-for="(etapa, indice) in etapas"
            :key="etapa.rotulo"
            class="stepper-etapa"
            :class="{
              ativa: indice === etapaAtual,
              concluida: indice < etapaAtual,
            }"
            :aria-current="indice === etapaAtual ? 'step' : undefined"
          >
            <span class="stepper-circulo" aria-hidden="true">
              <svg v-if="indice < etapaAtual" viewBox="0 0 24 24">
                <path d="m5 13 4 4L19 7" />
              </svg>
              <template v-else>{{ indice + 1 }}</template>
            </span>
            <span class="stepper-rotulo">{{ etapa.rotulo }}</span>
          </li>
        </ol>

        <fieldset v-if="etapaAtual === 0" class="etapa">
          <legend class="sr-only">Organização</legend>

          <div class="campo">
            <span id="rotulo-natureza" class="rotulo-grupo">
              Natureza contratual <span class="obrigatorio" aria-hidden="true">*</span>
            </span>
            <div class="radio-cards" role="radiogroup" aria-labelledby="rotulo-natureza">
              <label
                v-for="opcao in opcoesNatureza"
                :key="opcao.valor"
                class="radio-card"
                :class="{ selecionado: formulario.natureza === opcao.valor }"
              >
                <input
                  v-model="formulario.natureza"
                  type="radio"
                  name="natureza"
                  :value="opcao.valor"
                  :disabled="carregando"
                />
                <span class="radio-card-texto">{{ opcao.rotulo }}</span>
              </label>
            </div>
          </div>

          <div class="campo">
            <label for="campo-documento">
              {{ rotuloDocumento }} <span class="obrigatorio" aria-hidden="true">*</span>
            </label>
            <div class="campo-entrada">
              <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
                <rect x="3" y="4" width="18" height="16" rx="2" />
                <path d="M7 9h4M7 13h10M7 17h7" />
              </svg>
              <input
                id="campo-documento"
                :value="formulario.documento"
                type="text"
                inputmode="numeric"
                autocomplete="off"
                :placeholder="placeholderDocumento"
                :disabled="carregando"
                @input="aoDigitarDocumento"
                @blur="validacao.documento.$touch()"
              />
            </div>
            <small v-if="validacao.documento.$error" class="erro-campo">
              {{ mensagemDocumento }}
            </small>
          </div>

          <div class="campo">
            <label for="campo-nome">
              Nome da organização <span class="obrigatorio" aria-hidden="true">*</span>
            </label>
            <div class="campo-entrada">
              <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M3 21h18M5 21V7l7-4 7 4v14" />
                <path d="M9 9h1m4 0h1M9 13h1m4 0h1M9 17h1m4 0h1" />
              </svg>
              <input
                id="campo-nome"
                v-model.trim="formulario.nome"
                type="text"
                autocomplete="organization"
                placeholder="Ex.: Consultório Vida e Saúde"
                :disabled="carregando"
                @blur="validacao.nome.$touch()"
              />
            </div>
            <small v-if="validacao.nome.$error" class="erro-campo">
              Informe o nome da organização.
            </small>
          </div>
        </fieldset>

        <fieldset v-if="etapaAtual === 1" class="etapa">
          <legend class="sr-only">Unidade</legend>
          <div class="campo">
            <label for="campo-nome-unidade">
              Nome da unidade <span class="obrigatorio" aria-hidden="true">*</span>
            </label>
            <div class="campo-entrada">
              <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 21s-7-5.1-7-11a7 7 0 0 1 14 0c0 5.9-7 11-7 11Z" />
                <circle cx="12" cy="10" r="2.5" />
              </svg>
              <input
                id="campo-nome-unidade"
                v-model.trim="formulario.nomeUnidade"
                type="text"
                placeholder="Ex.: Unidade Matriz"
                :disabled="carregando"
                @blur="validacao.nomeUnidade.$touch()"
              />
            </div>
            <small v-if="validacao.nomeUnidade.$error" class="erro-campo">
              Informe o nome da unidade.
            </small>
          </div>
        </fieldset>

        <fieldset v-if="etapaAtual === 2" class="etapa">
          <legend class="sr-only">Responsável</legend>

          <div class="campo">
            <label for="campo-nome-responsavel">
              Nome do responsável <span class="obrigatorio" aria-hidden="true">*</span>
            </label>
            <div class="campo-entrada">
              <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="8" r="4" />
                <path d="M4 21c0-4 3.5-6.5 8-6.5s8 2.5 8 6.5" />
              </svg>
              <input
                id="campo-nome-responsavel"
                v-model.trim="formulario.nomeResponsavel"
                type="text"
                autocomplete="name"
                placeholder="Ex.: Maria Silva"
                :disabled="carregando"
                @blur="validacao.nomeResponsavel.$touch()"
              />
            </div>
            <small v-if="validacao.nomeResponsavel.$error" class="erro-campo">
              Informe o nome do responsável.
            </small>
          </div>

          <div class="campo">
            <label for="campo-email-responsavel">
              E-mail do responsável <span class="obrigatorio" aria-hidden="true">*</span>
            </label>
            <div class="campo-entrada">
              <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
                <rect x="3" y="5" width="18" height="14" rx="2" />
                <path d="m3 7 9 6 9-6" />
              </svg>
              <input
                id="campo-email-responsavel"
                v-model.trim="formulario.emailResponsavel"
                type="email"
                autocomplete="email"
                placeholder="Ex.: maria@gratiacare.com.br"
                :disabled="carregando"
                @blur="validacao.emailResponsavel.$touch()"
              />
            </div>
            <small v-if="validacao.emailResponsavel.$error" class="erro-campo">
              Informe um e-mail válido.
            </small>
          </div>
        </fieldset>

        <div v-if="etapaAtual === 3" class="etapa">
          <h2 class="subtitulo-etapa">Revise os dados antes de confirmar</h2>
          <dl class="resumo">
            <div class="resumo-item">
              <dt>Natureza contratual</dt>
              <dd>{{ rotuloNatureza }}</dd>
            </div>
            <div class="resumo-item">
              <dt>{{ rotuloDocumento }}</dt>
              <dd>{{ formulario.documento }}</dd>
            </div>
            <div class="resumo-item">
              <dt>Nome da organização</dt>
              <dd>{{ formulario.nome }}</dd>
            </div>
            <div class="resumo-item">
              <dt>Nome da unidade</dt>
              <dd>{{ formulario.nomeUnidade }}</dd>
            </div>
            <div class="resumo-item">
              <dt>Nome do responsável</dt>
              <dd>{{ formulario.nomeResponsavel }}</dd>
            </div>
            <div class="resumo-item">
              <dt>E-mail do responsável</dt>
              <dd>{{ formulario.emailResponsavel }}</dd>
            </div>
          </dl>
        </div>

        <p v-if="mensagemErro" class="mensagem-erro" role="alert">
          {{ mensagemErro }}
        </p>

        <div class="acoes">
          <button
            v-if="etapaAtual > 0"
            type="button"
            class="botao-voltar"
            :disabled="carregando"
            @click="voltar"
          >
            Voltar
          </button>
          <Botao
            v-if="etapaAtual < 3"
            type="button"
            label="Continuar"
            class="botao-continuar"
            :disabled="carregando"
            @click="avancar"
          />
          <Botao
            v-else
            type="submit"
            :label="carregando ? 'Enviando…' : 'Confirmar cadastro'"
            :loading="carregando"
            :disabled="carregando"
            class="botao-continuar"
          />
        </div>

        <p class="texto-login">
          Já tenho acesso?
          <RouterLink class="link-login" to="/login"> Entrar </RouterLink>
        </p>
      </form>
    </section>
  </main>
</template>

<script setup>
import useVuelidate from '@vuelidate/core'
import { email as regraEmail, helpers, required } from '@vuelidate/validators'
import Botao from 'primevue/button'
import { computed, reactive, ref } from 'vue'
import { ErroValidacaoCadastro, servicoCadastro } from './servicoCadastro'

// Servido de public/ — o SVG da marca carrega os hex da identidade visual.
const urlSimboloMarca = '/gratiacare-symbol-color.svg'

const etapas = [
  { rotulo: 'Organização' },
  { rotulo: 'Unidade' },
  { rotulo: 'Responsável' },
  { rotulo: 'Confirmação' },
]
const camposPorEtapa = [
  ['documento', 'nome'],
  ['nomeUnidade'],
  ['nomeResponsavel', 'emailResponsavel'],
  [],
]

const opcoesNatureza = [
  { valor: 'autonomo', rotulo: 'Profissional autônomo' },
  { valor: 'juridica', rotulo: 'Pessoa jurídica' },
]

const etapaAtual = ref(0)
const carregando = ref(false)
const enviado = ref(false)
const mensagemErro = ref('')

const formulario = reactive({
  natureza: 'juridica',
  documento: '',
  nome: '',
  nomeUnidade: '',
  nomeResponsavel: '',
  emailResponsavel: '',
})

const rotuloDocumento = computed(() =>
  formulario.natureza === 'autonomo' ? 'CPF' : 'CNPJ',
)
const placeholderDocumento = computed(() =>
  formulario.natureza === 'autonomo' ? '000.000.000-00' : '00.000.000/0000-00',
)
const rotuloNatureza = computed(
  () => opcoesNatureza.find((opcao) => opcao.valor === formulario.natureza)?.rotulo ?? '',
)

// Validação de CPF/CNPJ com dígitos verificadores — mesma regra do backend
// (apps/organizacoes/validadores.py).
function somenteDigitos(valor) {
  return valor.replaceAll(/\D/g, '')
}

function digitoVerificador(base, pesos) {
  const soma = [...base].reduce((total, numero, indice) => total + Number(numero) * pesos[indice], 0)
  const resto = soma % 11
  return resto < 2 ? 0 : 11 - resto
}

function cpfValido(documento) {
  const digitos = somenteDigitos(documento)
  if (!/^\d{11}$/.test(digitos) || new Set(digitos).size === 1) {
    return false
  }
  const primeiro = digitoVerificador(digitos.slice(0, 9), [10, 9, 8, 7, 6, 5, 4, 3, 2])
  const segundo = digitoVerificador(digitos.slice(0, 10), [11, 10, 9, 8, 7, 6, 5, 4, 3, 2])
  return digitos.slice(9) === `${primeiro}${segundo}`
}

function cnpjValido(documento) {
  const digitos = somenteDigitos(documento)
  if (!/^\d{14}$/.test(digitos) || new Set(digitos).size === 1) {
    return false
  }
  const primeiro = digitoVerificador(digitos.slice(0, 12), [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
  const segundo = digitoVerificador(digitos.slice(0, 13), [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
  return digitos.slice(12) === `${primeiro}${segundo}`
}

const documentoValido = helpers.withMessage(
  'Informe um documento válido.',
  (documento) =>
    somenteDigitos(documento).length > 0 &&
    (formulario.natureza === 'autonomo' ? cpfValido(documento) : cnpjValido(documento)),
)

const regras = computed(() => ({
  documento: { required, documentoValido },
  nome: { required },
  nomeUnidade: { required },
  nomeResponsavel: { required },
  emailResponsavel: { required, email: regraEmail },
}))
const validacao = useVuelidate(regras, formulario)

const mensagemDocumento = computed(() => {
  if (!validacao.value.documento.required.$response) {
    return `Informe o ${rotuloDocumento.value} da organização.`
  }
  return `Informe um ${rotuloDocumento.value} válido.`
})

// Máscara progressiva: mantém só dígitos e aplica o padrão CPF/CNPJ.
function formatarDocumento(digitos, natureza) {
  if (natureza === 'autonomo') {
    return digitos
      .slice(0, 11)
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d{1,2})$/, '$1-$2')
  }
  return digitos
    .slice(0, 14)
    .replace(/(\d{2})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1/$2')
    .replace(/(\d{4})(\d{1,2})$/, '$1-$2')
}

function aoDigitarDocumento(evento) {
  formulario.documento = formatarDocumento(
    somenteDigitos(evento.target.value),
    formulario.natureza,
  )
  evento.target.value = formulario.documento
}

function avancar() {
  mensagemErro.value = ''
  const campos = camposPorEtapa[etapaAtual.value]
  for (const campo of campos) {
    validacao.value[campo].$touch()
  }
  if (campos.some((campo) => validacao.value[campo].$invalid)) {
    return
  }
  etapaAtual.value += 1
}

function voltar() {
  if (carregando.value || etapaAtual.value === 0) {
    return
  }
  mensagemErro.value = ''
  etapaAtual.value -= 1
}

async function confirmar() {
  if (carregando.value || etapaAtual.value !== 3) {
    return
  }
  mensagemErro.value = ''
  validacao.value.$touch()
  if (validacao.value.$invalid) {
    return
  }
  carregando.value = true
  try {
    await servicoCadastro.cadastrar({
      natureza: formulario.natureza,
      documento: formulario.documento,
      nome: formulario.nome,
      nomeUnidade: formulario.nomeUnidade,
      nomeResponsavel: formulario.nomeResponsavel,
      emailResponsavel: formulario.emailResponsavel,
    })
    enviado.value = true
  } catch (erro) {
    if (erro instanceof ErroValidacaoCadastro) {
      mensagemErro.value = servicoCadastro.mensagemErro(erro)
    } else {
      mensagemErro.value =
        'Não foi possível conectar ao servidor. Tente novamente em instantes.'
    }
  } finally {
    carregando.value = false
  }
}
</script>

<style scoped>
.pagina-cadastro {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  min-height: 100vh;
  background: var(--gc-superficie);
}

.area-marca {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--gc-espacamento-3xl);
  overflow: hidden;
}

.marca-conteudo {
  display: grid;
  gap: var(--gc-espacamento-lg);
  justify-items: center;
  text-align: center;
}

.simbolo {
  width: 7.5rem;
  height: auto;
}

.wordmark {
  margin: 0;
  font-family: var(--gc-fonte-titulo);
  font-size: 3.25rem;
  font-weight: 700;
  letter-spacing: -0.06rem;
  line-height: 1.1;
}

.wordmark-gratia {
  color: var(--gc-azul-institucional);
}

.wordmark-care {
  color: var(--gc-teal-principal);
}

.slogan {
  margin: 0;
  color: var(--gc-texto-secundario);
  font-size: 1.125rem;
}

.grafismo {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 11rem;
}

.area-formulario {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--gc-espacamento-2xl);
  background: var(--gc-fundo);
}

.cartao-cadastro {
  display: grid;
  gap: var(--gc-espacamento-lg);
  width: min(39rem, 100%);
  padding: calc(var(--gc-espacamento-2xl) + var(--gc-espacamento-sm));
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-card);
  box-shadow:
    0 1px 2px color-mix(in srgb, var(--gc-azul-institucional) 6%, transparent),
    0 8px 32px color-mix(in srgb, var(--gc-azul-institucional) 10%, transparent);
}

.titulo {
  margin: 0;
  font-family: var(--gc-fonte-titulo);
  font-size: 1.625rem;
  font-weight: 600;
  color: var(--gc-azul-institucional);
}

.auxiliar {
  margin: calc(var(--gc-espacamento-md) * -1) 0 0;
  color: var(--gc-texto-secundario);
  font-size: 0.875rem;
}

.cartao-sucesso .auxiliar {
  margin: 0;
}

.subtitulo-etapa {
  margin: 0 0 var(--gc-espacamento-md);
  font-family: var(--gc-fonte-titulo);
  font-size: 1rem;
  font-weight: 600;
  color: var(--gc-texto-principal);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
  border: 0;
}

.stepper {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
  margin: 0;
  padding: 0;
  list-style: none;
}

.stepper-etapa {
  position: relative;
  display: grid;
  gap: var(--gc-espacamento-xs);
  justify-items: center;
  text-align: center;
}

.stepper-etapa::before,
.stepper-etapa::after {
  content: '';
  position: absolute;
  top: 1rem;
  width: 50%;
  border-top: 2px solid var(--gc-borda);
}

.stepper-etapa::before {
  left: 0;
}

.stepper-etapa::after {
  right: 0;
}

.stepper-etapa:first-child::before,
.stepper-etapa:last-child::after {
  content: none;
}

.stepper-etapa.concluida::before,
.stepper-etapa.concluida::after,
.stepper-etapa.ativa::before {
  border-top-color: var(--gc-teal-principal);
}

.stepper-circulo {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--gc-texto-secundario);
  background: var(--gc-superficie);
  border: 2px solid var(--gc-borda);
  border-radius: var(--gc-raio-circular);
}

.stepper-circulo svg {
  width: 1rem;
  height: 1rem;
  fill: none;
  stroke: currentColor;
  stroke-width: 2.25;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.stepper-etapa.ativa .stepper-circulo {
  color: var(--gc-superficie);
  background: var(--gc-teal-principal);
  border-color: var(--gc-teal-principal);
}

.stepper-etapa.concluida .stepper-circulo {
  color: var(--gc-teal-principal);
  border-color: var(--gc-teal-principal);
}

.stepper-rotulo {
  font-size: 0.75rem;
  color: var(--gc-texto-secundario);
}

.stepper-etapa.ativa .stepper-rotulo {
  font-weight: 600;
  color: var(--gc-teal-principal);
}

.etapa {
  display: grid;
  gap: var(--gc-espacamento-lg);
  margin: 0;
  padding: 0;
  border: none;
}

.campo {
  display: grid;
  gap: var(--gc-espacamento-xs);
}

.campo label,
.rotulo-grupo {
  font-size: 0.875rem;
  font-weight: 500;
}

.obrigatorio {
  color: var(--gc-erro);
}

.radio-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--gc-espacamento-md);
}

.radio-card {
  display: flex;
  align-items: center;
  gap: var(--gc-espacamento-sm);
  padding: var(--gc-espacamento-md);
  font-size: 0.875rem;
  color: var(--gc-texto-principal);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
  cursor: pointer;
}

.radio-card:focus-within {
  border-color: var(--gc-teal-principal);
}

.radio-card.selecionado {
  border-color: var(--gc-teal-principal);
  box-shadow: 0 0 0 1px var(--gc-teal-principal);
}

.radio-card input {
  accent-color: var(--gc-teal-principal);
}

.campo-entrada {
  position: relative;
  display: flex;
  align-items: center;
}

.icone-campo {
  position: absolute;
  left: var(--gc-espacamento-md);
  width: 1.125rem;
  height: 1.125rem;
  color: var(--gc-texto-secundario);
  fill: none;
  stroke: currentColor;
  stroke-width: 1.75;
  stroke-linecap: round;
  stroke-linejoin: round;
  pointer-events: none;
}

.campo-entrada input {
  width: 100%;
  height: 3rem;
  padding: 0 var(--gc-espacamento-md) 0 2.5rem;
  font: inherit;
  color: var(--gc-texto-principal);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
}

.campo-entrada input:focus {
  border-color: var(--gc-teal-principal);
  outline: none;
}

.campo-entrada input:disabled {
  background: var(--gc-fundo);
  color: var(--gc-desabilitado);
}

.erro-campo {
  color: var(--gc-erro);
  font-size: 0.75rem;
}

.mensagem-erro {
  margin: 0;
  padding: var(--gc-espacamento-md);
  font-size: 0.875rem;
  color: var(--gc-erro);
  background: color-mix(in srgb, var(--gc-erro) 8%, transparent);
  border: 1px solid var(--gc-erro);
  border-radius: var(--gc-raio-campo);
}

.resumo {
  display: grid;
  gap: var(--gc-espacamento-md);
  margin: 0;
  padding: var(--gc-espacamento-md);
  background: var(--gc-fundo);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
}

.resumo-item {
  display: grid;
  gap: var(--gc-espacamento-xs);
}

.resumo-item dt {
  font-size: 0.75rem;
  color: var(--gc-texto-secundario);
}

.resumo-item dd {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--gc-texto-principal);
  overflow-wrap: anywhere;
}

.acoes {
  display: grid;
  gap: var(--gc-espacamento-md);
}

.botao-continuar {
  width: 100%;
  min-height: 3rem;
  justify-content: center;
  font-weight: 600;
}

.botao-voltar {
  justify-self: center;
  padding: var(--gc-espacamento-xs) var(--gc-espacamento-md);
  font: inherit;
  font-size: 0.875rem;
  color: var(--gc-texto-secundario);
  background: transparent;
  border: none;
  border-radius: var(--gc-raio-campo);
  cursor: pointer;
}

.botao-voltar:hover:not(:disabled) {
  color: var(--gc-teal-principal);
}

.botao-voltar:focus-visible {
  outline: 2px solid var(--gc-teal-principal);
  outline-offset: 2px;
}

.botao-voltar:disabled {
  color: var(--gc-desabilitado);
  cursor: default;
}

.texto-login {
  margin: 0;
  color: var(--gc-texto-secundario);
  font-size: 0.875rem;
  text-align: center;
}

.link-login {
  color: var(--gc-teal-principal);
  font-weight: 600;
  text-decoration: none;
}

.link-login:hover {
  text-decoration: underline;
}

@media (max-width: 48rem) {
  .pagina-cadastro {
    grid-template-columns: 1fr;
  }

  .area-marca {
    min-height: 12rem;
    padding: var(--gc-espacamento-2xl);
  }

  .simbolo {
    width: 4rem;
  }

  .wordmark {
    font-size: 2rem;
  }

  .grafismo {
    height: 6rem;
  }

  .area-formulario {
    align-items: start;
    padding: var(--gc-espacamento-lg);
  }

  .cartao-cadastro {
    padding: var(--gc-espacamento-xl);
  }
}
</style>

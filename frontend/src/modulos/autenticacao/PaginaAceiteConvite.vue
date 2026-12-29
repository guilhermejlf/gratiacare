<template>
  <main class="pagina-aceite">
    <section class="area-marca">
      <div class="marca-conteudo">
        <img class="simbolo" :src="urlSimboloMarca" alt="" aria-hidden="true" />
        <p class="wordmark" aria-label="GratiaCare">
          <span class="wordmark-gratia">Gratia</span><span class="wordmark-care">Care</span>
        </p>
        <p class="slogan">Onde a tecnologia encontra o cuidado.</p>
      </div>
      <svg class="grafismo" viewBox="0 0 560 180" preserveAspectRatio="none" aria-hidden="true">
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
      <div v-if="carregandoConvite" class="cartao-aceite cartao-resultado">
        <h1 class="titulo">Carregando convite</h1>
        <p class="auxiliar" role="status">Estamos verificando as informações do seu convite.</p>
      </div>

      <div v-else-if="erroConvite" class="cartao-aceite cartao-resultado">
        <h1 class="titulo">Convite indisponível</h1>
        <p class="mensagem-erro" role="alert">{{ erroConvite }}</p>
        <p class="auxiliar-resultado">
          Se você já ativou sua conta, acesse normalmente com seu e-mail e senha.
        </p>
        <RouterLink class="botao-login" to="/login">Ir para o login</RouterLink>
      </div>

      <div v-else-if="aceito" class="cartao-aceite cartao-resultado">
        <h1 class="titulo">Conta ativada!</h1>
        <p class="mensagem-sucesso" role="status">
          {{ mensagemSucesso }} Você já pode acessar {{ organizacaoAceite }}.
        </p>
        <p v-if="contaExistente" class="auxiliar-resultado">
          Esta organização foi vinculada à sua conta existente. Entre com a senha que você já
          utiliza.
        </p>
        <RouterLink class="botao-login" to="/login">Entrar</RouterLink>
      </div>

      <form v-else class="cartao-aceite" novalidate @submit.prevent="enviarAceite">
        <h1 class="titulo">Ative sua conta</h1>
        <p class="auxiliar">
          Você foi convidado para participar de
          <strong>{{ convite.organizacao }}</strong> no GratiaCare.
        </p>

        <div class="resumo-convite" aria-label="Dados do convite">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M3 21h18M5 21V7l7-4 7 4v14" />
            <path d="M9 9h1m4 0h1M9 13h1m4 0h1M9 17h1m4 0h1" />
          </svg>
          <div>
            <strong class="nome-organizacao">{{ convite.organizacao }}</strong>
            <span>Convite enviado para {{ convite.email }}</span>
          </div>
        </div>

        <div class="campo">
          <label for="campo-nome">Nome completo</label>
          <div class="campo-entrada">
            <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="8" r="4" />
              <path d="M4 21c0-4 3.5-6.5 8-6.5s8 2.5 8 6.5" />
            </svg>
            <input
              id="campo-nome"
              v-model.trim="nome"
              type="text"
              autocomplete="name"
              placeholder="Digite seu nome completo"
              :disabled="carregando"
              @blur="validacao.nome.$touch()"
            />
          </div>
          <small v-if="validacao.nome.$error" class="erro-campo">
            Informe seu nome completo.
          </small>
        </div>

        <div class="campo">
          <label for="campo-senha">Senha</label>
          <div class="campo-entrada">
            <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
              <rect x="4" y="10" width="16" height="11" rx="2" />
              <path d="M8 10V7a4 4 0 0 1 8 0v3" />
            </svg>
            <input
              id="campo-senha"
              v-model="senha"
              :type="mostrarSenha ? 'text' : 'password'"
              autocomplete="new-password"
              placeholder="Crie uma senha"
              :disabled="carregando"
              @blur="validacao.senha.$touch()"
            />
            <button
              type="button"
              class="alternar-senha"
              :disabled="carregando"
              :aria-label="mostrarSenha ? 'Ocultar senha' : 'Mostrar senha'"
              @click="mostrarSenha = !mostrarSenha"
            >
              <svg v-if="!mostrarSenha" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
                <circle cx="12" cy="12" r="3" />
              </svg>
              <svg v-else viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M9.9 4.24A9.12 9.12 0 0 1 12 4c6.5 0 10 8 10 8a17.8 17.8 0 0 1-2.16 3.19M6.61 6.61A16.2 16.2 0 0 0 2 12s3.5 8 10 8a9.74 9.74 0 0 0 5.39-1.61"
                />
                <path d="M9.88 9.88a3 3 0 1 0 4.24 4.24" />
                <path d="m2 2 20 20" />
              </svg>
            </button>
          </div>
          <small v-if="validacao.senha.$error" class="erro-campo">
            Crie uma senha com pelo menos 8 caracteres.
          </small>
        </div>

        <div class="campo">
          <label for="campo-confirmacao-senha">Confirmação de senha</label>
          <div class="campo-entrada">
            <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
              <rect x="4" y="10" width="16" height="11" rx="2" />
              <path d="M8 10V7a4 4 0 0 1 8 0v3" />
            </svg>
            <input
              id="campo-confirmacao-senha"
              v-model="confirmacaoSenha"
              :type="mostrarSenha ? 'text' : 'password'"
              autocomplete="new-password"
              placeholder="Repita a senha"
              :disabled="carregando"
              @blur="validacao.confirmacaoSenha.$touch()"
            />
          </div>
          <small v-if="validacao.confirmacaoSenha.$error" class="erro-campo">
            A confirmação de senha não confere.
          </small>
        </div>

        <p v-if="mensagemErro" class="mensagem-erro" role="alert">
          {{ mensagemErro }}
        </p>

        <Botao
          type="submit"
          :label="carregando ? 'Ativando…' : 'Ativar conta'"
          :loading="carregando"
          :disabled="carregando || validacao.$invalid"
          class="botao-aceitar"
        />
      </form>
    </section>
  </main>
</template>

<script setup>
import useVuelidate from '@vuelidate/core'
import { helpers, maxLength, minLength, required } from '@vuelidate/validators'
import Botao from 'primevue/button'
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import {
  ErroConexaoConvite,
  ErroConviteInvalido,
  ErroValidacaoConvite,
  servicoConvite,
} from './servicoConvite'

const rota = useRoute()

// Servido de public/ — o SVG da marca carrega os hex da identidade visual.
const urlSimboloMarca = '/gratiacare-symbol-color.svg'

const convite = ref(null)
const carregandoConvite = ref(true)
const erroConvite = ref('')
const aceito = ref(false)
const contaExistente = ref(false)
const organizacaoAceite = ref('')
const mensagemSucesso = ref('Conta ativada com sucesso.')

const nome = ref('')
const senha = ref('')
const confirmacaoSenha = ref('')
const mostrarSenha = ref(false)
const carregando = ref(false)
const mensagemErro = ref('')

const confirmacaoConfere = helpers.withMessage(
  'A confirmação de senha não confere.',
  (valor) => valor === senha.value,
)

const regras = computed(() => ({
  nome: { required, maxLength: maxLength(150) },
  senha: { required, minLength: minLength(8) },
  confirmacaoSenha: { required, confirmacaoConfere },
}))
const validacao = useVuelidate(regras, { nome, senha, confirmacaoSenha })

const token = computed(() => String(rota.params.token ?? ''))

onMounted(async () => {
  try {
    convite.value = await servicoConvite.detalhar(token.value)
  } catch (erro) {
    if (erro instanceof ErroConviteInvalido) {
      erroConvite.value = erro.message
    } else {
      erroConvite.value = 'Não foi possível carregar o convite. Tente novamente em instantes.'
    }
  } finally {
    carregandoConvite.value = false
  }
})

async function enviarAceite() {
  if (carregando.value) {
    return
  }
  mensagemErro.value = ''
  validacao.value.$touch()
  if (validacao.value.$invalid) {
    return
  }
  carregando.value = true
  try {
    const resposta = await servicoConvite.aceitar(token.value, {
      nome: nome.value,
      senha: senha.value,
      confirmacaoSenha: confirmacaoSenha.value,
    })
    contaExistente.value = Boolean(resposta?.conta_existente)
    organizacaoAceite.value = resposta?.organizacao ?? convite.value.organizacao
    mensagemSucesso.value = resposta?.detalhe ?? 'Conta ativada com sucesso.'
    aceito.value = true
  } catch (erro) {
    if (erro instanceof ErroConviteInvalido) {
      erroConvite.value = erro.message
    } else if (erro instanceof ErroValidacaoConvite) {
      mensagemErro.value = servicoConvite.mensagemErroValidacao(erro)
    } else if (erro instanceof ErroConexaoConvite) {
      mensagemErro.value = 'Não foi possível conectar ao servidor. Tente novamente em instantes.'
    } else {
      mensagemErro.value = 'Não foi possível ativar a conta. Tente novamente em instantes.'
    }
  } finally {
    carregando.value = false
  }
}
</script>

<style scoped>
.pagina-aceite {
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

.cartao-aceite {
  display: grid;
  gap: var(--gc-espacamento-lg);
  width: min(30rem, 100%);
  padding: calc(var(--gc-espacamento-2xl) + var(--gc-espacamento-sm));
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-card);
  box-shadow:
    0 1px 2px color-mix(in srgb, var(--gc-azul-institucional) 6%, transparent),
    0 8px 32px color-mix(in srgb, var(--gc-azul-institucional) 10%, transparent);
}

.cartao-resultado {
  justify-items: start;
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

.auxiliar-resultado {
  margin: 0;
  color: var(--gc-texto-secundario);
  font-size: 0.875rem;
}

.resumo-convite {
  display: flex;
  gap: var(--gc-espacamento-md);
  align-items: center;
  padding: var(--gc-espacamento-md);
  background: color-mix(in srgb, var(--gc-teal-claro) 10%, var(--gc-superficie));
  border: 1px solid color-mix(in srgb, var(--gc-teal-principal) 30%, var(--gc-borda));
  border-radius: var(--gc-raio-campo);
}

.resumo-convite svg {
  flex: 0 0 auto;
  width: 1.5rem;
  height: 1.5rem;
  color: var(--gc-teal-principal);
  fill: none;
  stroke: currentColor;
  stroke-width: 1.75;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.resumo-convite div {
  display: grid;
  gap: var(--gc-espacamento-xs);
}

.resumo-convite span {
  color: var(--gc-texto-secundario);
  font-size: 0.8125rem;
}

.nome-organizacao {
  color: var(--gc-texto-principal);
}

.campo {
  display: grid;
  gap: var(--gc-espacamento-xs);
}

.campo label {
  font-size: 0.875rem;
  font-weight: 500;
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
  padding: 0 2.75rem 0 2.5rem;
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

.alternar-senha {
  position: absolute;
  right: var(--gc-espacamento-sm);
  display: flex;
  align-items: center;
  padding: var(--gc-espacamento-xs);
  color: var(--gc-texto-secundario);
  background: transparent;
  border: none;
  border-radius: var(--gc-raio-campo);
  cursor: pointer;
}

.alternar-senha:hover:not(:disabled) {
  color: var(--gc-teal-principal);
}

.alternar-senha:disabled {
  color: var(--gc-desabilitado);
  cursor: default;
}

.alternar-senha svg {
  width: 1.125rem;
  height: 1.125rem;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.75;
  stroke-linecap: round;
  stroke-linejoin: round;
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

.mensagem-sucesso {
  margin: 0;
  padding: var(--gc-espacamento-md);
  font-size: 0.875rem;
  color: var(--gc-sucesso);
  background: color-mix(in srgb, var(--gc-sucesso) 8%, transparent);
  border: 1px solid var(--gc-sucesso);
  border-radius: var(--gc-raio-campo);
}

.botao-aceitar {
  width: 100%;
  min-height: 3rem;
  justify-content: center;
  font-weight: 600;
}

.botao-login {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 3rem;
  padding: 0 var(--gc-espacamento-xl);
  color: var(--gc-superficie);
  font-weight: 600;
  text-decoration: none;
  background: var(--gc-teal-principal);
  border-radius: var(--gc-raio-botao);
}

.botao-login:hover {
  background: var(--gc-azul-secundario);
}

@media (max-width: 48rem) {
  .pagina-aceite {
    grid-template-columns: 1fr;
  }

  .area-marca {
    min-height: 16rem;
    padding: var(--gc-espacamento-2xl);
  }

  .simbolo {
    width: 5rem;
  }

  .wordmark {
    font-size: 2.25rem;
  }

  .grafismo {
    height: 7rem;
  }
}
</style>

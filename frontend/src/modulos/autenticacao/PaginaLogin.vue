<template>
  <main class="pagina-login">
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
      <form class="cartao-login" novalidate @submit.prevent="enviar">
        <h1 class="titulo">Acesse sua conta</h1>
        <p class="auxiliar">Entre com seu e-mail e senha para acessar o GratiaCare.</p>

        <div class="campo">
          <label for="campo-email">E-mail</label>
          <div class="campo-entrada">
            <svg class="icone-campo" viewBox="0 0 24 24" aria-hidden="true">
              <rect x="3" y="5" width="18" height="14" rx="2" />
              <path d="m3 7 9 6 9-6" />
            </svg>
            <input
              id="campo-email"
              v-model.trim="email"
              type="email"
              autocomplete="email"
              placeholder="Digite seu e-mail"
              :disabled="carregando"
              @blur="validacao.email.$touch()"
            />
          </div>
          <small v-if="validacao.email.$error" class="erro-campo">
            Informe um e-mail válido.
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
              autocomplete="current-password"
              placeholder="Digite sua senha"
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
          <small v-if="validacao.senha.$error" class="erro-campo"> Informe a senha. </small>
        </div>

        <p v-if="mensagemErro" class="mensagem-erro" role="alert">
          {{ mensagemErro }}
        </p>

        <Botao
          type="submit"
          :label="carregando ? 'Entrando…' : 'Entrar'"
          :loading="carregando"
          :disabled="carregando || validacao.$invalid"
          class="botao-entrar"
        />

        <div class="separador" role="separator">
          <span>ou</span>
        </div>

        <p class="texto-cadastro">
          Ainda não possui uma organização?
          <RouterLink class="link-cadastro" to="/cadastro"> Cadastrar organização → </RouterLink>
        </p>
      </form>
    </section>
  </main>
</template>

<script setup>
import useVuelidate from '@vuelidate/core'
import { email as regraEmail, required } from '@vuelidate/validators'
import Botao from 'primevue/button'
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ErroCredenciais, servicoAuth } from './servicoAuth'

const roteador = useRouter()

// Servido de public/ — o SVG da marca carrega os hex da identidade visual.
const urlSimboloMarca = '/gratiacare-symbol-color.svg'

const email = ref('')
const senha = ref('')
const mostrarSenha = ref(false)
const carregando = ref(false)
const mensagemErro = ref('')

const regras = computed(() => ({
  email: { required, email: regraEmail },
  senha: { required },
}))
const validacao = useVuelidate(regras, { email, senha })

async function enviar() {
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
    await servicoAuth.entrar(email.value, senha.value)
    await roteador.push('/')
  } catch (erro) {
    if (erro instanceof ErroCredenciais) {
      mensagemErro.value = 'E-mail ou senha incorretos.'
      senha.value = ''
    } else {
      mensagemErro.value = 'Não foi possível conectar ao servidor. Tente novamente em instantes.'
    }
  } finally {
    carregando.value = false
  }
}
</script>

<style scoped>
.pagina-login {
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

.cartao-login {
  display: grid;
  gap: var(--gc-espacamento-lg);
  width: min(28rem, 100%);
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

.botao-entrar {
  width: 100%;
  min-height: 3rem;
  justify-content: center;
  font-weight: 600;
}

.separador {
  display: flex;
  align-items: center;
  gap: var(--gc-espacamento-md);
  color: var(--gc-texto-secundario);
  font-size: 0.8125rem;
}

.separador::before,
.separador::after {
  content: '';
  flex: 1;
  border-top: 1px solid var(--gc-borda);
}

.texto-cadastro {
  margin: 0;
  color: var(--gc-texto-secundario);
  font-size: 0.875rem;
  text-align: center;
}

.link-cadastro {
  color: var(--gc-teal-principal);
  font-weight: 600;
  text-decoration: none;
}

.link-cadastro:hover {
  text-decoration: underline;
}

@media (max-width: 48rem) {
  .pagina-login {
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

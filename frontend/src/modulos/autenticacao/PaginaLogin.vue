<template>
  <main class="pagina-login">
    <section class="area-marca">
      <div class="marca-conteudo">
        <img class="logo" :src="urlLogoMarca" alt="GratiaCare" />
        <p class="slogan">Onde a tecnologia encontra o cuidado.</p>
      </div>
      <div class="grafismo" aria-hidden="true">
        <span class="barra barra-1" />
        <span class="barra barra-2" />
        <span class="barra barra-3" />
      </div>
    </section>

    <section class="area-formulario">
      <form class="cartao-login" novalidate @submit.prevent="enviar">
        <h1 class="titulo">Acesse sua conta</h1>
        <p class="auxiliar">Entre com seu e-mail e senha para acessar o GratiaCare.</p>

        <div class="campo">
          <label for="campo-email">E-mail</label>
          <input
            id="campo-email"
            v-model.trim="email"
            type="email"
            autocomplete="email"
            placeholder="seu@email.com"
            :disabled="carregando"
            @blur="validacao.email.$touch()"
          />
          <small v-if="validacao.email.$error" class="erro-campo">
            Informe um e-mail válido.
          </small>
        </div>

        <div class="campo">
          <label for="campo-senha">Senha</label>
          <div class="campo-senha">
            <input
              id="campo-senha"
              v-model="senha"
              :type="mostrarSenha ? 'text' : 'password'"
              autocomplete="current-password"
              :disabled="carregando"
              @blur="validacao.senha.$touch()"
            />
            <button
              type="button"
              class="alternar-senha"
              :disabled="carregando"
              @click="mostrarSenha = !mostrarSenha"
            >
              {{ mostrarSenha ? 'Ocultar' : 'Mostrar' }}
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
const urlLogoMarca = '/gratiacare-horizontal-color.svg'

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
  grid-template-columns: 1fr 1fr;
  min-height: 100vh;
  background: var(--gc-superficie);
}

.area-marca {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--gc-espacamento-3xl);
}

.marca-conteudo {
  display: grid;
  gap: var(--gc-espacamento-lg);
  justify-items: center;
  text-align: center;
}

.logo {
  width: min(22rem, 70%);
  height: auto;
}

.slogan {
  color: var(--gc-texto-secundario);
  font-size: 1rem;
}

.grafismo {
  position: absolute;
  bottom: 0;
  left: 0;
  display: flex;
  gap: var(--gc-espacamento-sm);
  width: 100%;
}

.barra {
  height: var(--gc-espacamento-xs);
  background: var(--gc-teal-principal);
}

.barra-1 {
  flex: 6;
}

.barra-2 {
  flex: 3;
  background: var(--gc-teal-claro);
}

.barra-3 {
  flex: 1;
  background: var(--gc-azul-secundario);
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
  width: min(26rem, 100%);
  padding: var(--gc-espacamento-3xl);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-card);
  box-shadow:
    0 1px 2px color-mix(in srgb, var(--gc-azul-institucional) 6%, transparent),
    0 8px 32px color-mix(in srgb, var(--gc-azul-institucional) 8%, transparent);
}

.titulo {
  font-size: 1.5rem;
  font-weight: 700;
}

.auxiliar {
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

.campo input {
  width: 100%;
  padding: var(--gc-espacamento-md);
  font: inherit;
  color: var(--gc-texto-principal);
  background: var(--gc-superficie);
  border: 1px solid var(--gc-borda);
  border-radius: var(--gc-raio-campo);
}

.campo input:focus {
  border-color: var(--gc-teal-principal);
  outline: none;
}

.campo input:disabled {
  background: var(--gc-fundo);
  color: var(--gc-desabilitado);
}

.campo-senha {
  position: relative;
  display: flex;
  align-items: center;
}

.alternar-senha {
  position: absolute;
  right: var(--gc-espacamento-sm);
  padding: var(--gc-espacamento-xs) var(--gc-espacamento-sm);
  font-size: 0.75rem;
  color: var(--gc-teal-principal);
  background: transparent;
  border: none;
  cursor: pointer;
}

.alternar-senha:disabled {
  color: var(--gc-desabilitado);
  cursor: default;
}

.erro-campo {
  color: var(--gc-erro);
  font-size: 0.75rem;
}

.mensagem-erro {
  padding: var(--gc-espacamento-md);
  font-size: 0.875rem;
  color: var(--gc-erro);
  background: color-mix(in srgb, var(--gc-erro) 8%, transparent);
  border: 1px solid var(--gc-erro);
  border-radius: var(--gc-raio-campo);
}

.botao-entrar {
  width: 100%;
  justify-content: center;
}

.separador {
  display: flex;
  align-items: center;
  gap: var(--gc-espacamento-md);
  color: var(--gc-texto-secundario);
  font-size: 0.75rem;
}

.separador::before,
.separador::after {
  content: '';
  flex: 1;
  border-top: 1px solid var(--gc-borda);
}

.texto-cadastro {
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
    min-height: 14rem;
    padding: var(--gc-espacamento-2xl);
  }

  .logo {
    width: min(16rem, 70%);
  }
}
</style>

/**
 * Serviço centralizado de autenticação.
 *
 * Contrato real do backend (DRF Token Authentication):
 * - POST /api/auth/login/  {email, senha} -> 200 {"token": "..."} | 400 {"detalhe": "Credenciais inválidas."}
 * - GET  /api/auth/me/     Authorization: Token <token> -> dados básicos da sessão
 * - POST /api/auth/logout/ Authorization: Token <token> -> 204 (invalida o token)
 *
 * Estratégia de armazenamento: sessionStorage. O token DRF não expira;
 * persistir em localStorage o manteria indefinidamente na máquina
 * (superfície maior para exfiltração e para sessões compartilhadas).
 * A sessão fica limitada à aba/sessão do navegador. A senha nunca é
 * armazenada nem registrada em log.
 */

const urlBaseApi = import.meta.env.VITE_API_URL

const CHAVE_TOKEN = 'gratiacare.token'

let tokenAtual = globalThis.sessionStorage.getItem(CHAVE_TOKEN)
let sessaoConfirmada = false

/** Erro de credenciais rejeitadas pelo backend (400/401 no login). */
export class ErroCredenciais extends Error {
  constructor() {
    super('Credenciais inválidas.')
    this.name = 'ErroCredenciais'
  }
}

/** Erro de transporte ou resposta inesperada da API. */
export class ErroConexao extends Error {
  constructor(mensagem = 'Falha de conexão com a API.') {
    super(mensagem)
    this.name = 'ErroConexao'
  }
}

/** Erro funcional ao consultar ou selecionar o contexto de trabalho. */
export class ErroContexto extends Error {
  constructor(mensagem, status) {
    super(mensagem)
    this.name = 'ErroContexto'
    this.status = status
  }
}

function definirToken(token) {
  tokenAtual = token
  sessaoConfirmada = false
  if (token) {
    globalThis.sessionStorage.setItem(CHAVE_TOKEN, token)
  } else {
    globalThis.sessionStorage.removeItem(CHAVE_TOKEN)
  }
}

function limparSessao() {
  definirToken(null)
}

/** Recupera o token do storage (sessão da aba sobrevive a recarregamentos). */
function carregarDoStorage() {
  if (!tokenAtual) {
    tokenAtual = globalThis.sessionStorage.getItem(CHAVE_TOKEN)
  }
  return tokenAtual
}

function obterToken() {
  return carregarDoStorage()
}

/** Cabeçalhos autenticados para chamadas futuras da API. */
function cabecalhosAuth(extras = {}) {
  return {
    Authorization: `Token ${carregarDoStorage()}`,
    ...extras,
  }
}

/** Token presente (sinal rápido, sem validação remota). */
function temSessao() {
  return Boolean(carregarDoStorage())
}

/**
 * Confirma a sessão contra o endpoint real (/auth/me/).
 * O resultado é cacheado em memória enquanto o token não muda.
 */
async function sessaoValida() {
  if (!carregarDoStorage()) {
    return false
  }
  if (sessaoConfirmada) {
    return true
  }
  let resposta
  try {
    resposta = await globalThis.fetch(`${urlBaseApi}/auth/me/`, {
      headers: cabecalhosAuth(),
    })
  } catch {
    return false
  }
  if (resposta.ok) {
    sessaoConfirmada = true
    return true
  }
  if (resposta.status === 401 || resposta.status === 403) {
    limparSessao()
  }
  return false
}

/**
 * Autentica com e-mail e senha no endpoint real.
 * Resolve no sucesso; rejeita ErroCredenciais ou ErroConexao.
 */
async function entrar(email, senha) {
  let resposta
  try {
    resposta = await globalThis.fetch(`${urlBaseApi}/auth/login/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, senha }),
    })
  } catch {
    throw new ErroConexao()
  }
  if (resposta.status === 400 || resposta.status === 401) {
    throw new ErroCredenciais()
  }
  if (!resposta.ok) {
    throw new ErroConexao(`Resposta inesperada da API: ${resposta.status}`)
  }
  const corpo = await resposta.json()
  if (!corpo || typeof corpo.token !== 'string' || corpo.token === '') {
    throw new ErroConexao('Resposta da API sem token.')
  }
  definirToken(corpo.token)
  sessaoConfirmada = true
  return corpo.token
}

/** Invalida o token no backend e limpa a sessão local. */
async function sair() {
  if (tokenAtual) {
    try {
      await globalThis.fetch(`${urlBaseApi}/auth/logout/`, {
        method: 'POST',
        headers: cabecalhosAuth(),
      })
    } catch {
      // A sessão local é limpa mesmo sem resposta do backend.
    }
  }
  limparSessao()
}

async function lerJson(resposta) {
  try {
    return await resposta.json()
  } catch {
    return null
  }
}

function mensagemErroApi(corpo, fallback) {
  if (typeof corpo?.detalhe === 'string' && corpo.detalhe !== '') {
    return corpo.detalhe
  }
  if (typeof corpo?.detail === 'string' && corpo.detail !== '') {
    return corpo.detail
  }
  const mensagens = Object.values(corpo ?? {}).flatMap((valor) =>
    Array.isArray(valor) ? valor : [String(valor)],
  )
  return mensagens.length > 0 ? mensagens.join(' ') : fallback
}

async function requisicaoContexto(caminho, opcoes = {}) {
  let resposta
  try {
    resposta = await globalThis.fetch(`${urlBaseApi}${caminho}`, {
      ...opcoes,
      headers: cabecalhosAuth(opcoes.headers),
    })
  } catch {
    throw new ErroConexao()
  }

  const corpo = await lerJson(resposta)
  if (resposta.ok) {
    return corpo
  }
  if (resposta.status === 401) {
    limparSessao()
  }
  throw new ErroContexto(
    mensagemErroApi(corpo, 'Não foi possível processar o contexto de trabalho.'),
    resposta.status,
  )
}

/**
 * Lista organizações e unidades autorizadas, além do contexto ativo persistido.
 * Contrato real: GET /api/auth/contexto/.
 */
async function listarContexto() {
  return requisicaoContexto('/auth/contexto/')
}

/**
 * Seleciona a organização e, opcionalmente, a unidade ativas da sessão.
 * Contrato real: POST /api/auth/contexto/ {organizacao_id, unidade_id?}.
 */
async function selecionarContexto(organizacaoId, unidadeId = null) {
  const corpo = { organizacao_id: organizacaoId }
  if (unidadeId !== null && unidadeId !== undefined) {
    corpo.unidade_id = unidadeId
  }
  return requisicaoContexto('/auth/contexto/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(corpo),
  })
}

export const servicoAuth = {
  entrar,
  sair,
  obterToken,
  temSessao,
  sessaoValida,
  cabecalhosAuth,
  limparSessao,
  listarContexto,
  selecionarContexto,
}

/**
 * Serviço do fluxo público de aceite de convite.
 *
 * Contrato real do backend (ver `backend/apps/usuarios/views_convite.py`):
 * - GET  /api/auth/convite/<token>/
 *   sucesso: 200 {"organizacao": string, "email": string mascarado}
 *   inválido: 404 {"detalhe": "Convite não encontrado."}
 *   usado:    410 {"detalhe": "Convite já utilizado."}
 * - POST /api/auth/convite/<token>/aceitar/
 *   body: {"nome": string, "senha": string, "confirmacao_senha": string}
 *   sucesso: 201/200 {"detalhe", "conta_existente", "organizacao"}
 *   validação: 400 com erros por campo.
 *
 * O componente nunca chama `fetch` diretamente.
 */

const urlBaseApi = import.meta.env.VITE_API_URL

/** Convite inexistente ou já consumido (404/410). */
export class ErroConviteInvalido extends Error {
  constructor(mensagem, status) {
    super(mensagem)
    this.name = 'ErroConviteInvalido'
    this.status = status
  }
}

/** Erro de validação do aceite (400), com os detalhes retornados pela API. */
export class ErroValidacaoConvite extends Error {
  constructor(detalhes) {
    super('Erro de validação no aceite do convite.')
    this.name = 'ErroValidacaoConvite'
    this.detalhes = detalhes
  }
}

/** Erro de transporte ou resposta inesperada da API. */
export class ErroConexaoConvite extends Error {
  constructor(mensagem = 'Falha de conexão com a API.') {
    super(mensagem)
    this.name = 'ErroConexaoConvite'
  }
}

async function lerJson(resposta) {
  try {
    return await resposta.json()
  } catch {
    return null
  }
}

function detalheConvite(corpo, fallback) {
  return typeof corpo?.detalhe === 'string' && corpo.detalhe !== '' ? corpo.detalhe : fallback
}

/** Carrega os dados mínimos do convite para montar a tela pública. */
async function detalhar(token) {
  let resposta
  try {
    resposta = await globalThis.fetch(`${urlBaseApi}/auth/convite/${encodeURIComponent(token)}/`)
  } catch {
    throw new ErroConexaoConvite()
  }

  const corpo = await lerJson(resposta)
  if (resposta.ok) {
    if (typeof corpo?.organizacao !== 'string' || typeof corpo?.email !== 'string') {
      throw new ErroConexaoConvite('Resposta da API sem dados do convite.')
    }
    return corpo
  }
  if (resposta.status === 404 || resposta.status === 410) {
    throw new ErroConviteInvalido(
      detalheConvite(corpo, 'Este convite não está disponível.'),
      resposta.status,
    )
  }
  throw new ErroConexaoConvite(`Resposta inesperada da API: ${resposta.status}`)
}

/** Envia o aceite com nome, senha e confirmação ao endpoint real. */
async function aceitar(token, { nome, senha, confirmacaoSenha }) {
  let resposta
  try {
    resposta = await globalThis.fetch(
      `${urlBaseApi}/auth/convite/${encodeURIComponent(token)}/aceitar/`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nome, senha, confirmacao_senha: confirmacaoSenha }),
      },
    )
  } catch {
    throw new ErroConexaoConvite()
  }

  const corpo = await lerJson(resposta)
  if (resposta.ok) {
    return corpo
  }
  if (resposta.status === 400) {
    throw new ErroValidacaoConvite(corpo ?? {})
  }
  if (resposta.status === 404 || resposta.status === 410) {
    throw new ErroConviteInvalido(
      detalheConvite(corpo, 'Este convite não está mais disponível.'),
      resposta.status,
    )
  }
  throw new ErroConexaoConvite(`Resposta inesperada da API: ${resposta.status}`)
}

/** Achata os erros da API em uma mensagem única e legível. */
function mensagemErroValidacao(erro) {
  if (!(erro instanceof ErroValidacaoConvite)) {
    return 'Não foi possível ativar a conta. Tente novamente em instantes.'
  }
  const mensagens = Object.values(erro.detalhes ?? {}).flatMap((valor) =>
    Array.isArray(valor) ? valor : [String(valor)],
  )
  return mensagens.length > 0
    ? mensagens.join(' ')
    : 'Não foi possível ativar a conta. Revise os dados e tente novamente.'
}

export const servicoConvite = {
  detalhar,
  aceitar,
  mensagemErroValidacao,
}

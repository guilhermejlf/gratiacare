/**
 * Serviço centralizado do cadastro público de organização.
 *
 * Contrato real do backend (ver `backend/apps/organizacoes/views.py` e
 * `serializers.py`):
 * - POST /api/organizacoes/cadastro-publico/
 *   body: {
 *     natureza: "autonomo" | "juridica",
 *     documento: string (CPF 11 dígitos / CNPJ 14 dígitos, com ou sem máscara),
 *     nome: string,
 *     nome_unidade: string,
 *     nome_responsavel: string,
 *     email_responsavel: string,
 *   }
 * - Sucesso: 201 {"organizacao_id": number, "unidade_id": number}
 * - Erro de validação: 400 com dict por campo, ex.:
 *   {"documento": ["Já existe organização cadastrada com este documento."],
 *    "email_responsavel": ["Informe um endereço de email válido."]}
 *   ou {"detail": [...]}.
 *
 * O componente nunca chama `fetch` diretamente.
 */

const urlBaseApi = import.meta.env.VITE_API_URL

/** Erro de validação da API (400) — carrega os detalhes por campo. */
export class ErroValidacaoCadastro extends Error {
  /**
   * @param {Object} detalhes dict de erros por campo retornado pela API.
   */
  constructor(detalhes) {
    super('Erro de validação no cadastro.')
    this.name = 'ErroValidacaoCadastro'
    this.detalhes = detalhes
  }
}

/** Erro de transporte ou resposta inesperada da API. */
export class ErroConexaoCadastro extends Error {
  constructor(mensagem = 'Falha de conexão com a API.') {
    super(mensagem)
    this.name = 'ErroConexaoCadastro'
  }
}

/** Achata o dict de erros da API em uma lista plana de mensagens. */
function mensagensDe(detalhes) {
  return Object.values(detalhes ?? {}).flatMap((valor) =>
    Array.isArray(valor) ? valor : [String(valor)],
  )
}

/**
 * Envia o cadastro público ao endpoint real.
 * Resolve com o corpo do 201; rejeita ErroValidacaoCadastro ou ErroConexaoCadastro.
 */
async function cadastrar({ natureza, documento, nome, nomeUnidade, nomeResponsavel, emailResponsavel }) {
  let resposta
  try {
    resposta = await globalThis.fetch(`${urlBaseApi}/organizacoes/cadastro-publico/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        natureza,
        documento,
        nome,
        nome_unidade: nomeUnidade,
        nome_responsavel: nomeResponsavel,
        email_responsavel: emailResponsavel,
      }),
    })
  } catch {
    throw new ErroConexaoCadastro()
  }
  if (resposta.status === 400) {
    let detalhes = {}
    try {
      detalhes = await resposta.json()
    } catch {
      detalhes = { detail: ['Dados inválidos.'] }
    }
    throw new ErroValidacaoCadastro(detalhes)
  }
  if (resposta.status !== 201) {
    throw new ErroConexaoCadastro(`Resposta inesperada da API: ${resposta.status}`)
  }
  return resposta.json()
}

/** Extrai uma mensagem única e legível do ErroValidacaoCadastro. */
function mensagemErro(erro) {
  if (erro instanceof ErroValidacaoCadastro) {
    const mensagens = mensagensDe(erro.detalhes)
    if (mensagens.length > 0) {
      return mensagens.join(' ')
    }
  }
  return 'Não foi possível concluir o cadastro. Tente novamente em instantes.'
}

export const servicoCadastro = {
  cadastrar,
  mensagemErro,
}

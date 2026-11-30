const urlBaseApi = import.meta.env.VITE_API_URL

export async function buscarSaude() {
  const resposta = await globalThis.fetch(`${urlBaseApi}/saude/`)
  if (!resposta.ok) {
    throw new Error(`Falha ao consultar a saúde da API: ${resposta.status}`)
  }
  return resposta.json()
}

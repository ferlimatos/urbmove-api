// Constante para a URL base da API
const API_URL = "http://localhost:5000";

// Funções para manipulação do token de autenticação no localStorage
export function salvarToken(token) {
  localStorage.setItem("token", token);
}

export function obterToken() {
  return localStorage.getItem("token");
}

export function removerToken() {
  localStorage.removeItem("token");
}

// Função para exibir mensagens de feedback ao usuário
export function obterMensagemErro(res, fallback = "Ocorreu um erro inesperado.") {
  const detalhe = res.dados?.erro || res.dados?.mensagem;

  switch (res.status) {
    case 400:
      return detalhe || "Dados inválidos. Verifique os campos preenchidos (400).";
    case 401:
      return detalhe || "Não autorizado. Verifique suas credenciais ou faça login novamente (401).";
    case 404:
      return detalhe || "Recurso não encontrado (404).";
    case 409:
      return detalhe || "Conflito com um registro já existente (409).";
    case 500:
      return "Erro interno no servidor (500). Tente novamente mais tarde.";
    case 0:
      return "Não foi possível conectar ao servidor. Verifique se o back-end está rodando na porta 5000.";
    default:
      return detalhe || fallback;
  }
}

// Função para fazer requisições à API
export async function requisicaoApi(
  endpoint,
  { method = "GET", body = null, autenticada = false } = {}
) {
  const headers = {};

  if (body !== null) {
    headers["Content-Type"] = "application/json";
  }

  if (autenticada) {
    const token = obterToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }

  try {
    const resposta = await fetch(`${API_URL}${endpoint}`, {
      method,
      headers,
      body: body !== null ? JSON.stringify(body) : null,
    });

    let dados = null;
    try {
      dados = await resposta.json();
    } catch {
      dados = null;
    }

    return {
      ok: resposta.ok,
      status: resposta.status,
      dados,
    };
  } catch {
    return {
      ok: false,
      status: 0,
      dados: { erro: "Não foi possível conectar ao servidor." },
    };
  }
}
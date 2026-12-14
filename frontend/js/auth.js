// Importa as funções auxiliares do arquivo api.js
import { requisicaoApi, salvarToken, obterMensagemErro } from "./api.js";

// Conectando os formulários de cadastro e login, e o elemento de feedback
const formCadastro = document.getElementById("form-cadastro");
const formLogin = document.getElementById("form-login");
const feedbackEl = document.getElementById("mensagem-feedback");

// Função para exibir mensagens de feedback ao usuário
function mostrarMensagem(texto, tipo = "info") {
  if (!feedbackEl) return;
  feedbackEl.textContent = texto;
  feedbackEl.className = `feedback visivel ${tipo}`;
}

// Cadastro de passageiro (POST /usuarios)
if (formCadastro) {
  formCadastro.addEventListener("submit", async (event) => {
    event.preventDefault();

    const nome = document.getElementById("nome").value.trim();
    const email = document.getElementById("email").value.trim();
    const senha = document.getElementById("senha").value;
    const confirmarSenha = document.getElementById("confirmar-senha").value;

    if (!nome || !email || !senha || !confirmarSenha) {
      mostrarMensagem("Preencha todos os campos.", "erro");
      return;
    }

    if (senha !== confirmarSenha) {
      mostrarMensagem("As senhas não coincidem.", "erro");
      return;
    }

    const botao = document.getElementById("btn-cadastrar");
    if (botao) botao.disabled = true;

    const res = await requisicaoApi("/usuarios", {
      method: "POST",
      body: {
        nome,
        email,
        senha,
        confirmar_senha: confirmarSenha,
      },
    });

    if (botao) botao.disabled = false;

    if (res.status === 201) {
      mostrarMensagem(
        "Conta criada com sucesso (201)! Redirecionando para o login...",
        "sucesso"
      );
      setTimeout(() => {
        window.location.href = "login.html";
      }, 1000);
      return;
    }

    mostrarMensagem(
      obterMensagemErro(res, "Não foi possível concluir o cadastro."),
      "erro"
    );
  });
}

// Login do passageiro (POST /login)
if (formLogin) {
  formLogin.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const senha = document.getElementById("senha").value;

    if (!email || !senha) {
      mostrarMensagem("Informe seu e-mail e sua senha.", "erro");
      return;
    }

    const botao = document.getElementById("btn-entrar");
    if (botao) botao.disabled = true;

    const res = await requisicaoApi("/login", {
      method: "POST",
      body: { email, senha },
    });

    if (botao) botao.disabled = false;

    if (res.status === 200 && res.dados?.token) {
      salvarToken(res.dados.token);
      mostrarMensagem("Login realizado com sucesso (200)! Redirecionando...", "sucesso");
      window.location.href = "corridas.html";
      return;
    }

    mostrarMensagem(
      obterMensagemErro(res, "Não foi possível fazer login."),
      "erro"
    );
  });
}
// Configuração da API
const API_BASE_URL = window.location.origin === 'file://'
    ? 'http://localhost:5000/api'
    : `${window.location.origin}/api`;

// Inicializar
document.addEventListener('DOMContentLoaded', () => {
    inicializarLogin();
    inicializarTema();
});

function inicializarLogin() {
    // Verificar se já está logado
    const usuario = JSON.parse(localStorage.getItem('usuario') || 'null');
    if (usuario) {
        window.location.href = 'index.html';
    }

    // Abas
    document.querySelectorAll('.login-tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const tab = e.target.dataset.tab;
            trocarAba(tab);
        });
    });

    // Formulários
    document.getElementById('formLogin').addEventListener('submit', fazerLogin);
    document.getElementById('formRegistro').addEventListener('submit', fazerRegistro);
}

function trocarAba(aba) {
    // Atualizar botões
    document.querySelectorAll('.login-tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${aba}"]`).classList.add('active');

    // Atualizar formulários
    document.querySelectorAll('.login-form').forEach(form => {
        form.classList.remove('active');
    });

    if (aba === 'login') {
        document.getElementById('formLogin').classList.add('active');
    } else {
        document.getElementById('formRegistro').classList.add('active');
    }
}

async function fazerLogin(e) {
    e.preventDefault();

    const email = document.getElementById('emailLogin').value.trim();
    const senha = document.getElementById('senhaLogin').value;

    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, senha })
        });

        const data = await response.json();

        if (!response.ok) {
            mostrarMensagem('emailLogin', data.error || 'Erro ao fazer login', 'erro');
            return;
        }

        // Salvar token e usuário no localStorage
        localStorage.setItem('token', data.token);
        localStorage.setItem('usuario', JSON.stringify(data.usuario));

        mostrarMensagem('emailLogin', 'Login realizado! Redirecionando...', 'sucesso');

        // Redirecionar após 1 segundo
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 1000);

    } catch (erro) {
        mostrarMensagem('emailLogin', 'Erro ao conectar ao servidor', 'erro');
    }
}

async function fazerRegistro(e) {
    e.preventDefault();

    const nome = document.getElementById('nomeRegistro').value.trim();
    const email = document.getElementById('emailRegistro').value.trim();
    const senha = document.getElementById('senhaRegistro').value;
    const confirmar = document.getElementById('senhaConfirmar').value;

    if (senha !== confirmar) {
        mostrarMensagem('senhaRegistro', 'Senhas não conferem', 'erro');
        return;
    }

    if (senha.length < 8) {
        mostrarMensagem('senhaRegistro', 'Senha deve ter pelo menos 8 caracteres', 'erro');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/auth/registrar`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nome, email, senha })
        });

        const data = await response.json();

        if (!response.ok) {
            mostrarMensagem('senhaRegistro', data.error || 'Erro ao registrar', 'erro');
            return;
        }

        mostrarMensagem('senhaRegistro', 'Conta criada! Fazendo login...', 'sucesso');

        // Fazer login automaticamente
        setTimeout(() => {
            localStorage.setItem('token', data.token);
            localStorage.setItem('usuario', JSON.stringify(data.usuario));
            window.location.href = 'index.html';
        }, 1000);

    } catch (erro) {
        mostrarMensagem('senhaRegistro', 'Erro ao conectar ao servidor', 'erro');
    }
}

function mostrarMensagem(elementId, texto, tipo) {
    const elemento = document.getElementById(`mensagem${elementId === 'emailLogin' ? 'Login' : 'Registro'}`);
    if (!elemento) return;

    elemento.textContent = texto;
    elemento.className = `mensagem ${tipo}`;

    if (tipo === 'sucesso') return;

    setTimeout(() => {
        elemento.className = 'mensagem';
    }, 5000);
}

// Tema escuro (reutilizar do app.js)
function inicializarTema() {
    const temaSalvo = localStorage.getItem('tema') || 'claro';
    aplicarTema(temaSalvo);
}

function aplicarTema(tema) {
    document.documentElement.setAttribute('data-tema', tema);

    if (tema === 'escuro') {
        document.body.classList.add('dark-mode');
    } else {
        document.body.classList.remove('dark-mode');
    }
}

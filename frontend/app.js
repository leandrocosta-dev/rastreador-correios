// Configuração da API
const API_BASE_URL = window.location.origin === 'file://'
    ? 'http://localhost:5000/api'
    : `${window.location.origin}/api`;

// Estado da aplicação
const app = {
    usuario: null,
    token: null,
    encomendas: [],
    filtroAtual: 'ativas',
    intervaloAtualizacao: 5000, // 5 segundos
    intervaloIds: {},
    statusAnterior: {} // Rastrear status anterior das encomendas para notificações
};

/**
 * Wrapper para fetch que adiciona token JWT automaticamente
 */
async function fetchAPI(url, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (app.token) {
        headers['Authorization'] = `Bearer ${app.token}`;
    }

    return fetch(url, { ...options, headers });
}

// Inicializar quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    console.log('App carregado');

    // Verificar autenticação
    const usuario = JSON.parse(localStorage.getItem('usuario') || 'null');
    const token = localStorage.getItem('token');

    if (!usuario || !token) {
        window.location.href = 'login.html';
        return;
    }

    app.usuario = usuario;
    app.token = token;

    inicializarTema();
    inicializarEventos();
    carregarEncomendas();
    iniciarAtualizacoes();
    verificarNotificacoes();
});

// ===== TEMA ESCURO =====
function inicializarTema() {
    const btnTema = document.getElementById('btnTema');

    if (!btnTema) {
        console.log('Botão de tema não encontrado');
        return;
    }

    const temaSalvo = localStorage.getItem('tema') || 'claro';
    aplicarTema(temaSalvo);

    btnTema.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();

        const temaAtual = document.documentElement.getAttribute('data-tema') || 'claro';
        const novoTema = temaAtual === 'claro' ? 'escuro' : 'claro';

        aplicarTema(novoTema);
        localStorage.setItem('tema', novoTema);
        console.log('Tema alterado para:', novoTema);
    });
}

function aplicarTema(tema) {
    document.documentElement.setAttribute('data-tema', tema);
    const btnTema = document.getElementById('btnTema');

    if (tema === 'escuro') {
        document.body.classList.add('dark-mode');
        if (btnTema) {
            btnTema.title = 'Mudar para modo claro';
            // Ícone de sol para dark mode
            btnTema.innerHTML = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
        }
    } else {
        document.body.classList.remove('dark-mode');
        if (btnTema) {
            btnTema.title = 'Mudar para modo escuro';
            // Ícone de lua para light mode
            btnTema.innerHTML = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
        }
    }

    console.log('Tema aplicado:', tema);
}

// ===== EVENTOS =====
function inicializarEventos() {
    // Toggle da seção de adicionar encomenda
    const btnToggleAdicionar = document.getElementById('btnToggleAdicionar');
    const btnFecharAdicionar = document.getElementById('btnFecharAdicionar');
    const secaoAdicionar = document.getElementById('secaoAdicionar');

    if (btnToggleAdicionar) {
        btnToggleAdicionar.addEventListener('click', () => {
            secaoAdicionar.classList.toggle('collapsed');
        });
    }

    if (btnFecharAdicionar) {
        btnFecharAdicionar.addEventListener('click', (e) => {
            e.preventDefault();
            secaoAdicionar.classList.add('collapsed');
        });
    }

    // Formulário de adicionar encomenda
    document.getElementById('formAdicionar').addEventListener('submit', adicionarEncomenda);

    // Abas de filtro
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            app.filtroAtual = e.target.dataset.filter;
            carregarEncomendas();
        });
    });

    // Botão de logout
    const btnLogout = document.getElementById('btnLogout');
    const headerButtons = document.querySelector('.header-buttons');
    console.log('btnLogout encontrado:', btnLogout);
    console.log('header-buttons encontrado:', headerButtons);
    if (btnLogout) {
        console.log('Adicionando event listener ao logout');
        btnLogout.style.display = 'inline-flex !important';
        btnLogout.style.visibility = 'visible';
        btnLogout.style.opacity = '1';
        btnLogout.addEventListener('click', fazerLogout);
    }
    if (headerButtons) {
        headerButtons.style.display = 'flex !important';
        headerButtons.style.visibility = 'visible';
    }

    // Modal
    document.querySelector('.close').addEventListener('click', fecharModal);
    document.getElementById('modalDetalhes').addEventListener('click', (e) => {
        if (e.target.id === 'modalDetalhes') fecharModal();
    });
}

// ===== FORMULÁRIO =====
async function adicionarEncomenda(e) {
    e.preventDefault();

    const codigoRastreio = document.getElementById('codigoRastreio').value.trim().toUpperCase();
    const titulo = document.getElementById('titulo').value.trim();

    if (!codigoRastreio || !titulo) {
        mostrarMensagem('Por favor, preencha todos os campos', 'erro');
        return;
    }

    try {
        const response = await fetchAPI(`${API_BASE_URL}/encomendas`, {
            method: 'POST',
            body: JSON.stringify({
                codigo_rastreio: codigoRastreio,
                titulo
            })
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.error || 'Erro ao adicionar encomenda');
        }

        const encomenda = await response.json();
        mostrarMensagem(`Encomenda "${titulo}" adicionada com sucesso!`, 'sucesso');
        document.getElementById('formAdicionar').reset();
        carregarEncomendas();
        mostrarNotificacao('Encomenda adicionada', `${titulo} será acompanhada em tempo real`);

        // Fechar a seção após sucesso
        setTimeout(() => {
            const secaoAdicionar = document.getElementById('secaoAdicionar');
            if (secaoAdicionar) {
                secaoAdicionar.classList.add('collapsed');
            }
        }, 500);
    } catch (erro) {
        mostrarMensagem(`Erro: ${erro.message}`, 'erro');
    }
}

// ===== CARREGAMENTO DE DADOS =====
async function carregarEncomendas() {
    try {
        const ativas = app.filtroAtual === 'ativas' ? 'true' : 'false';
        const response = await fetchAPI(`${API_BASE_URL}/encomendas?ativas=${ativas}`);

        if (!response.ok) throw new Error('Erro ao carregar encomendas');

        app.encomendas = await response.json();

        // Inicializar status anterior na primeira vez (sem disparar notificações)
        app.encomendas.forEach(encomenda => {
            if (!app.statusAnterior.hasOwnProperty(encomenda.id)) {
                const rastreamentosOrdenados = (encomenda.rastreamentos || []).sort(
                    (a, b) => new Date(b.data_evento) - new Date(a.data_evento)
                );
                const ultimoRastreamento = rastreamentosOrdenados[0];
                const statusAtual = ultimoRastreamento?.status || 'Desconhecido';
                app.statusAnterior[encomenda.id] = statusAtual;
            }
        });

        renderizarEncomendas();
    } catch (erro) {
        console.error('Erro ao carregar encomendas:', erro);
        document.getElementById('listaEncomendas').innerHTML =
            `<p class="vazio">Erro ao carregar encomendas</p>`;
    }
}

async function carregarDetalhesEncomenda(encomendaId) {
    try {
        const response = await fetchAPI(`${API_BASE_URL}/encomendas/${encomendaId}`);
        if (!response.ok) throw new Error('Erro ao carregar detalhes');
        return await response.json();
    } catch (erro) {
        console.error('Erro ao carregar detalhes:', erro);
        return null;
    }
}

// ===== RENDERIZAÇÃO =====
function renderizarEncomendas() {
    const container = document.getElementById('listaEncomendas');

    if (app.encomendas.length === 0) {
        container.innerHTML = '<p class="vazio">Nenhuma encomenda encontrada</p>';
        atualizarEstatisticas([]);
        return;
    }

    // Verificar mudanças de status e enviar notificações
    verificarMudancasStatus();

    // Atualizar estatísticas
    atualizarEstatisticas(app.encomendas);

    container.innerHTML = app.encomendas.map(encomenda => {
        // Ordenar rastreamentos por data (mais recente primeiro)
        const rastreamentosOrdenados = (encomenda.rastreamentos || []).sort(
            (a, b) => new Date(b.data_evento) - new Date(a.data_evento)
        );

        const ultimoRastreamento = rastreamentosOrdenados[0];
        const status = ultimoRastreamento?.status || 'Desconhecido';
        const statusFormatado = formatarStatus(status);
        const statusBadge = normalizarStatus(status);
        const localizacao = extrairCidade(ultimoRastreamento?.localizacao) || 'Localização desconhecida';

        return `
            <div class="encomenda-card-wrapper">
                <div class="encomenda-card" onclick="abrirDetalhes('${encomenda.id}')">
                    <div class="encomenda-header">
                        <div class="encomenda-titulo">${escapeHtml(encomenda.titulo)}</div>
                        <span class="status-badge ${statusBadge}">${statusFormatado}</span>
                    </div>
                    <div class="encomenda-codigo">${encomenda.codigo_rastreio}</div>
                    <div class="encomenda-info">
                        <span>${formatarData(encomenda.data_criacao)}</span>
                        <span>${localizacao}</span>
                    </div>
                </div>
                <button class="btn-deletar" onclick="deletarEncomendaRapido('${encomenda.id}')" title="Deletar encomenda">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>
                </button>
            </div>
        `;
    }).join('');
}

function verificarMudancasStatus() {
    app.encomendas.forEach(encomenda => {
        const rastreamentosOrdenados = (encomenda.rastreamentos || []).sort(
            (a, b) => new Date(b.data_evento) - new Date(a.data_evento)
        );

        const ultimoRastreamento = rastreamentosOrdenados[0];
        const statusAtual = ultimoRastreamento?.status || 'Desconhecido';
        const statusAnterior = app.statusAnterior[encomenda.id];

        // Se o status mudou, enviar notificação
        if (statusAnterior && statusAnterior !== statusAtual) {
            const statusFormatado = formatarStatus(statusAtual);
            const localizacao = ultimoRastreamento?.localizacao ?
                ` em ${extrairCidade(ultimoRastreamento.localizacao)}` : '';

            mostrarNotificacao(
                `${encomenda.titulo}`,
                {
                    body: `Status atualizado: ${statusFormatado}${localizacao}`,
                    tag: `encomenda-${encomenda.id}`,
                    requireInteraction: true
                }
            );

            console.log(`Notificação enviada: ${encomenda.titulo} → ${statusFormatado}`);
        }

        // Atualizar o status armazenado
        app.statusAnterior[encomenda.id] = statusAtual;
    });
}

async function abrirDetalhes(encomendaId) {
    const encomenda = await carregarDetalhesEncomenda(encomendaId);
    if (!encomenda) return;

    const modal = document.getElementById('modalDetalhes');
    const conteudo = document.getElementById('conteudoModal');

    const rastreamentosHtml = (encomenda.rastreamentos || [])
        .sort((a, b) => new Date(b.data_evento) - new Date(a.data_evento))
        .map((r, idx) => `
            <div class="rastreamento-item">
                <div class="rastreamento-icon">${idx === 0 ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>' : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16.5 9.4l-9-5.19"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><polyline points="12 22.08 12 12"/></svg>'}</div>
                <div class="rastreamento-info">
                    <h4>${r.status}</h4>
                    ${r.localizacao ? `<p>${escapeHtml(r.localizacao)}</p>` : ''}
                    ${r.detalhes ? `<p>${escapeHtml(r.detalhes)}</p>` : ''}
                    <span class="rastreamento-data">${formatarDataHora(r.data_evento)}</span>
                </div>
            </div>
        `).join('');

    conteudo.innerHTML = `
        <div class="modal-header">
            <span class="close">&times;</span>
            <h2>${escapeHtml(encomenda.titulo)}</h2>
            <p style="color: #666; margin-top: 8px; font-family: monospace;">
                ${encomenda.codigo_rastreio}
            </p>
        </div>
        <div class="modal-body">
            <div style="margin-bottom: 20px; padding-bottom: 20px; border-bottom: 1px solid var(--border); display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <button class="btn btn-secondary" onclick="arquivarEncomenda('${encomenda.id}')">
                    ${encomenda.ativa ? 'Arquivar' : 'Ativar'}
                </button>
                <button class="btn btn-danger" onclick="deletarEncomenda('${encomenda.id}')">
                    Deletar
                </button>
            </div>
            <div style="margin-bottom: 15px; padding: 10px; background: var(--bg-secondary); border-radius: 8px; font-size: 12px; border: 1px solid var(--border);">
                <strong>ID:</strong> ${encomenda.id}<br>
                <strong>Criada em:</strong> ${formatarDataHora(encomenda.data_criacao)}<br>
                <button class="btn btn-primary" style="font-size: 12px; padding: 6px 12px; margin-top: 8px; width: 100%;" onclick="compartilharRastreamento('${encomenda.codigo_rastreio}', '${escapeHtml(encomenda.titulo)}')">
                    Compartilhar Rastreamento
                </button>
            </div>
            <h3 style="font-size: 16px; margin-bottom: 15px;">Histórico de Movimentações</h3>
            ${rastreamentosHtml || '<p class="vazio">Sem atualizações de rastreamento</p>'}
        </div>
    `;

    // Realocar evento de fechar
    conteudo.querySelector('.close').addEventListener('click', fecharModal);

    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
}

function fecharModal() {
    document.getElementById('modalDetalhes').classList.remove('active');
    document.body.style.overflow = 'auto';
}

async function deletarEncomenda(encomendaId) {
    if (!confirm('Tem certeza que deseja deletar esta encomenda?')) return;

    try {
        const response = await fetchAPI(`${API_BASE_URL}/encomendas/${encomendaId}`, {
            method: 'DELETE'
        });

        if (!response.ok) throw new Error('Erro ao deletar encomenda');

        mostrarMensagem('Encomenda deletada com sucesso', 'sucesso');
        fecharModal();
        carregarEncomendas();
    } catch (erro) {
        mostrarMensagem(`Erro: ${erro.message}`, 'erro');
    }
}

async function arquivarEncomenda(encomendaId) {
    try {
        const encomenda = app.encomendas.find(e => e.id === encomendaId);
        if (!encomenda) return;

        const novoStatus = !encomenda.ativa;
        const response = await fetchAPI(`${API_BASE_URL}/encomendas/${encomendaId}`, {
            method: 'PUT',
            body: JSON.stringify({ ativa: novoStatus })
        });

        if (!response.ok) throw new Error('Erro ao arquivar');

        mostrarMensagem(
            novoStatus ? 'Encomenda ativada' : 'Encomenda arquivada',
            'sucesso'
        );
        fecharModal();
        carregarEncomendas();
    } catch (erro) {
        mostrarMensagem(`Erro: ${erro.message}`, 'erro');
    }
}

function compartilharRastreamento(codigo, titulo) {
    const url = window.location.origin + `?rastreio=${codigo}`;
    const texto = `Rastreie minha encomenda: ${titulo} (${codigo})\n${url}`;

    if (navigator.share) {
        navigator.share({
            title: `Rastreamento: ${titulo}`,
            text: texto,
            url: url
        });
    } else {
        // Copiar para clipboard
        navigator.clipboard.writeText(url).then(() => {
            mostrarMensagem('Link copiado para clipboard!', 'sucesso');
        });
    }
}

async function deletarEncomendaRapido(encomendaId) {
    // Prevenir propagação do clique
    event.stopPropagation();

    if (!confirm('Deletar esta encomenda?')) return;

    try {
        const response = await fetchAPI(`${API_BASE_URL}/encomendas/${encomendaId}`, {
            method: 'DELETE'
        });

        if (!response.ok) throw new Error('Erro ao deletar');

        mostrarMensagem('Encomenda deletada', 'sucesso');
        carregarEncomendas();
    } catch (erro) {
        mostrarMensagem(`Erro: ${erro.message}`, 'erro');
    }
}

async function sincronizarEncomenda(encomendaId) {
    // Prevenir propagação do clique
    if (event) event.stopPropagation();

    try {
        mostrarMensagem('Sincronizando com os Correios...', 'info');

        const response = await fetchAPI(`${API_BASE_URL}/sincronizar/${encomendaId}`, {
            method: 'POST'
        });

        if (!response.ok) throw new Error('Erro ao sincronizar');

        // Recarregar dados após 2 segundos
        setTimeout(() => {
            carregarEncomendas();
            mostrarMensagem('Sincronização concluída!', 'sucesso');
        }, 2000);

    } catch (erro) {
        mostrarMensagem(`Erro: ${erro.message}`, 'erro');
    }
}

// ===== ATUALIZAÇÕES EM TEMPO REAL =====
function iniciarAtualizacoes() {
    // Atualizar lista de encomendas a cada 5 segundos
    setInterval(() => {
        carregarEncomendas();
    }, app.intervaloAtualizacao);

    // Sincronizar com Correios a cada 5 minutos
    iniciarSincronizacaoAutomatica();
}

function iniciarSincronizacaoAutomatica() {
    const intervaloSincronizacao = 300000; // 5 minutos em ms
    let proximaSincronizacao = intervaloSincronizacao;

    // Sincronizar agora ao iniciar
    sincronizarTodasEncomendas();

    // Timer que decrementa a cada segundo
    setInterval(() => {
        proximaSincronizacao -= 1000;

        if (proximaSincronizacao <= 0) {
            sincronizarTodasEncomendas();
            proximaSincronizacao = intervaloSincronizacao;
        }

        // Atualizar display do tempo
        atualizarTempoProxSincronizacao(proximaSincronizacao);
    }, 1000);

    // Permitir clique para sincronizar manualmente
    const btnSincronizar = document.getElementById('btnSincronizar');
    if (btnSincronizar) {
        btnSincronizar.addEventListener('click', sincronizarTodasEncomendas);
    }
}

function atualizarTempoProxSincronizacao(ms) {
    const elemento = document.getElementById('tempoProxSincronizacao');
    if (!elemento) return;

    const minutos = Math.floor(ms / 60000);
    const segundos = Math.floor((ms % 60000) / 1000);

    elemento.textContent = `${minutos}:${segundos.toString().padStart(2, '0')}`;
}

async function sincronizarTodasEncomendas() {
    try {
        const encomendas = app.encomendas;

        if (!encomendas || encomendas.length === 0) {
            return;
        }

        const btnSincronizar = document.getElementById('btnSincronizar');
        if (btnSincronizar) {
            btnSincronizar.classList.add('sincronizando');
        }

        // Sincronizar todas as encomendas em paralelo
        const promises = encomendas.map(enc =>
            fetchAPI(`${API_BASE_URL}/sincronizar/${enc.id}`, { method: 'POST' })
                .catch(err => console.log('Erro ao sincronizar:', err))
        );

        await Promise.all(promises);

        // Recarregar dados após sincronização
        setTimeout(() => {
            carregarEncomendas();

            if (btnSincronizar) {
                btnSincronizar.classList.remove('sincronizando');
            }

            console.log('Sincronização completa');
        }, 2000);

    } catch (erro) {
        console.error('Erro na sincronização automática:', erro);

        const btnSincronizar = document.getElementById('btnSincronizar');
        if (btnSincronizar) {
            btnSincronizar.classList.remove('sincronizando');
        }
    }
}

function verificarNotificacoes() {
    // Verificar se o navegador suporta notificações
    if ('Notification' in window) {
        if (Notification.permission === 'granted') {
            console.log('Notificações habilitadas');
        } else if (Notification.permission !== 'denied') {
            Notification.requestPermission();
        }
    }
}

// ===== AUTENTICAÇÃO =====
function fazerLogout() {
    if (!confirm('Tem certeza que deseja sair?')) return;

    localStorage.removeItem('usuario');
    localStorage.removeItem('token');
    localStorage.removeItem('tema');
    window.location.href = 'login.html';
}

// ===== UTILITÁRIOS =====
function mostrarMensagem(texto, tipo = 'info') {
    const elemento = document.getElementById('mensagem');
    elemento.textContent = texto;
    elemento.className = `mensagem ${tipo}`;

    setTimeout(() => {
        elemento.className = 'mensagem';
    }, 3000);
}

function mostrarNotificacao(titulo, opcoes = {}) {
    if ('serviceWorker' in navigator && 'Notification' in window && Notification.permission === 'granted') {
        navigator.serviceWorker.ready.then(registration => {
            registration.showNotification(titulo, {
                icon: '/frontend/icons/package.svg',
                badge: '/frontend/icons/package.svg',
                ...opcoes
            });
        });
    }
}

function normalizarStatus(status) {
    const statusLower = status.toLowerCase();
    if (statusLower.includes('entregue')) return 'entregue';
    if (statusLower.includes('trânsito') || statusLower.includes('saiu') || statusLower.includes('transferência')) return 'em-transito';
    if (statusLower.includes('devolvido') || statusLower.includes('retorno')) return 'devolvido';
    return 'desconhecido';
}

function formatarStatus(status) {
    const statusLower = status.toLowerCase();

    if (statusLower.includes('entregue')) return 'ENTREGUE';
    if (statusLower.includes('trânsito') || statusLower.includes('transferência')) return 'EM TRANSFERÊNCIA';
    if (statusLower.includes('saiu')) return 'SAIU PARA ENTREGA';
    if (statusLower.includes('postado')) return 'OBJETO POSTADO';
    if (statusLower.includes('devolvido') || statusLower.includes('retorno')) return 'DEVOLVIDO';
    if (statusLower.includes('aguardando')) return 'AGUARDANDO';

    return status.toUpperCase();
}

function extrairCidade(localizacao) {
    if (!localizacao) return null;

    // Extrair a primeira parte antes de " - " (geralmente é a cidade)
    const partes = localizacao.split(' - ');
    return partes[0]?.trim() || localizacao;
}

function formatarData(dataIso) {
    const data = new Date(dataIso);
    return data.toLocaleDateString('pt-BR', { month: 'short', day: 'numeric' });
}

function formatarDataHora(dataIso) {
    const data = new Date(dataIso);
    return data.toLocaleDateString('pt-BR', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(texto) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return texto.replace(/[&<>"']/g, m => map[m]);
}

// ===== ESTATÍSTICAS =====
function atualizarEstatisticas(encomendas) {
    let total = encomendas.length;
    let emTransito = 0;
    let entregue = 0;

    encomendas.forEach(enc => {
        if (enc.rastreamentos && enc.rastreamentos.length > 0) {
            const rastreamentosOrdenados = enc.rastreamentos.sort(
                (a, b) => new Date(b.data_evento) - new Date(a.data_evento)
            );
            const statusUltimo = rastreamentosOrdenados[0].status.toLowerCase();

            if (statusUltimo.includes('entregue')) {
                entregue++;
            } else if (statusUltimo.includes('trânsito') || statusUltimo.includes('transferência') || statusUltimo.includes('saiu')) {
                emTransito++;
            }
        }
    });

    document.getElementById('statTotal').textContent = total;
    document.getElementById('statEmTransito').textContent = emTransito;
    document.getElementById('statEntregue').textContent = entregue;
}

// ===== SERVICE WORKER (PWA) =====
let installPrompt = null;

if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js').catch(err => {
        console.log('Service Worker registration falhou:', err);
    });
}

// ===== INSTALL PROMPT (PWA) =====
window.addEventListener('beforeinstallprompt', (event) => {
    // Prevenir o prompt padrão do navegador
    event.preventDefault();
    installPrompt = event;

    // Mostrar o botão de instalação personalizado
    const promptDiv = document.getElementById('installPrompt');
    if (promptDiv) {
        promptDiv.style.display = 'block';
    }

    console.log('Prompt de instalação disponível');
});

// Quando o app é instalado
window.addEventListener('appinstalled', () => {
    console.log('App instalado com sucesso');
    const promptDiv = document.getElementById('installPrompt');
    if (promptDiv) {
        promptDiv.style.display = 'none';
    }
    installPrompt = null;
});

// Botão de instalar
document.addEventListener('DOMContentLoaded', () => {
    const btnInstalar = document.getElementById('btnInstalar');
    const btnFecharInstall = document.getElementById('btnFecharInstall');

    if (btnInstalar) {
        btnInstalar.addEventListener('click', async () => {
            if (installPrompt) {
                installPrompt.prompt();
                const result = await installPrompt.userChoice;

                if (result.outcome === 'accepted') {
                    console.log('Usuário aceitou instalar o app');
                } else {
                    console.log('Usuário recusou instalar o app');
                }

                installPrompt = null;
                const promptDiv = document.getElementById('installPrompt');
                if (promptDiv) {
                    promptDiv.style.display = 'none';
                }
            }
        });
    }

    if (btnFecharInstall) {
        btnFecharInstall.addEventListener('click', () => {
            const promptDiv = document.getElementById('installPrompt');
            if (promptDiv) {
                promptDiv.style.display = 'none';
            }
        });
    }
});

# 📦 Rastreador de Encomendas

Um **aplicativo web moderno e responsivo** para rastrear encomendas dos Correios em tempo real com notificações automáticas, dark mode e instalação como PWA.

## ✨ Características

### 🎨 **Design & UX**
- ✅ Interface corporativa moderna com paleta azul profissional
- ✅ Dark mode totalmente integrado
- ✅ Design mobile-first responsivo (funciona em qualquer dispositivo)
- ✅ Animações suaves e transições elegantes
- ✅ 10 ícones SVG customizados profissionais
- ✅ Tipografia premium (Poppins, Inter, JetBrains Mono)

### 📱 **PWA (Progressive Web App)**
- ✅ Instalável como app nativo no celular
- ✅ Funciona offline (Service Worker)
- ✅ Ícone bonito na tela inicial
- ✅ Carregamento rápido
- ✅ Notificações push nativas

### 🔔 **Notificações**
- ✅ Notificação ao adicionar encomenda
- ✅ Notificações automáticas de atualização de status
- ✅ Sincronização automática a cada 5 minutos
- ✅ Notificações em tempo real com localização

### 🎯 **Funcionalidades**
- ✅ Adicionar/remover encomendas
- ✅ Filtro de encomendas (ativas/todas)
- ✅ Histórico completo de rastreamento
- ✅ Estatísticas em tempo real (Total, Em Trânsito, Entregues)
- ✅ Busca rápida e intuitiva
- ✅ Interface colapsável para adicionar encomendas

### 🔐 **Autenticação & Segurança**
- ✅ Sistema de login/registro
- ✅ Autenticação JWT
- ✅ Dados salvos localmente no localStorage
- ✅ HTTPS ready

## 🚀 Como Usar

### Instalação Local

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/rastreador-correios.git
cd rastreador-correios

# Estrutura do projeto
frontend/          # Aplicação web (HTML, CSS, JS)
├── index.html
├── login.html
├── styles.css
├── app.js
├── login.js
├── manifest.json
├── sw.js
└── icons/         # Ícones SVG customizados

backend/           # API (Python/Node.js)
├── app.py         # ou app.js
├── requirements.txt
└── config.py
```

### Desenvolvimento

1. **Frontend** - Abra `frontend/login.html` no navegador
2. **Backend** - Configure variáveis de ambiente em `.env` (não enviado ao repo)

## 📲 Instalação no Celular

### Android
1. Abra o app no Chrome/Edge
2. Clique em "Instalar" quando aparecer o prompt
3. O app aparecerá como ícone na tela inicial

### iPhone/iPad
1. Abra no Safari
2. Clique no ícone de compartilhamento (⬆️)
3. Selecione "Adicionar à Tela Inicial"

## 🎨 Paleta de Cores

```
Primária:        #0066CC (Azul Corporativo)
Primária Escura: #0052A3 (Hover/Active)
Accent:          #00B4D8 (Teal)
Texto:           #1A202C (Gray-900)
Texto Secundário: #64748B (Gray-500)
Background:      #FFFFFF (Modo Claro)
Dark Background: #0F172A (Modo Escuro)
```

## 🔧 Tecnologias

### Frontend
- **HTML5** - Estrutura semântica
- **CSS3** - Design system com CSS variables
- **JavaScript** - Vanilla JS (sem frameworks)
- **PWA** - Service Worker, Manifest JSON
- **APIs** - Fetch API, Notification API, localStorage

### Backend
- Python/Flask ou Node.js/Express
- JWT para autenticação
- APIs de rastreamento dos Correios

## 📋 Requisitos

- **Node.js** 14+ (se usar Node.js no backend)
- **Python** 3.8+ (se usar Python)
- **Navegador moderno** com suporte a PWA
- **HTTPS** para funcionalidades de PWA em produção

## ⚙️ Variáveis de Ambiente

⚠️ **IMPORTANTE**: Não envie credenciais para o repositório!

Crie um arquivo `.env` na raiz (não será versionado):
```
API_KEY=sua_chave_api_aqui
DATABASE_URL=sua_url_db_aqui
JWT_SECRET=seu_secret_jwt_aqui
```

## 🎯 Roadmap

- [ ] Integração com mais fornecedoras (Sedex, Loggi, etc)
- [ ] Dashboard com gráficos de entregas
- [ ] Compartilhamento de rastreamentos
- [ ] Backup automático na nuvem
- [ ] Modo offline completo
- [ ] Múltiplos idiomas

## 📸 Screenshots

**Modo Claro**
- Interface limpa com fundo branco
- Cores azuis corporativas
- Ótima legibilidade

**Modo Escuro**
- Interface elegante com fundo escuro
- Reduz cansaço visual
- Transição suave entre temas

**PWA**
- Ícone profissional na tela inicial
- Funciona como app nativo
- Notificações push

## 📝 Licença

MIT License - Sinta-se livre para usar, modificar e distribuir

## 👨‍💻 Desenvolvido por

Seu Nome / Seu Portfolio
- [GitHub](https://github.com/seu-usuario)
- [LinkedIn](https://linkedin.com/in/seu-perfil)

## 🐛 Reportar Bugs

Encontrou um problema? [Abra uma issue](https://github.com/seu-usuario/rastreador-correios/issues)

---

**Feito com ❤️ como estudo de conceito em 2026**

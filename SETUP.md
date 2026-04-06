# 🚀 Guia de Setup e Deploy

## Ambiente Isolado na VPS

Seu projeto está completamente isolado em um **ambiente virtual Python** em:
```
~/rastreador-correios/
```

Isso garante que suas dependências não conflitem com outras aplicações na VPS.

## ✅ Estrutura Criada

```
rastreador-correios/
├── venv/                  ← Ambiente virtual isolado
├── backend/               ← API Flask (Python)
│   ├── app.py            ← Aplicação principal
│   ├── models.py         ← Banco de dados
│   ├── routes.py         ← Endpoints da API
│   └── sincronizador.py  ← Sincroniza com Correios
├── frontend/             ← Interface web (HTML/CSS/JS)
│   ├── index.html        ← Página principal
│   ├── styles.css        ← Design responsivo
│   ├── app.js           ← Lógica JavaScript
│   ├── sw.js            ← Service Worker (PWA)
│   └── manifest.json    ← Configuração PWA
├── config/              ← Configurações
│   ├── nginx.conf       ← Proxy reverso
│   └── rastreador.service ← Serviço systemd
├── logs/                ← Logs da aplicação
├── .env                 ← Variáveis de ambiente
├── requirements.txt     ← Dependências Python
├── Dockerfile          ← Container Docker
├── docker-compose.yml  ← Orquestração
├── start.sh           ← Script de inicialização
└── README.md          ← Documentação
```

## 🎯 3 Formas de Rodar

### Opção 1: Script de Inicialização (Mais Fácil)

```bash
cd ~/rastreador-correios
./start.sh
```

**Saída esperada:**
```
================================
Rastreador de Encomendas
================================

Ativando ambiente virtual...
Instalando dependências...
Iniciando servidor Flask...
🌐 Acesse: http://localhost:5000
📱 No celular: http://<seu-ip-vps>:5000
```

### Opção 2: Comando Manual

```bash
# Entrar no diretório
cd ~/rastreador-correios

# Ativar ambiente virtual
source venv/bin/activate

# Iniciar servidor (saída será em http://localhost:5000)
python -m flask run --host=0.0.0.0 --port=5000
```

### Opção 3: Docker (Mais Isolado)

```bash
cd ~/rastreador-correios
docker-compose up -d

# Ver logs em tempo real
docker-compose logs -f web

# Parar
docker-compose down
```

## 📱 Acessar na VPS

### Descobrir IP da VPS
```bash
curl ifconfig.me
# ou
hostname -I
```

### Acessar da aplicação

**No computador (localhost):**
```
http://localhost:5000
```

**No celular (mesma rede/VPS):**
```
http://<seu-ip-vps>:5000
```

**Exemplo:**
```
http://192.168.1.100:5000
```

## 🔒 Configuração de Produção

### 1. Editar .env para Produção

```bash
nano ~/rastreador-correios/.env
```

Alterar:
```env
FLASK_ENV=production        # ← IMPORTANTE
SECRET_KEY=gerar-chave-segura-aqui
DEBUG=False
```

**Gerar chave segura:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. Setup com Nginx + Systemd (Recomendado)

#### A. Criar arquivo de serviço

```bash
sudo nano /etc/systemd/system/rastreador.service
```

Colar conteúdo (já está em `config/rastreador.service`):
```ini
[Unit]
Description=Rastreador de Encomendas Correios
After=network.target

[Service]
Type=simple
User=claude
WorkingDirectory=/home/claude/rastreador-correios
Environment="PATH=/home/claude/rastreador-correios/venv/bin"
ExecStart=/home/claude/rastreador-correios/venv/bin/python -m flask run --host=127.0.0.1 --port=5000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### B. Ativar serviço

```bash
# Recarregar systemd
sudo systemctl daemon-reload

# Ativar inicialização automática
sudo systemctl enable rastreador

# Iniciar serviço
sudo systemctl start rastreador

# Verificar status
sudo systemctl status rastreador

# Ver logs
journalctl -u rastreador -f
```

#### C. Configurar Nginx

```bash
sudo nano /etc/nginx/sites-available/rastreador
```

Colar (já está em `config/nginx.conf`):
```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        root /home/claude/rastreador-correios/frontend;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Ativar:
```bash
sudo ln -s /etc/nginx/sites-available/rastreador /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 🔐 HTTPS (Recomendado para Produção)

### Com Let's Encrypt

```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-nginx

# Gerar certificado
sudo certbot --nginx -d seu-dominio.com

# Renovação automática
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

## 📊 Monitoramento

### Ver status do serviço
```bash
sudo systemctl status rastreador
```

### Ver logs em tempo real
```bash
journalctl -u rastreador -f
```

### Ver logs da API
```bash
tail -f ~/rastreador-correios/logs/error.log
tail -f ~/rastreador-correios/logs/access.log
```

### Reiniciar aplicação
```bash
sudo systemctl restart rastreador
```

## 🔧 Comandos Úteis

### Ativar ambiente virtual
```bash
source ~/rastreador-correios/venv/bin/activate
```

### Executar comandos Python
```bash
cd ~/rastreador-correios
source venv/bin/activate
python backend/app.py
```

### Limpar banco de dados (CUIDADO!)
```bash
cd ~/rastreador-correios
rm rastreador.db
source venv/bin/activate
python -c "from backend.app import db; db.create_all()"
```

### Ver processores usando porta 5000
```bash
lsof -i :5000
```

### Parar processo na porta 5000
```bash
kill -9 $(lsof -t -i :5000)
```

## 🐛 Troubleshooting

### Erro: "Permission denied"
```bash
chmod +x ~/rastreador-correios/start.sh
```

### Erro: "Module not found"
```bash
source ~/rastreador-correios/venv/bin/activate
pip install -r requirements.txt
```

### Erro: "Porta 5000 em uso"
```bash
# Matar processo
sudo systemctl stop rastreador

# Ou manualmente
kill -9 $(lsof -t -i :5000)
```

### Notificações não funcionam
1. Verificar se navegador permite notificações
2. Service Worker deve estar ativo
3. Browser deve estar em primeiro plano

### Encomendas não atualizam
1. Verificar logs: `journalctl -u rastreador -f`
2. Implementar sincronização com API Correios
3. Ver `backend/sincronizador.py`

## 🌐 Integração com Correios

Para integração real:

1. Acessar: https://www.correios.com.br/
2. Solicitar acesso à API de rastreamento
3. Obter chave de API
4. Adicionar ao `.env`:
   ```env
   CORREIOS_API_KEY=sua-chave-aqui
   ```
5. Implementar em `backend/sincronizador.py`

## 📝 Backup

### Fazer backup do banco de dados
```bash
cp ~/rastreador-correios/rastreador.db ~/rastreador-correios/rastreador.db.backup
```

### Fazer backup completo
```bash
tar -czf ~/rastreador-correios-backup.tar.gz ~/rastreador-correios/
```

## 🎯 Próximos Passos

1. ✅ Aplicação rodando
2. ⏭️ Configurar domínio (DNS apontando para VPS)
3. ⏭️ Instalar SSL (HTTPS)
4. ⏭️ Integrar com API Correios
5. ⏭️ Adicionar autenticação de usuários
6. ⏭️ Personalizar para suas encomendas

## 📞 Suporte

Em caso de dúvidas:
1. Verificar `README.md`
2. Ver logs: `journalctl -u rastreador -f`
3. Testar API: `curl http://localhost:5000/health`

---

**Tudo pronto! 🎉 Sua aplicação está isolada e funcional na VPS.**

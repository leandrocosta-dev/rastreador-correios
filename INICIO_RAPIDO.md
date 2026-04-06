# ⚡ Início Rápido (5 minutos)

## 1️⃣ Iniciar a Aplicação

```bash
cd ~/rastreador-correios
./start.sh
```

Você verá:
```
🌐 Acesse: http://localhost:5000
📱 No celular: http://<seu-ip-vps>:5000
```

## 2️⃣ Acessar no Navegador

**No PC/Mac:**
```
http://localhost:5000
```

**No Celular (mesma rede):**
```
http://<seu-ip-da-vps>:5000
```

Para descobrir IP da VPS:
```bash
curl ifconfig.me
```

## 3️⃣ Adicionar uma Encomenda

1. Preencha o formulário:
   - **Código de Rastreio**: `AA123456789BR`
   - **Título**: `Monitor Samsung`

2. Clique em "Adicionar Encomenda"

3. Veja aparecer na lista

## 4️⃣ Acompanhar em Tempo Real

- Lista atualiza a cada 5 segundos
- Clique em uma encomenda para ver histórico
- Receba notificações de movimentações

## 5️⃣ Instalar como App (PWA)

### Android:
1. Menu (⋮) → "Instalar app"

### iOS:
1. Compartilhar → "Adicionar à Tela Inicial"

## 🛑 Para Parar

```bash
Pressione Ctrl+C no terminal
```

## 🔗 Links Úteis

- **Documentação completa**: [README.md](README.md)
- **Setup em Produção**: [SETUP.md](SETUP.md)
- **API REST**: Ver endpoints em `backend/routes.py`

## 📱 Testar API

```bash
# Listar encomendas
curl http://localhost:5000/api/encomendas

# Saúde da app
curl http://localhost:5000/health
```

## 🔧 Configurações

Editar variáveis de ambiente:
```bash
nano ~/rastreador-correios/.env
```

Mudar porta (padrão 5000):
```env
PORT=8000
```

## 💡 Próximos Passos

- [ ] Adicionar suas encomendas reais
- [ ] Integrar com API Correios
- [ ] Configurar HTTPS
- [ ] Instalar em produção na VPS

---

**Pronto! 🎉 Você já está rastreando suas encomendas!**

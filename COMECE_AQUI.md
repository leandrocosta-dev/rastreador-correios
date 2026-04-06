# 🚀 Comece a Testar Agora!

## ✅ Tudo Pronto Para Funcionar

Todas as dependências foram instaladas e as chaves de segurança já foram geradas.

---

## 🏃 Iniciando o Servidor (3 segundos)

Execute este comando no terminal:

```bash
bash ~/rastreador-correios/run.sh
```

Você verá:
```
🚀 Iniciando Rastreador de Encomendas...
📍 Servidor rodando em: http://localhost:5000
📱 Para acessar no celular: http://SEU_IP_DO_COMPUTADOR:5000
```

---

## 📱 Acessar no Celular

1. **Descubra o IP do seu computador:**
   ```bash
   ifconfig | grep "inet "
   ```
   Procure por algo como `192.168.x.x` ou `172.x.x.x`

2. **No celular, acesse:**
   ```
   http://SEU_IP_AQUI:5000
   ```

   Exemplo: `http://192.168.1.100:5000`

3. **Se estiver na mesma rede WiFi, funciona!** ✅

---

## 📝 Teste Agora: Criar Conta

1. Clique em **"Registrar"**
2. Preencha:
   - **Nome:** Seu Nome
   - **Email:** seu@email.com
   - **Senha:** Use uma forte! Exemplo: `Senha@123`
     - Mínimo 8 caracteres
     - 1 letra maiúscula (A-Z)
     - 1 letra minúscula (a-z)
     - 1 número (0-9)
   - **Confirmar:** Repita a senha

3. Clique em **Registrar**

4. ✅ Pronto! Você foi autenticado com segurança!

---

## ✨ Funcionalidades Disponíveis

- ✅ **Login/Registro seguro com JWT**
- ✅ **Adicionar encomendas** com código de rastreio
- ✅ **Ver histórico** de movimentações
- ✅ **Modo escuro** (botão 🌙 no header)
- ✅ **Sair** da conta (botão 🚪 no header)
- ✅ **Sincronização automática** a cada 5 minutos
- ✅ **Arquivar encomendas**
- ✅ **Deletar encomendas**

---

## 🔒 Segurança Implementada

| Proteção | Status |
|----------|--------|
| Senhas com hash bcrypt | ✅ |
| Autenticação JWT | ✅ |
| Rate limiting (força bruta) | ✅ |
| Validação de email | ✅ |
| Sanitização de entrada | ✅ |
| Headers de segurança HTTP | ✅ |
| Isolamento de dados por usuário | ✅ |
| Logs de segurança | ✅ |
| **Zero dependências suspeitas** | ✅ |

> Usando apenas `fetch` nativo do JavaScript - sem axios ou outras libs problemáticas!

---

## 🧪 Teste de Segurança

1. **Tente criar conta com senha fraca:**
   - `senha` → ❌ Muito curta
   - `Senha123` → ✅ Válida

2. **Tente acessar dados de outro usuário:**
   - Não é possível! Cada usuário vê apenas suas encomendas

3. **Tente 6 logins errados:**
   - Após 5 falhas, bloqueado por 15 minutos!

---

## 🛑 Parar o Servidor

Pressione no terminal:
```
Ctrl + C
```

---

## 📚 Arquivos Importantes

| Arquivo | Descrição |
|---------|-----------|
| `run.sh` | Script para iniciar servidor |
| `SECURITY.md` | Documentação completa de segurança |
| `SETUP_SEGURANCA.md` | Instruções de setup detalhadas |
| `.env` | Variáveis de ambiente (NÃO commitar!) |
| `backend/` | Código Python (API) |
| `frontend/` | Código JavaScript (UI) |

---

## ❓ Se Algo Der Errado

### Erro: "Port 5000 is already in use"
```bash
# Matar processo na porta 5000
lsof -ti:5000 | xargs kill -9
# Tentar novamente
bash ~/rastreador-correios/run.sh
```

### Erro: "Token inválido"
- Fazer logout e login novamente
- Limpar localStorage (Inspetor → Application → Local Storage)

### Erro: "Muitas tentativas"
- Aguarde 15 minutos e tente novamente

---

## 🎉 Pronto!

Tudo está configurado e seguro. Bom teste!

Para mais detalhes, leia:
- `SECURITY.md` - Sobre as proteções
- `SETUP_SEGURANCA.md` - Guia técnico completo

---

**Última atualização:** 2026-04-01 16:00

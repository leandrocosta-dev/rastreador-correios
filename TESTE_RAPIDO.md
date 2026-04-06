# ⚡ Teste Rápido (5 minutos)

## 1️⃣ Iniciar Servidor

```bash
bash ~/rastreador-correios/run.sh
```

Você deve ver:
```
🚀 Iniciando Rastreador de Encomendas...
📍 Servidor rodando em: http://localhost:5000
📱 Para acessar no celular: http://SEU_IP_DO_COMPUTADOR:5000
```

✅ Se viu isso = OK!

---

## 2️⃣ Testar no Navegador

Abra: **http://localhost:5000**

Você deve ver:
- 📦 Logo do Rastreador
- "Rastreador de Encomendas" como título
- Botão "Registrar" visível

✅ Se viu isso = OK!

---

## 3️⃣ Registrar Conta de Teste

Clique em **"Registrar"** e preencha:

```
Nome:             João Silva
Email:            joao@test.com
Senha:            Teste@123
Confirmar Senha:  Teste@123
```

Clique **"Registrar"**

Você deve ver:
- ✅ "Conta criada! Fazendo login..."
- Redirecionado para página inicial
- Header com "📦 Rastreador de Encomendas"
- Botão 🌙 (tema) e 🚪 (logout) no topo

✅ Se conseguiu = OK!

---

## 4️⃣ Verificar Token JWT

Abra o **Inspetor** do navegador (F12):
1. Vá para **Application** ou **Storage**
2. Procure por **Local Storage**
3. Procure por:
   - `token` → Deve ter um valor longo (JWT)
   - `usuario` → Deve ter {"id":"...", "email":"..."}

✅ Se viu os dados = OK!

---

## 5️⃣ Testar Adicionar Encomenda

Preencha:
```
Código de Rastreio:  AA123456789BR
Título:             Tablet Samsung
```

Clique **"Adicionar Encomenda"**

Você deve ver:
- ✅ Mensagem "Encomenda adicionada com sucesso!"
- Card da encomenda aparecendo
- Status mostrando "Desconhecido"

✅ Se conseguiu = OK!

---

## 6️⃣ Testar Logout

Clique no botão **🚪 Sair** no topo direito

Você deve ser:
- Redirecionado para **login.html**
- Vazio localStorage (token removido)

✅ Se conseguiu = OK!

---

## 7️⃣ Testar no Celular

1. **Descobrir IP do computador:**
   ```bash
   # No outro terminal
   hostname -I
   ```
   Exemplo: `192.168.1.100`

2. **No celular, na mesma WiFi:**
   ```
   http://192.168.1.100:5000
   ```

3. **Testar:**
   - Registrar uma conta
   - Adicionar encomenda
   - Ver funcionando igual ao computador

✅ Se funcionou = OK!

---

## 🧪 Testes de Segurança

### Teste 1: Senha Fraca
Tente registrar com:
- Senha: `123` → ❌ Deve recusar
- Mensagem: "Senha deve ter pelo menos 8 caracteres"

### Teste 2: Email Inválido
Tente registrar com:
- Email: `email_invalido` → ❌ Deve recusar
- Mensagem: "Email inválido"

### Teste 3: Rate Limiting
Tente fazer login 6 vezes com email errado:
- 1ª tentativa → ❌ "Email ou senha incorretos"
- 2ª tentativa → ❌ "Email ou senha incorretos"
- ...
- 6ª tentativa → 🔒 "Muitas tentativas. Tente novamente em 15 minutos"

### Teste 4: Isolamento de Dados
1. Crie 2 contas diferentes (com 2 navegadores/incógnita)
2. Conta A: Adicione encomenda "Pacote A"
3. Conta B: Adicione encomenda "Pacote B"
4. Conta A: Você vê apenas "Pacote A" ✅
5. Conta B: Você vê apenas "Pacote B" ✅

---

## ✅ Checklist Final

- [ ] Servidor iniciou com sucesso
- [ ] Página carrega em http://localhost:5000
- [ ] Conseguiu registrar conta
- [ ] Token JWT aparece em Local Storage
- [ ] Adicionou encomenda com sucesso
- [ ] Logout redireciona para login
- [ ] Funciona no celular na mesma WiFi
- [ ] Testes de segurança passaram

---

## 🎉 Resultado

Se conseguiu marcar tudo ✅, a aplicação está **100% funcionando com segurança!**

### Tecnologia Utilizada:
- ✅ Fetch nativo (zero axios!)
- ✅ JWT tokens (autenticação moderna)
- ✅ Bcrypt passwords (senhas seguras)
- ✅ Rate limiting (anti-brute-force)
- ✅ Headers HTTP seguro (anti-XSS, anti-clickjacking)

---

## 🆘 Se Algo Não Funcionar

### Porta já em uso?
```bash
# Matar processo na porta 5000
lsof -ti:5000 | xargs kill -9
```

### Token não aparece?
```bash
# Limpar cache do navegador
Ctrl+Shift+Delete → Limpar tudo → OK
```

### Erro no servidor?
```bash
# Ver logs detalhados
tail -f ~/rastreador-correios/backend/rastreador.db
```

### Reset completo:
```bash
# Deletar banco
rm ~/rastreador-correios/backend/rastreador.db
# Reiniciar servidor
bash ~/rastreador-correios/run.sh
```

---

## 📞 Próximos Passos

Depois de testar tudo, você pode:

1. **Adicionar mais funcionalidades**
   - Notificações push
   - Histórico completo
   - Estatísticas avançadas

2. **Preparar para produção**
   - Usar PostgreSQL
   - Configurar HTTPS
   - Usar Gunicorn

3. **Deploy em VPS**
   - Configurar Nginx
   - Ativar SSL/TLS
   - Configurar domínio

---

**Bom teste! 🚀**

Se precisar de ajuda, leia:
- `COMECE_AQUI.md` - Instruções iniciais
- `SECURITY.md` - Documentação de segurança
- `RESUMO_IMPLEMENTACAO.md` - Tudo que foi feito

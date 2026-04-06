# 🔐 Setup de Segurança - Rastreador de Encomendas

## ✅ Implementações de Segurança Concluídas

### 1. **Autenticação JWT**
- ✅ Tokens JWT com expiração de 24 horas
- ✅ Header `Authorization: Bearer <token>`
- ✅ Middleware de autenticação para proteger rotas
- ✅ Validação de token em todas as operações

### 2. **Proteção de Senhas**
- ✅ Hashing bcrypt via werkzeug.security
- ✅ Validação de força de senha (8+ caracteres, maiúscula, minúscula, número)
- ✅ Rate limiting: 5 tentativas máximas em 15 minutos

### 3. **Validação de Entrada**
- ✅ Validação de email com email-validator
- ✅ Sanitização de strings
- ✅ Limites de tamanho (mín/máx de caracteres)

### 4. **Headers de Segurança HTTP**
- ✅ X-Content-Type-Options: nosniff
- ✅ X-Frame-Options: SAMEORIGIN
- ✅ X-XSS-Protection
- ✅ Strict-Transport-Security (HSTS)
- ✅ Content-Security-Policy
- ✅ Referrer-Policy

### 5. **Isolamento de Dados**
- ✅ Cada usuário só vê suas encomendas
- ✅ Validação de ownership em todas operações
- ✅ Logs de tentativas não autorizadas

### 6. **Logging de Segurança**
- ✅ Registro de login falhas
- ✅ Registro de tentativas não autorizadas
- ✅ Auditoria de operações críticas

---

## 🚀 Próximos Passos para Ativar

### Passo 1: Instalar Novas Dependências

```bash
# Ativar ambiente virtual
cd ~/rastreador-correios
source env/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

Novos pacotes adicionados:
- `PyJWT==2.8.1` - Para tokens JWT
- `email-validator==2.1.0` - Para validação de email

### Passo 2: Gerar Chaves Seguras

```bash
# Gerar chaves para produção
python security-setup.py
```

Exemplo de saída:
```
JWT_SECRET=vN7kP9mQ3xR8bL2wF4sT6yU1hJ5nZ...
SECRET_KEY=aB9cD3eF7gH2jK6mL4oP8qR1tV5xW...
```

### Passo 3: Atualizar .env

Edite o arquivo `.env` com as chaves geradas:

```env
# Segurança
JWT_SECRET=<sua-chave-segura-gerada>
SECRET_KEY=<sua-chave-secreta-gerada>

# Resto da configuração...
```

⚠️ **IMPORTANTE:** O arquivo `.env` está em `.gitignore` e nunca deve ser commitado!

### Passo 4: Resetar Banco de Dados

Como a schema mudou (adicionado usuario_id), precisamos resetar:

```bash
# Parar o servidor Flask se estiver rodando
# Ctrl+C no terminal

# Deletar banco antigo
rm ~/rastreador-correios/backend/rastreador.db

# Ao reiniciar, o banco será recriado automaticamente
```

### Passo 5: Reiniciar o Servidor

```bash
# Dentro do ambiente virtual
python backend/app.py

# Ou se usar Gunicorn em produção
gunicorn -w 4 -b 127.0.0.1:5000 backend.app:app
```

### Passo 6: Testar o Sistema

1. Acesse a aplicação
2. Clique em "Registrar"
3. Preencha:
   - **Nome:** Seu Nome
   - **Email:** seu@email.com
   - **Senha:** MudarMe123 (ou outra que atenda aos requisitos)
   - **Confirmar:** MudarMe123

4. Verifique:
   - ✅ Token JWT no localStorage (`Inspetor → Application → Local Storage → token`)
   - ✅ Acesso apenas às suas encomendas
   - ✅ Botão "Sair" funciona
   - ✅ Sem acesso a dados de outros usuários

---

## 🔒 Checklist de Segurança para Produção

- [ ] JWT_SECRET gerado e armazenado com segurança
- [ ] SECRET_KEY gerado e único por ambiente
- [ ] HTTPS/SSL configurado (Let's Encrypt já foi feito)
- [ ] Banco de dados usando PostgreSQL (não SQLite)
- [ ] Backups automáticos configurados
- [ ] Logging centralizado (opcional, recomendado)
- [ ] Rate limiting global configurado (Nginx/CloudFlare)
- [ ] WAF (Web Application Firewall) ativo
- [ ] Senhas dos administradores fortes
- [ ] 2FA (autenticação de dois fatores) - futuro

---

## 📋 Mudanças Realizadas

### Backend (`backend/`)
- ✅ `auth.py` - Reescrito com JWT, validação de força de senha, rate limiting
- ✅ `middleware.py` - Novo arquivo com decorator @requer_autenticacao
- ✅ `routes.py` - Atualizado para usar @requer_autenticacao
- ✅ `app.py` - Headers de segurança adicionados
- ✅ `requirements.txt` - PyJWT e email-validator adicionados

### Frontend (`frontend/`)
- ✅ `login.js` - Armazena token JWT no localStorage
- ✅ `app.js` - Usa fetchAPI() para adicionar token automaticamente

### Documentação
- ✅ `SECURITY.md` - Guia completo de segurança
- ✅ `security-setup.py` - Script para gerar chaves
- ✅ Este arquivo (SETUP_SEGURANCA.md)

---

## 🎯 Proteções Implementadas

| Vulnerabilidade | Proteção | Status |
|-----------------|----------|--------|
| SQL Injection | ORM + Input Validation | ✅ |
| XSS | Sanitização + CSP | ✅ |
| CSRF | CORS + Headers | ✅ |
| Força Bruta | Rate Limiting | ✅ |
| Acesso Não Autorizado | JWT + Ownership Check | ✅ |
| Senha Fraca | Validação de Força | ✅ |
| Session Hijacking | JWT Stateless | ✅ |
| Vazamento de Dados | Isolamento por Usuário | ✅ |
| MIME Sniffing | X-Content-Type-Options | ✅ |
| Clickjacking | X-Frame-Options | ✅ |

---

## 🆘 Troubleshooting

### Erro: "Token inválido ou expirado"
- Token JWT expirou (24 horas)
- Solução: Fazer login novamente

### Erro: "Muitas tentativas. Tente novamente em 15 minutos"
- Exceeded 5 failed login attempts
- Solução: Aguarde 15 minutos e tente novamente

### Erro: "Senha deve ter..."
- Senha não atende requisitos de força
- Solução: Use uma senha com maiúscula, minúscula, número e 8+ caracteres

### Token não aparece no localStorage
- Erro de CORS
- Solução: Verificar configuração de CORS no `app.py`

---

## 📚 Recursos Adicionais

- [JWT.io - JSON Web Tokens](https://jwt.io/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/latest/security/)
- [email-validator Documentation](https://github.com/JoshData/python-email-validator)

---

**Próxima revisão de segurança:** 2026-10-01

Se encontrar problemas, consulte `SECURITY.md` para mais detalhes.

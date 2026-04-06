# 🔒 Guia de Segurança - Rastreador de Encomendas

## Implementações de Segurança

### 1. **Autenticação com JWT (JSON Web Tokens)**
- Tokens JWT com expiração de 24 horas
- Tokens enviados via header `Authorization: Bearer <token>`
- Sem envio de credenciais ou IDs de usuário em requisições
- Validação de token em todas as rotas protegidas

**Proteção contra:**
- Sequestro de sessão
- Acesso não autorizado

### 2. **Hashing de Senhas**
- Senhas criptografadas com `werkzeug.security` (bcrypt equivalente)
- Hash nunca é armazenado em texto plano
- Verificação segura contra timing attacks

**Proteção contra:**
- Roubo de banco de dados
- Acesso a senhas

### 3. **Validação de Força de Senha**
Requisitos obrigatórios:
- Mínimo de 8 caracteres
- Pelo menos 1 letra maiúscula
- Pelo menos 1 letra minúscula
- Pelo menos 1 número

**Proteção contra:**
- Força bruta com senhas fracas

### 4. **Rate Limiting**
- Máximo de 5 tentativas de login em 15 minutos
- Bloqueio temporário após exceeder limite
- Registro de tentativas falhas

**Proteção contra:**
- Ataques de força bruta
- Dicionário de passwords

### 5. **Validação de Entrada (Input Validation)**
- Validação de email com `email-validator`
- Sanitização de strings (remoção de caracteres de controle)
- Validação de comprimento (mín/máx de caracteres)
- Validação de tipo de dados

**Proteção contra:**
- SQL Injection (SQLAlchemy ORM já protege)
- XSS (Cross-Site Scripting)
- Armazenamento de dados maliciosos

### 6. **Headers de Segurança**
Implementados headers HTTP:
- `X-Content-Type-Options: nosniff` - Previne MIME type sniffing
- `X-Frame-Options: SAMEORIGIN` - Previne clickjacking
- `X-XSS-Protection: 1; mode=block` - Proteção contra XSS
- `Strict-Transport-Security: max-age=31536000` - Force HTTPS
- `Content-Security-Policy` - Controla recursos carregados
- `Referrer-Policy` - Controla informações de referência

**Proteção contra:**
- Ataques de click-jacking
- MIME type sniffing
- XSS
- Man-in-the-middle (com HTTPS)

### 7. **Isolamento de Dados por Usuário**
- Cada usuário só acessa suas próprias encomendas
- Validação de ownership em todas as operações
- Logs de tentativas não autorizadas

**Proteção contra:**
- Acesso horizontal a dados de outros usuários
- Vazamento de dados pessoais

### 8. **Logging de Segurança**
- Registro de tentativas de login falhadas
- Registro de tentativas de acesso não autorizado
- Registro de operações críticas (criação, deletar)
- Nível de logging: `DEBUG` em desenvolvimento, `INFO` em produção

**Proteção contra:**
- Detecção de ataques em andamento
- Auditoria de ações suspeitas

## Variáveis de Ambiente Críticas

```env
# DEVE ser uma string aleatória forte em produção
JWT_SECRET=sua-chave-jwt-muito-secreta-com-32-caracteres-aleatorios

# DEVE ser diferente em cada ambiente
SECRET_KEY=sua-chave-secreta-unica-por-ambiente
```

## Boas Práticas em Produção

### Antes de publicar em produção:

1. **Gerar chaves fortes**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Ativar HTTPS**
   - Certificado SSL/TLS obrigatório
   - Redirecionar HTTP → HTTPS
   - `STRICT-TRANSPORT-SECURITY` já configurado

3. **Variáveis de ambiente**
   - Usar sistema seguro de gerenciamento (AWS Secrets Manager, HashiCorp Vault)
   - Nunca commitar chaves no git
   - `.env` deve estar em `.gitignore`

4. **Banco de dados**
   - Usar PostgreSQL em produção (melhor que SQLite)
   - Backups regulares criptografados
   - Restringir acesso à rede

5. **Servidor**
   - Usar nginx/Apache como reverse proxy
   - Restrição de taxa de requisição (rate limiting global)
   - Firewall configurado
   - Atualizações de segurança regulares

6. **Monitoramento**
   - Logs centralizados (ELK, Splunk)
   - Alertas para atividades suspeitas
   - Monitoramento de performance

7. **Dependências**
   ```bash
   pip install --upgrade pip
   pip check  # Verificar vulnerabilidades
   safety check  # Verificar packages conhecidos com CVE
   ```

## Cenários de Ataque Cobertos

| Ataque | Proteção | Status |
|--------|----------|--------|
| SQL Injection | SQLAlchemy ORM + Input Validation | ✅ |
| XSS | Sanitização de entrada + CSP Headers | ✅ |
| CSRF | CORS configurado + Validação de origem | ✅ |
| Força Bruta | Rate Limiting (5 tentativas/15min) | ✅ |
| Acesso não autorizado | JWT + Validação de ownership | ✅ |
| Man-in-the-middle | HTTPS + HSTS | ✅ (com HTTPS) |
| Sequestro de sessão | JWT stateless | ✅ |
| Vazamento de dados | Isolamento por usuário + Logs | ✅ |
| Senha fraca | Validação de força | ✅ |
| Exposição de chaves | Variáveis de ambiente | ✅ |

## Resposta a Incidentes

### Se houver suspeita de comprometimento:

1. **Imediatamente:**
   - Revisar logs
   - Verificar último login legítimo
   - Notificar usuário afetado

2. **Curto prazo:**
   - Forçar reset de senha
   - Revogar tokens antigos
   - Aumentar monitoramento

3. **Médio prazo:**
   - Auditoria de segurança
   - Atualizar dependências
   - Revis archivoãr políticas

## Contatos e Recursos

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **NIST Cybersecurity Framework**: https://www.nist.gov/cyberframework
- **CWE (Common Weakness Enumeration)**: https://cwe.mitre.org/

---

**Última atualização:** 2026-04-01
**Versão:** 1.0

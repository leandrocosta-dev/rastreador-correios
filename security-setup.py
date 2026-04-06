#!/usr/bin/env python3
"""
Script para configurar chaves de segurança for produção
Gera chaves aleatórias fortes para JWT_SECRET e SECRET_KEY
"""

import secrets
import sys

def gerar_chave_segura(tamanho=32):
    """Gera uma chave aleatória segura"""
    return secrets.token_urlsafe(tamanho)

def main():
    print("=" * 60)
    print("🔐 Gerador de Chaves de Segurança")
    print("=" * 60)
    print()

    # Gerar JWT_SECRET
    jwt_secret = gerar_chave_segura(32)
    print("📝 JWT_SECRET (para tokens):")
    print(f"   {jwt_secret}")
    print()

    # Gerar SECRET_KEY
    secret_key = gerar_chave_segura(32)
    print("📝 SECRET_KEY (para sessões):")
    print(f"   {secret_key}")
    print()

    # Mostrar como usar no .env
    print("=" * 60)
    print("📄 Adicione ao arquivo .env:")
    print("=" * 60)
    print()
    print("JWT_SECRET=" + jwt_secret)
    print("SECRET_KEY=" + secret_key)
    print()

    print("=" * 60)
    print("⚠️  INSTRUÇÕES IMPORTANTES")
    print("=" * 60)
    print()
    print("1. ✅ Copie as chaves acima para o arquivo .env")
    print("2. ✅ Remova o arquivo .env do git (já está em .gitignore)")
    print("3. ✅ Nunca compartilhe essas chaves")
    print("4. ✅ Use diferentes chaves para cada ambiente")
    print("5. ✅ Regenere as chaves se suspeitar de comprometimento")
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada.")
        sys.exit(0)

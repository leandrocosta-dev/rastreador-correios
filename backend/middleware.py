"""
Middleware de autenticação e segurança
"""
from flask import request, jsonify
from functools import wraps
import jwt
import os
import logging

logger = logging.getLogger(__name__)

JWT_SECRET = os.getenv('JWT_SECRET', 'seu-secret-key-muito-seguro-em-producao')

def requer_autenticacao(f):
    """Decorator para proteger rotas que requerem autenticação com JWT"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None

        # Procurar token no header Authorization
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Formato de token inválido'}), 401

        if not token:
            return jsonify({'error': 'Token não fornecido'}), 401

        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            usuario_id = payload.get('usuario_id')

            if not usuario_id:
                return jsonify({'error': 'Token inválido'}), 401

            # Adicionar usuario_id ao contexto da request
            request.usuario_id = usuario_id
            return f(*args, **kwargs)

        except jwt.ExpiredSignatureError:
            logger.warning("Token expirado")
            return jsonify({'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            logger.warning("Token inválido")
            return jsonify({'error': 'Token inválido'}), 401

    return decorated_function

def sanitizar_string(texto):
    """Remove caracteres perigosos de strings"""
    if not isinstance(texto, str):
        return texto
    # Remove caracteres de controle e outros caracteres suspeitos
    return ''.join(c for c in texto if ord(c) >= 32 or c in '\n\t')

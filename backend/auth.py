"""
Rotas de autenticação com JWT e proteções de segurança
"""
from flask import Blueprint, request, jsonify
from .app import db
from .models import Usuario
import logging
import jwt
import os
from datetime import datetime, timedelta
from email_validator import validate_email, EmailNotValidError
from functools import wraps
import re

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# Configurações de segurança
JWT_SECRET = os.getenv('JWT_SECRET', 'seu-secret-key-muito-seguro-em-producao')
JWT_EXPIRATION_HOURS = 24
MIN_PASSWORD_LENGTH = 8
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_TIME_MINUTES = 15

# Dicionário em memória para rastrear tentativas de login (em produção, usar Redis)
login_attempts = {}

def validar_email(email):
    """Valida formato de email"""
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False

def validar_senha(senha):
    """Valida força de senha
    Requisitos:
    - Mínimo 8 caracteres
    - Pelo menos 1 letra maiúscula
    - Pelo menos 1 letra minúscula
    - Pelo menos 1 número
    """
    if len(senha) < MIN_PASSWORD_LENGTH:
        return False, f'Senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres'

    if not re.search(r'[A-Z]', senha):
        return False, 'Senha deve conter pelo menos 1 letra maiúscula'

    if not re.search(r'[a-z]', senha):
        return False, 'Senha deve conter pelo menos 1 letra minúscula'

    if not re.search(r'[0-9]', senha):
        return False, 'Senha deve conter pelo menos 1 número'

    return True, 'OK'

def gerar_token_jwt(usuario_id):
    """Gera token JWT para o usuário"""
    payload = {
        'usuario_id': usuario_id,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

def verificar_token_jwt(token):
    """Verifica e decodifica token JWT"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload.get('usuario_id')
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def verificar_rate_limit(email):
    """Verifica se o usuário excedeu o limite de tentativas de login"""
    agora = datetime.utcnow()

    if email not in login_attempts:
        login_attempts[email] = []

    # Remover tentativas antigas
    login_attempts[email] = [
        t for t in login_attempts[email]
        if (agora - t).total_seconds() < LOCKOUT_TIME_MINUTES * 60
    ]

    if len(login_attempts[email]) >= MAX_LOGIN_ATTEMPTS:
        return False

    return True

def registrar_tentativa_falha(email):
    """Registra uma tentativa de login falha"""
    if email not in login_attempts:
        login_attempts[email] = []
    login_attempts[email].append(datetime.utcnow())

def limpar_tentativas(email):
    """Limpa tentativas após login bem-sucedido"""
    if email in login_attempts:
        login_attempts[email] = []

@auth_bp.route('/registrar', methods=['POST'])
def registrar():
    """Registra novo usuário com validações de segurança"""
    try:
        data = request.get_json()

        if not data.get('email') or not data.get('senha') or not data.get('nome'):
            return jsonify({'error': 'Email, senha e nome são obrigatórios'}), 400

        # Validar email
        email = data['email'].strip().lower()
        if not validar_email(email):
            return jsonify({'error': 'Email inválido'}), 400

        # Validar comprimento do nome
        nome = data['nome'].strip()
        if len(nome) < 3 or len(nome) > 120:
            return jsonify({'error': 'Nome deve ter entre 3 e 120 caracteres'}), 400

        # Validar força da senha
        valido, mensagem = validar_senha(data['senha'])
        if not valido:
            return jsonify({'error': mensagem}), 400

        # Verificar se email já existe
        existente = Usuario.query.filter_by(email=email).first()
        if existente:
            logger.warning(f"Tentativa de registrar email duplicado: {email}")
            return jsonify({'error': 'Email já cadastrado'}), 409

        # Criar novo usuário
        usuario = Usuario(
            email=email,
            nome=nome
        )
        usuario.definir_senha(data['senha'])

        db.session.add(usuario)
        db.session.commit()

        # Gerar token JWT
        token = gerar_token_jwt(usuario.id)

        logger.info(f"Novo usuário registrado: {usuario.email}")
        return jsonify({
            'message': 'Usuário registrado com sucesso',
            'token': token,
            'usuario': usuario.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao registrar: {str(e)}")
        return jsonify({'error': 'Erro ao registrar'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login do usuário com proteção contra força bruta"""
    try:
        data = request.get_json()

        if not data.get('email') or not data.get('senha'):
            return jsonify({'error': 'Email e senha são obrigatórios'}), 400

        email = data['email'].strip().lower()

        # Verificar rate limit
        if not verificar_rate_limit(email):
            logger.warning(f"Limite de tentativas excedido: {email}")
            return jsonify({'error': 'Muitas tentativas. Tente novamente em 15 minutos'}), 429

        usuario = Usuario.query.filter_by(email=email).first()

        if not usuario or not usuario.verificar_senha(data['senha']):
            registrar_tentativa_falha(email)
            logger.warning(f"Tentativa de login falhada: {email}")
            return jsonify({'error': 'Email ou senha incorretos'}), 401

        # Limpar tentativas após sucesso
        limpar_tentativas(email)

        # Gerar token JWT
        token = gerar_token_jwt(usuario.id)

        logger.info(f"Usuário logado com sucesso: {usuario.email}")
        return jsonify({
            'message': 'Login realizado com sucesso',
            'token': token,
            'usuario': usuario.to_dict()
        }), 200

    except Exception as e:
        logger.error(f"Erro ao fazer login: {str(e)}")
        return jsonify({'error': 'Erro ao fazer login'}), 500

@auth_bp.route('/validar-token', methods=['POST'])
def validar_token():
    """Valida token JWT"""
    try:
        data = request.get_json()
        token = data.get('token')

        if not token:
            return jsonify({'error': 'Token é obrigatório'}), 400

        usuario_id = verificar_token_jwt(token)
        if not usuario_id:
            return jsonify({'error': 'Token inválido ou expirado'}), 401

        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuário não encontrado'}), 404

        return jsonify({
            'status': 'válido',
            'usuario': usuario.to_dict()
        }), 200

    except Exception as e:
        logger.error(f"Erro ao validar token: {str(e)}")
        return jsonify({'error': 'Erro ao validar token'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout do usuário"""
    return jsonify({'message': 'Logout realizado com sucesso'}), 200

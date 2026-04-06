from flask import Blueprint, request, jsonify
from .app import db
from .models import Encomenda, Rastreamento
from .middleware import requer_autenticacao, sanitizar_string
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

encomenda_bp = Blueprint('encomendas', __name__, url_prefix='/api/encomendas')
rastreamento_bp = Blueprint('rastreamento', __name__, url_prefix='/api/rastreamento')

# ========================
# Rotas de Encomendas
# ========================

@encomenda_bp.route('', methods=['POST'])
@requer_autenticacao
def criar_encomenda():
    """Criar nova encomenda com código de rastreio (requer autenticação)"""
    try:
        data = request.get_json()
        usuario_id = request.usuario_id

        if not data.get('codigo_rastreio') or not data.get('titulo'):
            return jsonify({'error': 'codigo_rastreio e titulo são obrigatórios'}), 400

        # Sanitizar entrada
        codigo_rastreio = sanitizar_string(data['codigo_rastreio'].strip().upper())
        titulo = sanitizar_string(data['titulo'].strip())

        if len(codigo_rastreio) < 3 or len(codigo_rastreio) > 50:
            return jsonify({'error': 'Código de rastreio deve ter entre 3 e 50 caracteres'}), 400

        if len(titulo) < 3 or len(titulo) > 255:
            return jsonify({'error': 'Título deve ter entre 3 e 255 caracteres'}), 400

        # Verificar se código já existe para este usuário
        existente = Encomenda.query.filter_by(
            usuario_id=usuario_id,
            codigo_rastreio=codigo_rastreio
        ).first()
        if existente:
            return jsonify({'error': 'Você já está rastreando este código'}), 409

        encomenda = Encomenda(
            usuario_id=usuario_id,
            codigo_rastreio=codigo_rastreio,
            titulo=titulo
        )

        db.session.add(encomenda)
        db.session.commit()

        logger.info(f"Encomenda criada por {usuario_id}: {codigo_rastreio}")

        # Sincronizar com Correios em background (não bloqueia a resposta)
        from .app import sincronizar_com_correios
        from threading import Thread
        thread = Thread(
            target=sincronizar_com_correios,
            args=(codigo_rastreio, encomenda.id)
        )
        thread.daemon = True
        thread.start()

        return jsonify(encomenda.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar encomenda: {str(e)}")
        return jsonify({'error': 'Erro ao criar encomenda'}), 500

@encomenda_bp.route('', methods=['GET'])
@requer_autenticacao
def listar_encomendas():
    """Listar todas as encomendas do usuário autenticado"""
    try:
        usuario_id = request.usuario_id
        ativas = request.args.get('ativas', 'true').lower() == 'true'
        encomendas = Encomenda.query.filter_by(usuario_id=usuario_id, ativa=ativas).all()

        resultado = []
        for e in encomendas:
            enc_dict = e.to_dict()
            # Incluir rastreamentos ordenados por data (mais recente primeiro)
            rastreamentos = sorted(
                [r.to_dict() for r in e.rastreamentos],
                key=lambda x: x['data_evento'],
                reverse=True
            )
            enc_dict['rastreamentos'] = rastreamentos
            resultado.append(enc_dict)

        return jsonify(resultado), 200
    except Exception as e:
        logger.error(f"Erro ao listar encomendas: {str(e)}")
        return jsonify({'error': 'Erro ao listar encomendas'}), 500

@encomenda_bp.route('/<encomenda_id>', methods=['GET'])
@requer_autenticacao
def obter_encomenda(encomenda_id):
    """Obter detalhes de uma encomenda com seus rastreamentos"""
    try:
        usuario_id = request.usuario_id
        encomenda = Encomenda.query.get(encomenda_id)

        if not encomenda or encomenda.usuario_id != usuario_id:
            logger.warning(f"Tentativa não autorizada de acessar encomenda {encomenda_id} por usuário {usuario_id}")
            return jsonify({'error': 'Encomenda não encontrada'}), 404

        resultado = encomenda.to_dict()
        resultado['rastreamentos'] = [r.to_dict() for r in encomenda.rastreamentos]
        return jsonify(resultado), 200

    except Exception as e:
        logger.error(f"Erro ao obter encomenda: {str(e)}")
        return jsonify({'error': 'Erro ao obter encomenda'}), 500

@encomenda_bp.route('/<encomenda_id>', methods=['PUT'])
@requer_autenticacao
def atualizar_encomenda(encomenda_id):
    """Atualizar encomenda"""
    try:
        data = request.get_json()
        usuario_id = request.usuario_id
        encomenda = Encomenda.query.get(encomenda_id)

        if not encomenda or encomenda.usuario_id != usuario_id:
            logger.warning(f"Tentativa não autorizada de atualizar encomenda {encomenda_id} por usuário {usuario_id}")
            return jsonify({'error': 'Encomenda não encontrada'}), 404

        if 'titulo' in data:
            titulo = sanitizar_string(data['titulo'].strip())
            if len(titulo) < 3 or len(titulo) > 255:
                return jsonify({'error': 'Título deve ter entre 3 e 255 caracteres'}), 400
            encomenda.titulo = titulo

        if 'ativa' in data:
            encomenda.ativa = bool(data['ativa'])

        db.session.commit()
        logger.info(f"Encomenda {encomenda_id} atualizada por usuário {usuario_id}")
        return jsonify(encomenda.to_dict()), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar encomenda: {str(e)}")
        return jsonify({'error': 'Erro ao atualizar encomenda'}), 500

@encomenda_bp.route('/<encomenda_id>', methods=['DELETE'])
@requer_autenticacao
def deletar_encomenda(encomenda_id):
    """Deletar encomenda"""
    try:
        usuario_id = request.usuario_id
        encomenda = Encomenda.query.get(encomenda_id)

        if not encomenda or encomenda.usuario_id != usuario_id:
            logger.warning(f"Tentativa não autorizada de deletar encomenda {encomenda_id} por usuário {usuario_id}")
            return jsonify({'error': 'Encomenda não encontrada'}), 404

        db.session.delete(encomenda)
        db.session.commit()
        logger.info(f"Encomenda {encomenda_id} deletada por usuário {usuario_id}")
        return jsonify({'message': 'Encomenda deletada com sucesso'}), 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao deletar encomenda: {str(e)}")
        return jsonify({'error': 'Erro ao deletar encomenda'}), 500

# ========================
# Rotas de Rastreamento
# ========================

@rastreamento_bp.route('', methods=['POST'])
def adicionar_rastreamento():
    """Adicionar novo evento de rastreamento"""
    try:
        data = request.get_json()
        encomenda_id = data.get('encomenda_id')

        if not encomenda_id:
            return jsonify({'error': 'encomenda_id é obrigatório'}), 400

        encomenda = Encomenda.query.get(encomenda_id)
        if not encomenda:
            return jsonify({'error': 'Encomenda não encontrada'}), 404

        rastreamento = Rastreamento(
            encomenda_id=encomenda_id,
            status=data.get('status', 'Desconhecido'),
            localizacao=data.get('localizacao'),
            detalhes=data.get('detalhes'),
            data_evento=datetime.fromisoformat(data['data_evento']) if data.get('data_evento') else datetime.utcnow()
        )

        db.session.add(rastreamento)
        db.session.commit()

        logger.info(f"Rastreamento adicionado: {rastreamento.id}")
        return jsonify(rastreamento.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao adicionar rastreamento: {str(e)}")
        return jsonify({'error': 'Erro ao adicionar rastreamento'}), 500

@rastreamento_bp.route('/<encomenda_id>', methods=['GET'])
def obter_rastreamentos(encomenda_id):
    """Obter histórico de rastreamentos de uma encomenda"""
    try:
        rastreamentos = Rastreamento.query.filter_by(encomenda_id=encomenda_id).order_by(Rastreamento.data_evento.desc()).all()
        return jsonify([r.to_dict() for r in rastreamentos]), 200
    except Exception as e:
        logger.error(f"Erro ao obter rastreamentos: {str(e)}")
        return jsonify({'error': 'Erro ao obter rastreamentos'}), 500

@rastreamento_bp.route('/ultimos/<encomenda_id>', methods=['GET'])
def ultimo_rastreamento(encomenda_id):
    """Obter último evento de rastreamento"""
    try:
        rastreamento = Rastreamento.query.filter_by(encomenda_id=encomenda_id).order_by(Rastreamento.data_evento.desc()).first()
        if not rastreamento:
            return jsonify({'error': 'Nenhum rastreamento encontrado'}), 404
        return jsonify(rastreamento.to_dict()), 200
    except Exception as e:
        logger.error(f"Erro ao obter último rastreamento: {str(e)}")
        return jsonify({'error': 'Erro ao obter rastreamento'}), 500

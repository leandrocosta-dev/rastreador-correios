from .app import db
from datetime import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    nome = db.Column(db.String(120), nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamento com encomendas
    encomendas = db.relationship('Encomenda', backref='usuario', lazy=True, cascade='all, delete-orphan')

    def definir_senha(self, senha):
        """Define a senha com hash"""
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        """Verifica se a senha está correta"""
        return check_password_hash(self.senha_hash, senha)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'nome': self.nome,
            'data_criacao': self.data_criacao.isoformat()
        }

class Encomenda(db.Model):
    __tablename__ = 'encomendas'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    usuario_id = db.Column(db.String(36), db.ForeignKey('usuarios.id'), nullable=False)
    codigo_rastreio = db.Column(db.String(50), nullable=False, index=True)
    titulo = db.Column(db.String(255), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    ativa = db.Column(db.Boolean, default=True)

    # Relacionamento com rastreamentos
    rastreamentos = db.relationship('Rastreamento', backref='encomenda', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'codigo_rastreio': self.codigo_rastreio,
            'titulo': self.titulo,
            'data_criacao': self.data_criacao.isoformat(),
            'ativa': self.ativa
        }

class Rastreamento(db.Model):
    __tablename__ = 'rastreamentos'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    encomenda_id = db.Column(db.String(36), db.ForeignKey('encomendas.id'), nullable=False)
    status = db.Column(db.String(100), nullable=False)  # Ex: Em trânsito, Entregue, Devolvido
    localizacao = db.Column(db.String(255))
    detalhes = db.Column(db.Text)
    data_evento = db.Column(db.DateTime, nullable=False)
    data_sincronizacao = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'encomenda_id': self.encomenda_id,
            'status': self.status,
            'localizacao': self.localizacao,
            'detalhes': self.detalhes,
            'data_evento': self.data_evento.isoformat() if self.data_evento else None,
            'data_sincronizacao': self.data_sincronizacao.isoformat()
        }

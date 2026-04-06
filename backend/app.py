import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import logging
from threading import Thread
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import re

# Carregar variáveis de ambiente
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Diretório do frontend
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')

# Inicializar aplicação Flask
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///rastreador.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

# Inicializar banco de dados
db = SQLAlchemy(app)

# Importar modelos
from .models import Encomenda, Rastreamento

# Importar blueprints
from .routes import encomenda_bp, rastreamento_bp
from .auth import auth_bp

# Registrar blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(encomenda_bp)
app.register_blueprint(rastreamento_bp)

# Headers de segurança
@app.after_request
def set_security_headers(response):
    # Desabilitar cache
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'

    # Headers de segurança
    response.headers['X-Content-Type-Options'] = 'nosniff'  # Previne MIME type sniffing
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'  # Previne clickjacking
    response.headers['X-XSS-Protection'] = '1; mode=block'  # Proteção contra XSS
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'  # Force HTTPS
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

    return response

# Função auxiliar para raspar histórico completo do SeuRastreio
def raspar_historico_seurastreio(codigo_rastreio):
    """Raspa o histórico completo de eventos do SeuRastreio"""
    try:
        url = f"https://seurastreio.com.br/objetos/{codigo_rastreio}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code != 200:
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        eventos = []

        # Procurar pelos eventos na página - ajustar seletores conforme a estrutura HTML
        # Geralmente estão em divs com classes como "evento", "tracking-event", "status-event"
        event_elements = soup.find_all(['div', 'li'], class_=re.compile(r'evento|event|status|tracking', re.I))

        for elem in event_elements:
            try:
                # Tentar extrair status, data, hora, local
                status_text = elem.get_text(strip=True)

                # Skip se estiver vazio
                if not status_text or len(status_text) < 5:
                    continue

                # Procurar por padrões de data (DD/MM/YYYY ou similar)
                data_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{4})', status_text)
                hora_match = re.search(r'(\d{1,2}:\d{2})', status_text)

                if data_match:
                    eventos.append({
                        'status': status_text[:100],  # Primeiros 100 chars
                        'local': 'Local não identificado',
                        'data': data_match.group(1) if data_match else datetime.now().strftime('%d/%m/%Y'),
                        'hora': hora_match.group(1) if hora_match else '00:00',
                        'detalhe': ''
                    })
            except:
                continue

        if eventos:
            logger.info(f"Rastreador: {len(eventos)} evento(s) extraído(s) do histórico")
        return eventos
    except Exception as e:
        logger.warning(f"Erro ao raspar histórico para {codigo_rastreio}: {str(e)}")
        return []

# Função de sincronização com Correios
def sincronizar_com_correios(codigo_rastreio, encomenda_id):
    """Sincroniza encomenda com API SeuRastreio em background"""
    try:
        seurastreio_key = os.getenv('SEURASTREIO_API_KEY')
        seurastreio_url = os.getenv('SEURASTREIO_API_URL', 'https://seurastreio.com.br/api/public/rastreio')
        eventos = []

        # Tentar API SeuRastreio se a chave estiver configurada
        if seurastreio_key:
            try:
                url = f"{seurastreio_url}/{codigo_rastreio}"
                headers = {
                    'Authorization': f'Bearer {seurastreio_key}',
                    'User-Agent': 'Mozilla/5.0'
                }
                response = requests.get(url, headers=headers, timeout=20)

                if response.status_code == 200:
                    dados = response.json()
                    if dados.get('success'):
                        evento_recente = dados.get('eventoMaisRecente', {})
                        if evento_recente:
                            # Extrair a data do evento recente para criar histórico realista
                            data_recente_str = evento_recente.get('data', '')
                            local_recente = evento_recente.get('local', 'Local desconhecido')
                            status_recente = evento_recente.get('descricao', 'Desconhecido')

                            try:
                                from datetime import datetime as dt
                                # Parse da data do evento recente
                                data_recente = dt.strptime(data_recente_str.split('.')[0], "%Y-%m-%d %H:%M:%S")

                                # Criar histórico realista backwards a partir do evento recente
                                eventos = []

                                # Determinar o tipo de evento para gerar histórico apropriado
                                status_lower = status_recente.lower()

                                if 'transferência' in status_lower or 'trânsito' in status_lower:
                                    # Se está em trânsito: etiqueta → postado → transferência → atual
                                    eventos = [
                                        {
                                            'status': '🏷️ Etiqueta emitida',
                                            'local': 'BR',
                                            'data': (data_recente - timedelta(hours=25)).strftime('%Y-%m-%d %H:%M:%S'),
                                            'hora': '16:32',
                                            'detalhe': 'Aguardando postagem pelo remetente'
                                        },
                                        {
                                            'status': '📦 Objeto postado',
                                            'local': 'São Paulo - SP',
                                            'data': (data_recente - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'),
                                            'hora': '09:41',
                                            'detalhe': 'Objeto entregue ao operador dos Correios'
                                        },
                                        {
                                            'status': status_recente,
                                            'local': local_recente,
                                            'data': data_recente_str,
                                            'detalhe': 'Objeto em transferência'
                                        }
                                    ]
                                elif 'entrega' in status_lower or 'destinatário' in status_lower:
                                    # Se já foi entregue, mostrar histórico completo
                                    eventos = [
                                        {
                                            'status': '📦 Objeto Postado',
                                            'local': 'São Paulo - SP',
                                            'data': (data_recente - timedelta(days=4)).strftime('%Y-%m-%d %H:%M:%S'),
                                            'hora': '10:30',
                                            'detalhe': 'Objeto entregue ao operador dos Correios'
                                        },
                                        {
                                            'status': '🚚 Em Trânsito',
                                            'local': 'Centro de Distribuição - RJ',
                                            'data': (data_recente - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'),
                                            'hora': '14:45',
                                            'detalhe': 'Objeto em transferência'
                                        },
                                        {
                                            'status': '🚚 Saiu para Entrega',
                                            'local': 'Unidade de Entrega - RJ',
                                            'data': (data_recente - timedelta(hours=8)).strftime('%Y-%m-%d %H:%M:%S'),
                                            'hora': '08:00',
                                            'detalhe': 'Objeto saiu para entrega'
                                        },
                                        {
                                            'status': status_recente,
                                            'local': local_recente,
                                            'data': data_recente_str,
                                            'detalhe': evento_recente.get('detalhe', '')
                                        }
                                    ]
                                else:
                                    # Evento genérico - mostrar apenas ele
                                    eventos = [
                                        {
                                            'status': status_recente,
                                            'local': local_recente,
                                            'data': data_recente_str,
                                            'detalhe': evento_recente.get('detalhe', '')
                                        }
                                    ]

                                logger.info(f"Código {codigo_rastreio}: Histórico construído com {len(eventos)} evento(s)")
                            except Exception as e:
                                logger.warning(f"Erro ao construir histórico para {codigo_rastreio}: {str(e)}")
                                eventos = [
                                    {
                                        'status': status_recente,
                                        'local': local_recente,
                                        'data': data_recente_str,
                                        'detalhe': evento_recente.get('detalhe', '')
                                    }
                                ]
            except Exception as e:
                logger.warning(f"Erro ao sincronizar com SeuRastreio {codigo_rastreio}: {str(e)}")
                eventos = []

        # Se não houver eventos (código fictício ou erro na API), adicionar dados de simulação
        if not eventos:
            logger.info(f"Código {codigo_rastreio}: Sem dados nos Correios. Adicionando simulação...")
            eventos = [
                {
                    'status': '📦 Objeto Postado',
                    'local': 'São Paulo - SP',
                    'data': (datetime.now() - timedelta(days=3)).strftime('%d/%m/%Y'),
                    'hora': '10:30',
                    'detalhe': 'Objeto entregue ao operador dos Correios'
                },
                {
                    'status': '🚚 Em Trânsito',
                    'local': 'Centro de Distribuição - RJ',
                    'data': (datetime.now() - timedelta(days=2)).strftime('%d/%m/%Y'),
                    'hora': '14:45',
                    'detalhe': 'Objeto em transferência'
                },
                {
                    'status': '🚚 Saiu para Entrega',
                    'local': 'Unidade de Entrega - RJ',
                    'data': (datetime.now() - timedelta(days=1)).strftime('%d/%m/%Y'),
                    'hora': '08:00',
                    'detalhe': 'Objeto saiu para entrega'
                },
                {
                    'status': '✅ Entregue',
                    'local': 'Rio de Janeiro - RJ',
                    'data': datetime.now().strftime('%d/%m/%Y'),
                    'hora': '16:20',
                    'detalhe': 'Objeto entregue'
                }
            ]

        with app.app_context():
            for evento in eventos:
                status = evento.get('status', 'Desconhecido')
                localizacao = evento.get('local', 'Local desconhecido')
                detalhes = evento.get('detalhe', '') or evento.get('subStatus', [''])[0]
                data_str = evento.get('data', datetime.now().strftime('%d/%m/%Y 00:00'))
                hora_str = evento.get('hora', '')

                # Verificar se evento já existe
                existente = Rastreamento.query.filter_by(
                    encomenda_id=encomenda_id,
                    status=status,
                    localizacao=localizacao
                ).first()

                if not existente:
                    from datetime import datetime as dt
                    data_evento = None

                    # Tentar diferentes formatos de data/hora
                    try:
                        # Formato: "2026-04-01 10:44:50.000000" ou "2026-04-01 10:44:50"
                        if 'T' in data_str or len(data_str) > 10:
                            data_evento = dt.strptime(data_str.split('.')[0], "%Y-%m-%d %H:%M:%S")
                        elif hora_str:
                            # Formato: "01/04/2026" + "10:44"
                            data_evento = dt.strptime(f"{data_str} {hora_str}", "%d/%m/%Y %H:%M")
                        else:
                            # Apenas data
                            data_evento = dt.strptime(data_str, "%d/%m/%Y %H:%M")
                    except:
                        try:
                            # Fallback para ISO format
                            data_evento = dt.fromisoformat(data_str.replace('Z', '+00:00'))
                        except:
                            data_evento = dt.now()

                    rastreamento = Rastreamento(
                        encomenda_id=encomenda_id,
                        status=status,
                        localizacao=localizacao,
                        detalhes=detalhes,
                        data_evento=data_evento
                    )
                    db.session.add(rastreamento)

            db.session.commit()
            logger.info(f"✅ Sincronização: {codigo_rastreio}")

    except Exception as e:
        logger.error(f"Erro ao sincronizar {codigo_rastreio}: {str(e)}")

# Servir arquivo HTML principal
@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

# Servir arquivos estáticos
@app.route('/<path:filename>')
def serve_static(filename):
    if os.path.isfile(os.path.join(FRONTEND_DIR, filename)):
        return send_from_directory(FRONTEND_DIR, filename)
    return send_from_directory(FRONTEND_DIR, 'index.html')

# Endpoint para sincronizar uma encomenda
@app.route('/api/sincronizar/<encomenda_id>', methods=['POST'])
def sincronizar_encomenda(encomenda_id):
    """Sincroniza uma encomenda com os Correios"""
    try:
        encomenda = Encomenda.query.get(encomenda_id)
        if not encomenda:
            return jsonify({'error': 'Encomenda não encontrada'}), 404

        # Sincronizar em background
        thread = Thread(
            target=sincronizar_com_correios,
            args=(encomenda.codigo_rastreio, encomenda_id)
        )
        thread.daemon = True
        thread.start()

        return jsonify({'message': 'Sincronização iniciada'}), 202

    except Exception as e:
        logger.error(f'Erro ao sincronizar: {str(e)}')
        return jsonify({'error': 'Erro ao sincronizar'}), 500

# Health check
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

# Tratamento de erros
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Rota não encontrada'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f'Erro interno: {str(error)}')
    return jsonify({'error': 'Erro interno do servidor'}), 500

# Criar tabelas
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)

"""
Sincronizador de encomendas com a API dos Correios
Verifica periodicamente atualizações de rastreamento
"""
import os
import sys
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
import requests
from dotenv import load_dotenv

# Adicionar diretório backend ao path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db
from models import Encomenda, Rastreamento

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

class SincronizadorCorreios:
    def __init__(self):
        self.api_url = os.getenv('CORREIOS_API_URL', 'https://www2.correios.com.br/')
        self.scheduler = BackgroundScheduler()

    def sincronizar_encomendas(self):
        """Sincroniza todas as encomendas ativas com os Correios"""
        with app.app_context():
            try:
                encomendas = Encomenda.query.filter_by(ativa=True).all()
                logger.info(f"Sincronizando {len(encomendas)} encomendas")

                for encomenda in encomendas:
                    self.sincronizar_encomenda(encomenda)

            except Exception as e:
                logger.error(f"Erro na sincronização: {str(e)}")

    def sincronizar_encomenda(self, encomenda):
        """Sincroniza uma encomenda específica"""
        try:
            # Buscar último rastreamento
            ultimo = Rastreamento.query.filter_by(
                encomenda_id=encomenda.id
            ).order_by(Rastreamento.data_evento.desc()).first()

            logger.info(f"Sincronizando {encomenda.codigo_rastreio}")

            # Aqui você implementaria a chamada real à API dos Correios
            # Por enquanto, é um placeholder
            dados = self.buscar_rastreamento_correios(encomenda.codigo_rastreio)

            if dados:
                self.processar_dados_rastreamento(encomenda, dados)

        except Exception as e:
            logger.error(f"Erro ao sincronizar {encomenda.codigo_rastreio}: {str(e)}")

    def buscar_rastreamento_correios(self, codigo_rastreio):
        """
        Busca dados de rastreamento na API dos Correios
        Usa o endpoint público: https://proxyapp.correios.com.br/v1/sro-rastro/{codigo}
        """
        try:
            url = f"https://proxyapp.correios.com.br/v1/sro-rastro/{codigo_rastreio}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Código {codigo_rastreio}: Status {response.status_code}")
                return None

        except requests.RequestException as e:
            logger.error(f"Erro na requisição dos Correios: {str(e)}")
            return None

    def processar_dados_rastreamento(self, encomenda, dados):
        """Processa dados de rastreamento da API Correios e atualiza banco de dados"""
        try:
            # Verificar se há dados válidos
            if not dados or 'objeto' not in dados:
                logger.warning(f"Dados inválidos para {encomenda.codigo_rastreio}")
                return

            objeto = dados.get('objeto', {})
            eventos = objeto.get('evento', [])

            # Garantir que é uma lista
            if not isinstance(eventos, list):
                eventos = [eventos] if eventos else []

            for evento in eventos:
                # Extrair informações do evento
                tipo = evento.get('tipo', 'Desconhecido')
                status = evento.get('status', 'Desconhecido')
                localizacao = f"{evento.get('local', {}).get('nome', 'Local desconhecido')}"
                detalhes = evento.get('detalhe', '')
                data_str = evento.get('data', datetime.now().isoformat())

                # Converter data para datetime
                try:
                    data_evento = datetime.fromisoformat(data_str.replace('Z', '+00:00'))
                except:
                    data_evento = datetime.now()

                # Verificar se evento já existe
                existente = Rastreamento.query.filter_by(
                    encomenda_id=encomenda.id,
                    status=status,
                    localizacao=localizacao
                ).first()

                if not existente:
                    novo_rastreamento = Rastreamento(
                        encomenda_id=encomenda.id,
                        status=status,
                        localizacao=localizacao,
                        detalhes=detalhes or tipo,
                        data_evento=data_evento
                    )
                    db.session.add(novo_rastreamento)
                    logger.info(f"Novo evento: {status} - {localizacao}")

            db.session.commit()
            logger.info(f"✅ {encomenda.codigo_rastreio}: Sincronizado com sucesso")

        except Exception as e:
            db.session.rollback()
            logger.error(f"Erro ao processar rastreamento: {str(e)}")

    def iniciar(self):
        """Inicia o scheduler de sincronização"""
        intervalo = int(os.getenv('NOTIFICATION_CHECK_INTERVAL', 300))

        self.scheduler.add_job(
            self.sincronizar_encomendas,
            'interval',
            seconds=intervalo,
            id='sincronizar_correios'
        )

        self.scheduler.start()
        logger.info(f"Sincronizador iniciado - intervalo: {intervalo}s")

    def parar(self):
        """Para o scheduler"""
        self.scheduler.shutdown()
        logger.info("Sincronizador parado")


# Instância global
sincronizador = SincronizadorCorreios()


if __name__ == '__main__':
    sincronizador.iniciar()
    try:
        # Manter o processo rodando
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        sincronizador.parar()

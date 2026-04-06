#!/usr/bin/env python3
"""
Sincronizador automático que roda em background
Sincroniza todas as encomendas ativas a cada 5 minutos
"""
import os
import sys
import time
import logging
from datetime import datetime
import requests

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app, db
from models import Encomenda, Rastreamento

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def sincronizar_encomenda(codigo_rastreio, encomenda_id):
    """Sincroniza uma encomenda com a API dos Correios"""
    try:
        url = f"https://proxyapp.correios.com.br/v1/sro-rastro/{codigo_rastreio}"
        headers = {'User-Agent': 'Mozilla/5.0'}

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            dados = response.json()
            objeto = dados.get('objeto', {})
            eventos = objeto.get('evento', [])

            if not isinstance(eventos, list):
                eventos = [eventos] if eventos else []

            with app.app_context():
                for evento in eventos:
                    status = evento.get('status', 'Desconhecido')
                    localizacao = evento.get('local', {}).get('nome', 'Local desconhecido')
                    detalhes = evento.get('detalhe', '')
                    data_str = evento.get('data', datetime.now().isoformat())

                    # Verificar se evento já existe
                    existente = Rastreamento.query.filter_by(
                        encomenda_id=encomenda_id,
                        status=status,
                        localizacao=localizacao
                    ).first()

                    if not existente:
                        try:
                            data_evento = datetime.fromisoformat(data_str.replace('Z', '+00:00'))
                        except:
                            data_evento = datetime.now()

                        rastreamento = Rastreamento(
                            encomenda_id=encomenda_id,
                            status=status,
                            localizacao=localizacao,
                            detalhes=detalhes,
                            data_evento=data_evento
                        )
                        db.session.add(rastreamento)
                        logger.info(f"  ✅ Novo evento: {status}")

                db.session.commit()
                return True

        else:
            logger.warning(f"  ⚠️  {codigo_rastreio}: Status {response.status_code}")
            return False

    except Exception as e:
        logger.error(f"  ❌ Erro: {str(e)}")
        return False

def sincronizar_todas():
    """Sincroniza todas as encomendas ativas"""
    with app.app_context():
        try:
            encomendas = Encomenda.query.filter_by(ativa=True).all()

            if not encomendas:
                logger.info("Nenhuma encomenda ativa para sincronizar")
                return

            logger.info(f"\n🔄 Sincronizando {len(encomendas)} encomenda(s)...")

            for encomenda in encomendas:
                logger.info(f"📦 {encomenda.titulo} ({encomenda.codigo_rastreio})")
                sincronizar_encomenda(encomenda.codigo_rastreio, encomenda.id)

            logger.info("✨ Sincronização completa!\n")

        except Exception as e:
            logger.error(f"Erro geral na sincronização: {str(e)}")

def main():
    logger.info("="*60)
    logger.info("🚀 Sincronizador Automático Iniciado")
    logger.info("="*60)
    logger.info("Sincronizando a cada 5 minutos...\n")

    try:
        while True:
            sincronizar_todas()
            # Aguardar 5 minutos
            time.sleep(300)

    except KeyboardInterrupt:
        logger.info("\n⏹️  Sincronizador parado")

if __name__ == '__main__':
    main()

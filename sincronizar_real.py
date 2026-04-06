#!/usr/bin/env python3
"""
Script para sincronizar encomendas com dados REAIS dos Correios
Use para testar com um código de rastreio verdadeiro
"""
import os
import sys
import requests
from datetime import datetime

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app, db
from models import Encomenda, Rastreamento

API_CORREIOS = "https://proxyapp.correios.com.br/v1/sro-rastro"

def buscar_dados_correios(codigo_rastreio):
    """Busca dados reais da API dos Correios"""
    try:
        print(f"🔍 Buscando dados do Correios para: {codigo_rastreio}...")

        url = f"{API_CORREIOS}/{codigo_rastreio}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            dados = response.json()
            print(f"✅ Dados recebidos!")
            return dados
        else:
            print(f"⚠️  Código não encontrado (Status: {response.status_code})")
            return None

    except requests.RequestException as e:
        print(f"❌ Erro na conexão: {str(e)}")
        return None

def sincronizar_encomenda(codigo_rastreio, titulo=None):
    """Sincroniza uma encomenda com dados reais"""
    with app.app_context():
        try:
            # Buscar dados dos Correios
            dados = buscar_dados_correios(codigo_rastreio)
            if not dados:
                return False

            # Verificar/Criar encomenda
            encomenda = Encomenda.query.filter_by(codigo_rastreio=codigo_rastreio).first()

            if not encomenda:
                # Extrair título do objeto se não fornecido
                if not titulo:
                    objeto = dados.get('objeto', {})
                    titulo = objeto.get('nome', codigo_rastreio)

                encomenda = Encomenda(
                    codigo_rastreio=codigo_rastreio,
                    titulo=titulo
                )
                db.session.add(encomenda)
                db.session.flush()
                print(f"📦 Encomenda criada: {titulo}")
            else:
                print(f"📦 Encomenda já existe: {encomenda.titulo}")

            # Processar eventos
            objeto = dados.get('objeto', {})
            eventos = objeto.get('evento', [])

            if not isinstance(eventos, list):
                eventos = [eventos] if eventos else []

            print(f"📊 Processando {len(eventos)} eventos...")

            for evento in eventos:
                tipo = evento.get('tipo', 'Desconhecido')
                status = evento.get('status', 'Desconhecido')
                local_info = evento.get('local', {})
                localizacao = local_info.get('nome', 'Local desconhecido')
                detalhes = evento.get('detalhe', tipo)
                data_str = evento.get('data', datetime.now().isoformat())

                # Verificar se evento já existe
                existente = Rastreamento.query.filter_by(
                    encomenda_id=encomenda.id,
                    status=status,
                    localizacao=localizacao
                ).first()

                if not existente:
                    try:
                        data_evento = datetime.fromisoformat(data_str.replace('Z', '+00:00'))
                    except:
                        data_evento = datetime.now()

                    rastreamento = Rastreamento(
                        encomenda_id=encomenda.id,
                        status=status,
                        localizacao=localizacao,
                        detalhes=detalhes,
                        data_evento=data_evento
                    )
                    db.session.add(rastreamento)
                    print(f"  ✅ {status} - {localizacao}")

            db.session.commit()
            print(f"\n✨ Sincronização concluída com sucesso!\n")
            return True

        except Exception as e:
            db.session.rollback()
            print(f"❌ Erro: {str(e)}\n")
            return False

def main():
    print("\n" + "="*60)
    print("🚚 Sincronizar com API Real dos Correios")
    print("="*60 + "\n")

    if len(sys.argv) > 1:
        # Código fornecido como argumento
        codigo = sys.argv[1].upper()
        titulo = sys.argv[2] if len(sys.argv) > 2 else None
        sincronizar_encomenda(codigo, titulo)
    else:
        # Pedir código ao usuário
        print("📌 Digite o código de rastreio (Ex: AA123456789BR)")
        print("   ou use: python sincronizar_real.py AA123456789BR 'Descrição'\n")

        codigo = input("Código: ").strip().upper()
        if codigo:
            titulo = input("Título (opcional): ").strip() or None
            sincronizar_encomenda(codigo, titulo)
        else:
            print("❌ Código inválido\n")

if __name__ == "__main__":
    main()

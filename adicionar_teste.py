#!/usr/bin/env python3
"""
Script para adicionar dados de teste à aplicação
Use para simular rastreamento enquanto não há integração com Correios
"""
import os
import sys
import requests
from datetime import datetime, timedelta

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

API_URL = "http://localhost:5000/api"

# Dados de teste
ENCOMENDAS_TESTE = [
    {
        "codigo_rastreio": "AA123456789BR",
        "titulo": "Monitor Samsung 27\"",
        "eventos": [
            {"status": "Objeto postado", "localizacao": "São Paulo - SP", "detalhes": "Saída da unidade de origem"},
            {"status": "Em trânsito", "localizacao": "Campinas - SP", "detalhes": "Chegada na unidade de distribuição"},
            {"status": "Em trânsito", "localizacao": "Ribeirão Preto - SP", "detalhes": "Saída da unidade de distribuição"},
        ]
    },
    {
        "codigo_rastreio": "BB987654321BR",
        "titulo": "Teclado Mecânico RGB",
        "eventos": [
            {"status": "Objeto postado", "localizacao": "Rio de Janeiro - RJ", "detalhes": "Saída da unidade de origem"},
            {"status": "Entregue", "localizacao": "Rio de Janeiro - RJ", "detalhes": "Entregue ao destinatário"},
        ]
    },
    {
        "codigo_rastreio": "CC246813579BR",
        "titulo": "Webcam HD 1080p",
        "eventos": [
            {"status": "Objeto postado", "localizacao": "Brasília - DF", "detalhes": "Saída da unidade de origem"},
            {"status": "Em trânsito", "localizacao": "Goiânia - GO", "detalhes": "Chegada na unidade de distribuição"},
        ]
    }
]

def adicionar_encomenda(codigo, titulo):
    """Adiciona uma encomenda"""
    print(f"📦 Adicionando: {titulo}...")
    response = requests.post(
        f"{API_URL}/encomendas",
        json={"codigo_rastreio": codigo, "titulo": titulo}
    )

    if response.status_code == 201:
        encomenda = response.json()
        print(f"✅ Encomenda criada: {encomenda['id']}")
        return encomenda['id']
    elif response.status_code == 409:
        print(f"⚠️  Encomenda já existe")
        # Buscar ID da encomenda existente
        response = requests.get(f"{API_URL}/encomendas")
        for enc in response.json():
            if enc['codigo_rastreio'] == codigo:
                return enc['id']
    else:
        print(f"❌ Erro: {response.status_code}")
        return None

def adicionar_rastreamento(encomenda_id, status, localizacao, detalhes):
    """Adiciona evento de rastreamento"""
    response = requests.post(
        f"{API_URL}/rastreamento",
        json={
            "encomenda_id": encomenda_id,
            "status": status,
            "localizacao": localizacao,
            "detalhes": detalhes,
            "data_evento": datetime.now().isoformat()
        }
    )

    if response.status_code == 201:
        return True
    else:
        print(f"❌ Erro ao adicionar rastreamento: {response.status_code}")
        return False

def main():
    print("\n" + "="*50)
    print("🚀 Adicionando Dados de Teste")
    print("="*50 + "\n")

    try:
        for enc_teste in ENCOMENDAS_TESTE:
            # Adicionar encomenda
            enc_id = adicionar_encomenda(
                enc_teste["codigo_rastreio"],
                enc_teste["titulo"]
            )

            if not enc_id:
                continue

            # Adicionar eventos de rastreamento
            print(f"  Adicionando eventos de rastreamento...")
            for evento in enc_teste["eventos"]:
                if adicionar_rastreamento(
                    enc_id,
                    evento["status"],
                    evento["localizacao"],
                    evento["detalhes"]
                ):
                    print(f"    ✅ {evento['status']}")
            print()

        print("\n" + "="*50)
        print("✨ Sucesso! Dados de teste adicionados")
        print("="*50)
        print("\n📱 Atualize a página para ver os dados:")
        print("   http://localhost:5000")
        print("\n")

    except requests.exceptions.ConnectionError:
        print("\n❌ Erro: Servidor Flask não está rodando!")
        print("\nPara iniciar o servidor:")
        print("   cd ~/rastreador-correios")
        print("   ./start.sh\n")

if __name__ == "__main__":
    main()

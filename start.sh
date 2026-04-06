#!/bin/bash

# Script para iniciar a aplicação em desenvolvimento

set -e

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "================================"
echo "Rastreador de Encomendas"
echo "================================"
echo ""

# Ativar ambiente virtual
if [ ! -d "venv" ]; then
    echo "Criando ambiente virtual..."
    python3 -m venv venv
fi

echo "Ativando ambiente virtual..."
source venv/bin/activate

# Instalar dependências
echo "Instalando dependências..."
pip install -q -r requirements.txt

# Copiar arquivo .env se não existir
if [ ! -f ".env" ]; then
    echo "Criando arquivo .env..."
    cp .env.example .env
    echo "⚠️  Edite o arquivo .env com suas configurações!"
fi

# Criar diretórios necessários
mkdir -p logs

# Iniciar a aplicação
echo ""
echo "Iniciando servidor Flask..."
echo "🌐 Acesse: http://localhost:5000"
echo "📱 No celular: http://<seu-ip-vps>:5000"
echo ""
echo "Pressione Ctrl+C para parar"
echo ""

python -m flask run --host=0.0.0.0 --port=5000

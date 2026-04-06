#!/bin/bash

# Script para iniciar o servidor Rastreador de Encomendas

set -e

echo "🚀 Iniciando Rastreador de Encomendas..."
echo ""

# Ativar virtual environment
source ~/rastreador-correios/venv/bin/activate

# Navegar para o diretório do projeto
cd ~/rastreador-correios

# Executar Flask
echo "📍 Servidor rodando em: http://localhost:5000"
echo "📱 Para acessar no celular: http://SEU_IP_DO_COMPUTADOR:5000"
echo ""
echo "⏹️  Para parar o servidor: Ctrl+C"
echo ""

python3 -m flask --app backend.app:app run --host=0.0.0.0 --port=5000

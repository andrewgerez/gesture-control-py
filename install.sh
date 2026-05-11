#!/bin/bash

# Script de instalação para Gesture Control
# Funciona em Linux e macOS

set -e

echo "🚀 Instalando Gesture Control..."
echo ""

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar Python
echo -e "${BLUE}📍 Verificando Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Instale Python 3.11+ e tente novamente."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python $PYTHON_VERSION encontrado"
echo ""

# Criar venv
echo -e "${BLUE}📍 Criando ambiente virtual...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Ambiente virtual criado"
else
    echo "✓ Ambiente virtual já existe"
fi
echo ""

# Ativar venv
echo -e "${BLUE}📍 Ativando ambiente virtual...${NC}"
source venv/bin/activate
echo "✓ Ambiente ativado"
echo ""

# Atualizar pip
echo -e "${BLUE}📍 Atualizando pip...${NC}"
pip install --upgrade pip setuptools wheel > /dev/null
echo "✓ Pip atualizado"
echo ""

# Instalar dependências
echo -e "${BLUE}📍 Instalando dependências...${NC}"
pip install -r requirements.txt
echo "✓ Dependências instaladas"
echo ""

# Tornar main.py executável
chmod +x main.py

echo -e "${GREEN}✅ Instalação concluída!${NC}"
echo ""
echo -e "${YELLOW}Para iniciar a aplicação:${NC}"
echo ""
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""

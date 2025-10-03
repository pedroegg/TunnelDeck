#!/bin/bash

# Script de instalação para o plugin Game Collection Manager
# Execute este script no Steam Deck para instalar o plugin

echo "Instalando Game Collection Manager..."

# Verifica se o DeckyLoader está instalado
if [ ! -d "/home/deck/homebrew/plugins" ]; then
    echo "Erro: DeckyLoader não encontrado. Instale o DeckyLoader primeiro."
    exit 1
fi

# Cria diretório do plugin
PLUGIN_DIR="/home/deck/homebrew/plugins/GameCollectionManager"
mkdir -p "$PLUGIN_DIR"

# Copia arquivos do plugin
cp -r dist "$PLUGIN_DIR/"
cp main.py "$PLUGIN_DIR/"
cp plugin.json "$PLUGIN_DIR/"
cp requirements.txt "$PLUGIN_DIR/"

# Instala dependências Python
echo "Instalando dependências Python..."
pip3 install -r requirements.txt

echo "Plugin instalado com sucesso!"
echo "Reinicie o Steam Deck para ver o plugin no DeckyLoader."
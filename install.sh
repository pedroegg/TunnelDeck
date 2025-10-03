#!/bin/bash

# Script de instalação do VN Hider Plugin para DeckyLoader
echo "🎮 VN Hider Plugin - Instalador"
echo "================================"

# Verificar se o DeckyLoader está instalado
DECKY_PATH="$HOME/homebrew/plugins"
if [ ! -d "$DECKY_PATH" ]; then
    echo "❌ DeckyLoader não encontrado em $DECKY_PATH"
    echo "   Certifique-se de que o DeckyLoader está instalado."
    exit 1
fi

echo "✅ DeckyLoader encontrado em $DECKY_PATH"

# Nome do plugin
PLUGIN_NAME="vn-hider"
PLUGIN_PATH="$DECKY_PATH/$PLUGIN_NAME"

# Remover instalação anterior se existir
if [ -d "$PLUGIN_PATH" ]; then
    echo "🗑️  Removendo instalação anterior..."
    rm -rf "$PLUGIN_PATH"
fi

# Criar diretório do plugin
echo "📁 Criando diretório do plugin..."
mkdir -p "$PLUGIN_PATH"

# Copiar arquivos necessários
echo "📋 Copiando arquivos..."
cp main.py "$PLUGIN_PATH/"
cp plugin.json "$PLUGIN_PATH/"
cp package.json "$PLUGIN_PATH/"
cp -r src "$PLUGIN_PATH/"

# Verificar se o pnpm está disponível
if command -v pnpm &> /dev/null; then
    echo "📦 Instalando dependências com pnpm..."
    cd "$PLUGIN_PATH"
    pnpm install
    pnpm run build
elif command -v npm &> /dev/null; then
    echo "📦 Instalando dependências com npm..."
    cd "$PLUGIN_PATH"
    npm install
    npm run build
else
    echo "⚠️  npm/pnpm não encontrado. Você precisará instalar as dependências manualmente:"
    echo "   cd $PLUGIN_PATH"
    echo "   npm install && npm run build"
fi

# Instalar dependência Python
echo "🐍 Instalando dependência Python (vdf)..."
python3 -m pip install --user vdf

echo ""
echo "✅ Instalação concluída!"
echo ""
echo "📋 Próximos passos:"
echo "   1. Reinicie o DeckyLoader ou recarregue os plugins"
echo "   2. Certifique-se de ter uma coleção chamada 'VN' no Steam"
echo "   3. Abra o menu lateral e procure pelo plugin 'VN Hider'"
echo ""
echo "🎯 Plugin instalado em: $PLUGIN_PATH"
echo "📝 Logs disponíveis em: /tmp/vn-hider.log"
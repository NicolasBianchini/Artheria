#!/bin/bash
# Script de instalação do Electron para Aetheria

echo "🌟 Instalando Aetheria Desktop App..."

# Verifica se Node.js está instalado
if ! command -v node &> /dev/null; then
    echo "❌ Node.js não encontrado. Instalando..."
    # Instala Node.js via Homebrew (macOS)
    if command -v brew &> /dev/null; then
        brew install node
    else
        echo "❌ Por favor, instale o Node.js manualmente: https://nodejs.org"
        exit 1
    fi
fi

# Instala dependências do Electron
echo "📦 Instalando dependências do Electron..."
npm install

# Cria ícones para o app
echo "🎨 Criando ícones do app..."
mkdir -p assets

# Cria um ícone simples (pode ser substituído por um ícone real)
echo "📱 Criando ícone temporário..."
# Aqui você pode adicionar comandos para gerar ícones reais

echo "✅ Instalação concluída!"
echo ""
echo "🚀 Para executar o app:"
echo "   npm start"
echo ""
echo "📦 Para criar distribuição:"
echo "   npm run dist"
echo ""
echo "🎮 Aetheria Desktop App está pronto!"

# Game Collection Manager

Um plugin para DeckyLoader que permite gerenciar coleções de jogos Steam no Steam Deck.

## Funcionalidades

- **Ocultar jogos**: Oculta todos os jogos de uma coleção específica da sua biblioteca Steam
- **Desocultar jogos**: Mostra novamente todos os jogos de uma coleção específica
- **Interface simples**: Interface intuitiva com botões para executar as ações
- **Seleção de coleção**: Escolha qual coleção gerenciar através de uma interface modal
- **Backup automático**: Cria backups automáticos dos arquivos Steam antes de fazer alterações

## Como usar

1. Instale o plugin no DeckyLoader
2. Abra o plugin no menu do Steam Deck
3. Selecione a coleção que deseja gerenciar (ex: "VN")
4. Clique em "Ocultar Jogos da Coleção" para esconder todos os jogos da coleção
5. Clique em "Desocultar Jogos da Coleção" para mostrar novamente todos os jogos
6. Reinicie o Steam para ver as mudanças

## Requisitos

- Steam Deck com DeckyLoader instalado
- Biblioteca Python `vdf` (instalada automaticamente)

## Como funciona

Este plugin modifica o arquivo `localconfig.vdf` do Steam, que contém as configurações das coleções do usuário. Quando você oculta jogos, eles são adicionados à coleção interna "Hidden" do Steam. Quando desoculta, são removidos dessa coleção.

## Avisos importantes

- **Sempre faça backup**: Este plugin modifica arquivos do Steam. Sempre tenha backups antes de usar
- **Reinicie o Steam**: Após fazer alterações, reinicie o Steam para ver as mudanças
- **Coleções existentes**: O plugin funciona com coleções que você já criou no Steam

## Instalação

1. Clone este repositório
2. Instale as dependências Python: `pip install -r requirements.txt`
3. Compile o plugin: `npm run build`
4. Instale no DeckyLoader

## Desenvolvimento

Para desenvolver este plugin:

```bash
# Instalar dependências
npm install
pip install -r requirements.txt

# Compilar em modo watch
npm run watch

# Compilar para produção
npm run build
```

## Estrutura do projeto

- `main.py`: Backend Python com lógica de manipulação das coleções Steam
- `src/index.tsx`: Frontend React com interface do usuário
- `plugin.json`: Configurações do plugin
- `package.json`: Dependências Node.js
- `requirements.txt`: Dependências Python

## Licença

MIT License
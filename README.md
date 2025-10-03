# VN Hider - Plugin para DeckyLoader

Um plugin para Steam Deck que permite ocultar/desocultar todos os jogos da coleção "VN" (Visual Novels) com apenas um clique.

## 🎯 Funcionalidades

- **Ocultar todos os VNs**: Oculta todos os jogos da coleção "VN" da sua biblioteca Steam
- **Desocultar todos os VNs**: Torna visíveis novamente todos os jogos da coleção "VN"
- **Interface intuitiva**: Mostra estatísticas da coleção (total, visíveis, ocultos)
- **Confirmação de ações**: Modais de confirmação para evitar ações acidentais
- **Backup automático**: Cria backup do arquivo de configuração antes de modificações
- **Informações detalhadas**: Modal explicativo sobre como o plugin funciona

## 📋 Pré-requisitos

- Steam Deck com DeckyLoader instalado
- Uma coleção chamada "VN" na sua biblioteca Steam
- Python com a biblioteca `vdf` (instalada automaticamente pelo plugin)

## 🚀 Instalação

1. Clone este repositório ou baixe os arquivos
2. Copie a pasta do plugin para o diretório de plugins do DeckyLoader
3. Reinicie o DeckyLoader ou recarregue os plugins

## 💡 Como Usar

1. Abra o menu lateral do DeckyLoader no Steam Deck
2. Encontre o plugin "VN Hider" (ícone de olho cortado)
3. Visualize as estatísticas da sua coleção VN
4. Use os botões para ocultar ou desocultar todos os jogos
5. Confirme a ação no modal que aparecer
6. Reinicie o Steam ou alterne entre Desktop/Game Mode para ver as mudanças

## ⚙️ Como Funciona

O plugin funciona editando o arquivo `localconfig.vdf` do Steam, onde ficam armazenadas as coleções do usuário. Especificamente:

- Jogos ocultos são tratados como uma coleção interna chamada "Hidden"
- O plugin adiciona/remove os IDs dos jogos da coleção VN à coleção Hidden
- Um backup é criado automaticamente antes de cada modificação
- As mudanças são refletidas após reiniciar o Steam

## 🔧 Desenvolvimento

### Estrutura do Projeto

```
vn-hider/
├── main.py              # Backend Python
├── src/
│   └── index.tsx        # Frontend React/TypeScript
├── plugin.json          # Metadados do plugin
├── package.json         # Dependências Node.js
├── tsconfig.json        # Configuração TypeScript
├── rollup.config.js     # Configuração de build
└── README.md           # Este arquivo
```

### Comandos de Desenvolvimento

```bash
# Instalar dependências
pnpm install

# Build do projeto
pnpm run build

# Desenvolvimento com watch
pnpm run watch
```

## ⚠️ Avisos Importantes

- **Backup**: O plugin cria backups automáticos, mas é recomendado fazer backup manual do `localconfig.vdf`
- **Steam fechado**: Para melhores resultados, feche o Steam antes de usar o plugin
- **Reinicialização**: Sempre reinicie o Steam após usar o plugin para ver as mudanças
- **Coleção VN**: Certifique-se de que existe uma coleção chamada "VN" na sua biblioteca

## 🐛 Solução de Problemas

### "Coleção VN não encontrada"
- Verifique se você tem uma coleção chamada exatamente "VN" na sua biblioteca Steam
- A coleção deve conter pelo menos um jogo

### "Mudanças não aparecem"
- Reinicie completamente o Steam
- Alterne entre Desktop Mode e Game Mode
- Verifique se o Steam estava fechado durante a operação

### "Erro ao salvar configurações"
- Verifique se o Steam está fechado
- Confirme que você tem permissões de escrita no diretório do Steam
- Verifique o log em `/tmp/vn-hider.log`

## 📝 Logs

O plugin gera logs em `/tmp/vn-hider.log` para ajudar na solução de problemas.

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se livre para:

- Reportar bugs
- Sugerir melhorias
- Enviar pull requests
- Melhorar a documentação

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo LICENSE para detalhes.

## 🙏 Agradecimentos

- Comunidade DeckyLoader
- Desenvolvedores do Steam Deck
- Biblioteca python-vdf
- Todos que contribuíram com informações sobre o formato VDF do Steam
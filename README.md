# VN Hider

Adiciona dois botões: “Ocultar todos da VN” e “Desocultar todos da VN”.

O backend edita o `localconfig.vdf` do Steam em `~/.local/share/Steam/userdata/<steamid>/config/localconfig.vdf`, ajustando a entrada `user-collections` para adicionar/remover os appIDs da coleção interna Hidden.

## Observações

- Reinicie o Steam (ou alterne Desktop/Game Mode) após usar, para a UI refletir.
- Um backup automático de `localconfig.vdf` é criado antes de gravar.
- Requer o pacote Python `vdf` (veja `requirements.txt`).

## Build

```bash
pnpm i
pnpm run build
```
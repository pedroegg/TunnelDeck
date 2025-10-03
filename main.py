"""
VN Hider - DeckyLoader Plugin backend

Provides a method to hide/unhide all games from a target collection (default: "VN")
by editing Steam's localconfig.vdf user-collections JSON string.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Dict, List, Optional, Set

try:
    from decky import logger  # type: ignore
except Exception:  # pragma: no cover - fallback logger
    import logging

    logging.basicConfig(
        filename="/tmp/vn_hider.log",
        format="[VNHider] %(asctime)s %(levelname)s %(message)s",
        filemode="a",
        force=True,
    )
    logger = logging.getLogger("vnhider")
    logger.setLevel(logging.INFO)


STEAM_PATH = os.path.expanduser("~/.local/share/Steam")


def _get_localconfig_path(steamid: str) -> str:
    return os.path.join(STEAM_PATH, "userdata", str(steamid), "config", "localconfig.vdf")


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if not os.path.isdir(parent):
        raise RuntimeError(f"Pasta não encontrada: {parent}")


def _backup_file(file_path: str) -> Optional[str]:
    if not os.path.isfile(file_path):
        return None
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = f"{file_path}.bak-{timestamp}"
    shutil.copy2(file_path, backup_path)
    return backup_path


def _load_vdf(file_path: str) -> Dict:
    try:
        import vdf  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "Dependência Python 'vdf' ausente. Instale via requirements.txt."
        ) from exc

    with open(file_path, "r", encoding="utf-8") as f:
        return vdf.load(f)


def _dump_vdf(data: Dict, file_path: str) -> None:
    import vdf  # type: ignore

    with open(file_path, "w", encoding="utf-8") as f:
        vdf.dump(data, f, pretty=True)


def _load_user_collections(localconfig_path: str) -> Dict:
    data = _load_vdf(localconfig_path)
    store = data.get("UserLocalConfigStore", {})
    uc_str = store.get("user-collections")
    if not uc_str:
        logger.info("user-collections não encontrado. Inicializando estrutura vazia.")
        return {"collections": {}}
    try:
        return json.loads(uc_str)
    except Exception as exc:
        raise RuntimeError("Falha ao desserializar user-collections JSON.") from exc


def _save_user_collections(localconfig_path: str, uc: Dict) -> None:
    data = _load_vdf(localconfig_path)
    data.setdefault("UserLocalConfigStore", {})["user-collections"] = json.dumps(
        uc, separators=(",", ":")
    )
    _dump_vdf(data, localconfig_path)


def _find_collection_key(uc: Dict, display_name: str) -> Optional[str]:
    display_name_lower = display_name.lower()
    collections: Dict = uc.get("collections", {})

    # New style: from-tag-<name>
    key = f"from-tag-{display_name}"
    if key in collections:
        return key

    # Case-insensitive matching for safety
    for k in collections.keys():
        if k.lower() == f"from-tag-{display_name_lower}":
            return k

    # Legacy: uc-<hash> with display_name inside
    for k, col in collections.items():
        try:
            if k.startswith("uc-") and str(col.get("display_name", "")).lower() == display_name_lower:
                return k
        except Exception:
            continue

    return None


def _ensure_hidden_collection(uc: Dict) -> str:
    collections: Dict = uc.setdefault("collections", {})
    for k, col in collections.items():
        display = str(col.get("display_name", "")).lower()
        built_in = str(col.get("built_in", "")).lower()
        if built_in == "hidden" or display == "hidden":
            collections.setdefault(k, {}).setdefault("appids", [])
            return k

    # Create if missing
    key = "from-tag-Hidden"
    collections[key] = {"display_name": "Hidden", "built_in": "hidden", "appids": []}
    return key


def set_hidden_for_collection_impl(
    steamid: str, display_name: str, hide: bool
) -> Dict[str, int]:
    localconfig_path = _get_localconfig_path(steamid)
    _ensure_parent_dir(localconfig_path)
    if not os.path.isfile(localconfig_path):
        raise RuntimeError(
            f"Arquivo não encontrado: {localconfig_path}. Abra a Steam ao menos uma vez."
        )

    backup = _backup_file(localconfig_path)
    if backup:
        logger.info(f"Backup criado: {backup}")

    uc = _load_user_collections(localconfig_path)

    col_key = _find_collection_key(uc, display_name)
    if not col_key:
        raise RuntimeError(f"Coleção '{display_name}' não encontrada em user-collections.")

    target_appids: Set[int] = set(int(a) for a in uc["collections"][col_key].get("appids", []))

    hidden_key = _ensure_hidden_collection(uc)
    current_hidden: Set[int] = set(int(a) for a in uc["collections"][hidden_key].get("appids", []))

    if hide:
        new_hidden = current_hidden | target_appids
    else:
        new_hidden = current_hidden - target_appids

    uc["collections"][hidden_key]["appids"] = sorted(int(a) for a in new_hidden)

    _save_user_collections(localconfig_path, uc)

    return {"hidden_count": len(new_hidden), "affected": len(target_appids)}


class Plugin:
    async def _main(self) -> None:
        logger.info("VNHider loaded.")

    async def set_hidden_for_collection(self, steamid: str, display_name: str, hide: bool) -> Dict[str, int]:
        """Hide/unhide all appids in a collection by toggling Hidden membership.

        Args:
            steamid: SteamID64 do usuário
            display_name: Nome da coleção (ex.: "VN")
            hide: True para ocultar, False para desocultar
        Returns:
            Dict com contagem de apps afetados e total oculto
        """
        logger.info(
            f"set_hidden_for_collection steamid={steamid} display_name={display_name} hide={hide}"
        )
        result = set_hidden_for_collection_impl(steamid=steamid, display_name=display_name, hide=bool(hide))
        logger.info(f"Resultado: {result}")
        return result

    async def _unload(self) -> None:
        logger.info("VNHider unloaded.")
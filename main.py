import json
import os
import logging
import subprocess
from pathlib import Path

# Configuração de logging
logging.basicConfig(filename="/tmp/vn-hider.log",
                    format='[VN-Hider] %(asctime)s %(levelname)s %(message)s',
                    filemode='w+',
                    force=True)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Importar vdf - se não estiver disponível, instalar
try:
    import vdf
except ImportError:
    logger.info("Installing vdf library...")
    subprocess.run(["pip", "install", "vdf"], check=True)
    import vdf

STEAM_PATH = os.path.expanduser("~/.local/share/Steam")

def _get_steam_user_id():
    """Obtém o Steam ID do usuário ativo"""
    try:
        # Procura por diretórios de usuário em userdata
        userdata_path = os.path.join(STEAM_PATH, "userdata")
        if not os.path.exists(userdata_path):
            raise RuntimeError("Steam userdata directory not found")
        
        # Pega o primeiro diretório numérico (Steam ID)
        for item in os.listdir(userdata_path):
            if item.isdigit():
                return item
        
        raise RuntimeError("No Steam user ID found")
    except Exception as e:
        logger.error(f"Error getting Steam user ID: {e}")
        raise

def _get_localconfig_path(steamid: str) -> str:
    """Retorna o caminho para o localconfig.vdf do usuário"""
    return os.path.join(STEAM_PATH, "userdata", steamid, "config", "localconfig.vdf")

def _load_user_collections(localconfig_path: str) -> dict:
    """Carrega as coleções do usuário do localconfig.vdf"""
    try:
        with open(localconfig_path, "r", encoding="utf-8", errors="ignore") as f:
            data = vdf.load(f)
        
        # user-collections fica como string JSON escapada
        uc_str = data["UserLocalConfigStore"]["user-collections"]
        return json.loads(uc_str)
    except Exception as e:
        logger.error(f"Error loading user collections: {e}")
        raise

def _save_user_collections(localconfig_path: str, uc: dict):
    """Salva as coleções do usuário de volta no localconfig.vdf"""
    try:
        # Fazer backup antes de modificar
        backup_path = localconfig_path + ".backup"
        if os.path.exists(localconfig_path):
            import shutil
            shutil.copy2(localconfig_path, backup_path)
            logger.info(f"Backup created at {backup_path}")
        
        with open(localconfig_path, "r", encoding="utf-8", errors="ignore") as f:
            data = vdf.load(f)
        
        data["UserLocalConfigStore"]["user-collections"] = json.dumps(uc, separators=(",", ":"))
        
        with open(localconfig_path, "w", encoding="utf-8") as f:
            vdf.dump(data, f, pretty=True)
        
        logger.info("User collections saved successfully")
    except Exception as e:
        logger.error(f"Error saving user collections: {e}")
        raise

def _find_collection_key(uc: dict, display_name: str) -> str | None:
    """Encontra a chave da coleção pelo nome de exibição"""
    collections = uc.get("collections", {})
    
    # Procura por coleções "novas" com chaves 'from-tag-<nome>'
    tag_key = f"from-tag-{display_name}"
    if tag_key in collections:
        return tag_key
    
    # Fallback para coleções antigas com chave 'uc-<hash>' (precisa checar display_name dentro)
    for key, col in collections.items():
        if key.startswith("uc-") and col.get("display_name") == display_name:
            return key
    
    return None

def _ensure_hidden_collection(uc: dict) -> str:
    """Garante que existe uma coleção Hidden e retorna sua chave"""
    collections = uc.setdefault("collections", {})
    
    # Procura por coleção Hidden existente
    for key, col in collections.items():
        if (col.get("built_in") == "hidden" or 
            col.get("display_name", "").lower() == "hidden"):
            return key
    
    # Se não existe, cria uma nova
    key = "from-tag-Hidden"
    collections[key] = {
        "display_name": "Hidden",
        "built_in": "hidden",
        "appids": []
    }
    logger.info("Created new Hidden collection")
    return key

class Plugin:
    
    async def _main(self):
        """Inicialização do plugin"""
        logger.info("VN Hider plugin loaded")
    
    async def get_steam_user_id(self) -> str:
        """Retorna o Steam ID do usuário ativo"""
        try:
            return _get_steam_user_id()
        except Exception as e:
            logger.error(f"Error in get_steam_user_id: {e}")
            return str(e)
    
    async def get_vn_collection_info(self) -> dict:
        """Obtém informações sobre a coleção VN"""
        try:
            steamid = _get_steam_user_id()
            localconfig_path = _get_localconfig_path(steamid)
            
            if not os.path.exists(localconfig_path):
                raise RuntimeError(f"localconfig.vdf not found at {localconfig_path}")
            
            uc = _load_user_collections(localconfig_path)
            vn_key = _find_collection_key(uc, "VN")
            
            if not vn_key:
                return {
                    "found": False,
                    "message": "Coleção 'VN' não encontrada. Certifique-se de que existe uma coleção chamada 'VN' na sua biblioteca Steam."
                }
            
            vn_appids = uc["collections"][vn_key].get("appids", [])
            
            # Verifica quantos jogos da coleção VN estão ocultos
            hidden_key = None
            hidden_vn_count = 0
            
            for key, col in uc.get("collections", {}).items():
                if (col.get("built_in") == "hidden" or 
                    col.get("display_name", "").lower() == "hidden"):
                    hidden_key = key
                    hidden_appids = set(col.get("appids", []))
                    vn_appids_set = set(vn_appids)
                    hidden_vn_count = len(vn_appids_set.intersection(hidden_appids))
                    break
            
            return {
                "found": True,
                "total_games": len(vn_appids),
                "hidden_games": hidden_vn_count,
                "visible_games": len(vn_appids) - hidden_vn_count,
                "collection_key": vn_key
            }
            
        except Exception as e:
            logger.error(f"Error in get_vn_collection_info: {e}")
            return {
                "found": False,
                "message": f"Erro ao obter informações da coleção: {str(e)}"
            }
    
    async def hide_vn_games(self) -> dict:
        """Oculta todos os jogos da coleção VN"""
        return await self._set_hidden_for_vn_collection(True)
    
    async def unhide_vn_games(self) -> dict:
        """Desoculta todos os jogos da coleção VN"""
        return await self._set_hidden_for_vn_collection(False)
    
    async def _set_hidden_for_vn_collection(self, hide: bool) -> dict:
        """Oculta ou desoculta todos os jogos da coleção VN"""
        try:
            steamid = _get_steam_user_id()
            localconfig_path = _get_localconfig_path(steamid)
            
            if not os.path.exists(localconfig_path):
                raise RuntimeError(f"localconfig.vdf not found at {localconfig_path}")
            
            uc = _load_user_collections(localconfig_path)
            
            # Encontra a coleção VN
            vn_key = _find_collection_key(uc, "VN")
            if not vn_key:
                raise RuntimeError("Coleção 'VN' não encontrada. Certifique-se de que existe uma coleção chamada 'VN' na sua biblioteca Steam.")
            
            # Obtém os app IDs da coleção VN
            target_appids = set(uc["collections"][vn_key].get("appids", []))
            if not target_appids:
                return {
                    "success": True,
                    "message": "A coleção 'VN' está vazia.",
                    "affected_games": 0,
                    "action": "hide" if hide else "unhide"
                }
            
            # Garante que existe uma coleção Hidden
            hidden_key = _ensure_hidden_collection(uc)
            hidden_list = set(uc["collections"][hidden_key].get("appids", []))
            
            # Aplica a ação
            if hide:
                hidden_list |= target_appids  # União (adiciona VN games à Hidden)
                action_msg = "ocultados"
            else:
                hidden_list -= target_appids  # Diferença (remove VN games da Hidden)
                action_msg = "desocultados"
            
            # Atualiza a coleção Hidden
            uc["collections"][hidden_key]["appids"] = sorted(list(hidden_list))
            
            # Salva as mudanças
            _save_user_collections(localconfig_path, uc)
            
            logger.info(f"Successfully {'hidden' if hide else 'unhidden'} {len(target_appids)} VN games")
            
            return {
                "success": True,
                "message": f"{len(target_appids)} jogos da coleção 'VN' foram {action_msg} com sucesso!",
                "affected_games": len(target_appids),
                "total_hidden": len(hidden_list),
                "action": "hide" if hide else "unhide",
                "restart_recommended": True
            }
            
        except Exception as e:
            error_msg = f"Erro ao {'ocultar' if hide else 'desocultar'} jogos: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "affected_games": 0,
                "action": "hide" if hide else "unhide"
            }
    
    async def _unload(self):
        """Limpeza ao descarregar o plugin"""
        logger.info("VN Hider plugin unloaded")
        pass
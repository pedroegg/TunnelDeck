import json
import os
import re
import shutil
from datetime import datetime
from settings import SettingsManager
from helpers import get_user
import logging

USER = get_user()
HOME_PATH = "/home/" + USER
HOMEBREW_PATH = HOME_PATH + "/homebrew"
STEAM_PATH = os.path.expanduser("~/.local/share/Steam")

# Configuração de logging
logging.basicConfig(
    filename="/tmp/gamecollectionmanager.log",
    format='[GameCollectionManager] %(asctime)s %(levelname)s %(message)s',
    filemode='w+',
    force=True
)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def _get_localconfig_path(steamid: str) -> str:
    """Retorna o caminho para o arquivo localconfig.vdf do usuário Steam"""
    return os.path.join(STEAM_PATH, "userdata", steamid, "config", "localconfig.vdf")

def _backup_localconfig(localconfig_path: str) -> str:
    """Cria um backup do arquivo localconfig.vdf"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{localconfig_path}.backup_{timestamp}"
    shutil.copy2(localconfig_path, backup_path)
    logger.info(f"Backup criado: {backup_path}")
    return backup_path

def _load_user_collections(localconfig_path: str) -> dict:
    """Carrega e parseia as coleções do usuário do arquivo localconfig.vdf"""
    try:
        import vdf
    except ImportError:
        logger.error("Biblioteca vdf não encontrada. Instale com: pip install vdf")
        raise RuntimeError("Biblioteca vdf não encontrada. Instale com: pip install vdf")
    
    with open(localconfig_path, "r", encoding="utf-8") as f:
        data = vdf.load(f)
    
    # user-collections fica como string JSON escapada
    uc_str = data["UserLocalConfigStore"]["user-collections"]
    return json.loads(uc_str)

def _save_user_collections(localconfig_path: str, uc: dict):
    """Salva as coleções do usuário de volta no arquivo localconfig.vdf"""
    try:
        import vdf
    except ImportError:
        logger.error("Biblioteca vdf não encontrada. Instale com: pip install vdf")
        raise RuntimeError("Biblioteca vdf não encontrada. Instale com: pip install vdf")
    
    with open(localconfig_path, "r", encoding="utf-8") as f:
        data = vdf.load(f)
    
    data["UserLocalConfigStore"]["user-collections"] = json.dumps(uc, separators=(",", ":"))
    
    with open(localconfig_path, "w", encoding="utf-8") as f:
        vdf.dump(data, f, pretty=True)

def _find_collection_key(uc: dict, display_name: str) -> str | None:
    """Encontra a chave da coleção pelo nome de exibição"""
    # Coleções "novas" costumam ter chaves 'from-tag-<nome>'
    for key in uc.get("collections", {}):
        if key == f"from-tag-{display_name}":
            return key
    
    # Fallback para coleções antigas com chave 'uc-<hash>' (precisa checar display_name dentro)
    for key, col in uc.get("collections", {}).items():
        if key.startswith("uc-") and col.get("display_name") == display_name:
            return key
    
    return None

def _ensure_hidden_collection(uc: dict) -> str:
    """Garante que a coleção Hidden existe e retorna sua chave"""
    # Nome interno da coleção Hidden pode variar, mas geralmente existe.
    # Se não existir, criamos com nome "Hidden".
    for key, col in uc.get("collections", {}).items():
        if col.get("built_in") == "hidden" or col.get("display_name", "").lower() == "hidden":
            return key
    
    key = "from-tag-Hidden"
    uc.setdefault("collections", {})[key] = {
        "display_name": "Hidden", 
        "built_in": "hidden", 
        "appids": []
    }
    return key

def _get_steam_user_id() -> str | None:
    """Tenta descobrir o Steam ID do usuário atual"""
    try:
        # Procura por diretórios de usuário Steam
        userdata_path = os.path.join(STEAM_PATH, "userdata")
        if not os.path.exists(userdata_path):
            logger.error(f"Caminho Steam não encontrado: {userdata_path}")
            return None
        
        # Lista todos os diretórios de usuário (Steam IDs)
        user_dirs = [d for d in os.listdir(userdata_path) if d.isdigit()]
        
        if not user_dirs:
            logger.error("Nenhum usuário Steam encontrado")
            return None
        
        # Se houver apenas um usuário, usa ele
        if len(user_dirs) == 1:
            return user_dirs[0]
        
        # Se houver múltiplos usuários, tenta encontrar o mais recente
        # (baseado na data de modificação do diretório config)
        latest_user = None
        latest_time = 0
        
        for user_dir in user_dirs:
            config_path = os.path.join(userdata_path, user_dir, "config")
            if os.path.exists(config_path):
                mod_time = os.path.getmtime(config_path)
                if mod_time > latest_time:
                    latest_time = mod_time
                    latest_user = user_dir
        
        return latest_user
        
    except Exception as e:
        logger.error(f"Erro ao descobrir Steam ID: {e}")
        return None

class Plugin:
    settings: SettingsManager = SettingsManager("gamecollectionmanager", path.join(HOMEBREW_PATH, "settings"))

    async def _main(self):
        logger.info("GameCollectionManager carregado")
        pass

    async def get_steam_user_id(self) -> str:
        """Retorna o Steam ID do usuário atual"""
        steam_id = _get_steam_user_id()
        if not steam_id:
            raise RuntimeError("Não foi possível descobrir o Steam ID do usuário")
        return steam_id

    async def get_collections(self, steamid: str) -> dict:
        """Retorna todas as coleções do usuário Steam"""
        try:
            localconfig_path = _get_localconfig_path(steamid)
            if not os.path.exists(localconfig_path):
                raise RuntimeError(f"Arquivo localconfig.vdf não encontrado: {localconfig_path}")
            
            uc = _load_user_collections(localconfig_path)
            collections = uc.get("collections", {})
            
            # Filtra apenas coleções visíveis (não built-in)
            visible_collections = {}
            for key, col in collections.items():
                if not col.get("built_in"):
                    visible_collections[key] = {
                        "display_name": col.get("display_name", ""),
                        "appids": col.get("appids", []),
                        "count": len(col.get("appids", []))
                    }
            
            return visible_collections
            
        except Exception as e:
            logger.error(f"Erro ao obter coleções: {e}")
            raise RuntimeError(f"Erro ao obter coleções: {e}")

    async def hide_collection_games(self, steamid: str, collection_name: str) -> dict:
        """Oculta todos os jogos de uma coleção específica"""
        try:
            localconfig_path = _get_localconfig_path(steamid)
            if not os.path.exists(localconfig_path):
                raise RuntimeError(f"Arquivo localconfig.vdf não encontrado: {localconfig_path}")
            
            # Cria backup antes de modificar
            _backup_localconfig(localconfig_path)
            
            uc = _load_user_collections(localconfig_path)
            
            # Encontra a coleção
            collection_key = _find_collection_key(uc, collection_name)
            if not collection_key:
                raise RuntimeError(f"Coleção '{collection_name}' não encontrada")
            
            # Obtém os appids da coleção
            target_appids = set(uc["collections"][collection_key].get("appids", []))
            if not target_appids:
                return {"hidden_count": 0, "affected": 0, "message": f"Nenhum jogo encontrado na coleção '{collection_name}'"}
            
            # Garante que a coleção Hidden existe
            hidden_key = _ensure_hidden_collection(uc)
            hidden_list = set(uc["collections"][hidden_key].get("appids", []))
            
            # Adiciona os appids à coleção Hidden
            hidden_list |= target_appids
            
            # Atualiza a coleção Hidden
            uc["collections"][hidden_key]["appids"] = sorted(hidden_list)
            
            # Salva as alterações
            _save_user_collections(localconfig_path, uc)
            
            logger.info(f"Ocultados {len(target_appids)} jogos da coleção '{collection_name}'")
            
            return {
                "hidden_count": len(hidden_list),
                "affected": len(target_appids),
                "message": f"Ocultados {len(target_appids)} jogos da coleção '{collection_name}'"
            }
            
        except Exception as e:
            logger.error(f"Erro ao ocultar jogos da coleção: {e}")
            raise RuntimeError(f"Erro ao ocultar jogos da coleção: {e}")

    async def show_collection_games(self, steamid: str, collection_name: str) -> dict:
        """Desoculta todos os jogos de uma coleção específica"""
        try:
            localconfig_path = _get_localconfig_path(steamid)
            if not os.path.exists(localconfig_path):
                raise RuntimeError(f"Arquivo localconfig.vdf não encontrado: {localconfig_path}")
            
            # Cria backup antes de modificar
            _backup_localconfig(localconfig_path)
            
            uc = _load_user_collections(localconfig_path)
            
            # Encontra a coleção
            collection_key = _find_collection_key(uc, collection_name)
            if not collection_key:
                raise RuntimeError(f"Coleção '{collection_name}' não encontrada")
            
            # Obtém os appids da coleção
            target_appids = set(uc["collections"][collection_key].get("appids", []))
            if not target_appids:
                return {"hidden_count": 0, "affected": 0, "message": f"Nenhum jogo encontrado na coleção '{collection_name}'"}
            
            # Garante que a coleção Hidden existe
            hidden_key = _ensure_hidden_collection(uc)
            hidden_list = set(uc["collections"][hidden_key].get("appids", []))
            
            # Remove os appids da coleção Hidden
            hidden_list -= target_appids
            
            # Atualiza a coleção Hidden
            uc["collections"][hidden_key]["appids"] = sorted(hidden_list)
            
            # Salva as alterações
            _save_user_collections(localconfig_path, uc)
            
            logger.info(f"Desocultados {len(target_appids)} jogos da coleção '{collection_name}'")
            
            return {
                "hidden_count": len(hidden_list),
                "affected": len(target_appids),
                "message": f"Desocultados {len(target_appids)} jogos da coleção '{collection_name}'"
            }
            
        except Exception as e:
            logger.error(f"Erro ao desocultar jogos da coleção: {e}")
            raise RuntimeError(f"Erro ao desocultar jogos da coleção: {e}")

    async def get_hidden_games_count(self, steamid: str) -> int:
        """Retorna o número de jogos ocultos"""
        try:
            localconfig_path = _get_localconfig_path(steamid)
            if not os.path.exists(localconfig_path):
                return 0
            
            uc = _load_user_collections(localconfig_path)
            hidden_key = _ensure_hidden_collection(uc)
            hidden_list = uc["collections"][hidden_key].get("appids", [])
            
            return len(hidden_list)
            
        except Exception as e:
            logger.error(f"Erro ao obter contagem de jogos ocultos: {e}")
            return 0

    async def _unload(self):
        logger.info("GameCollectionManager descarregado")
        pass
import {
  definePlugin,
  PanelSection,
  PanelSectionRow,
  ServerAPI,
  staticClasses,
  ButtonItem,
  Field,
  showModal,
  ModalRoot,
  Button
} from "decky-frontend-lib";

import {
  VFC,
  useEffect,
  useState
} from "react";

import { FaGamepad, FaEye, FaEyeSlash, FaList } from "react-icons/fa";

type Collection = {
  display_name: string;
  appids: number[];
  count: number;
}

type CollectionInfo = {
  [key: string]: Collection;
}

const Content: VFC<{ serverAPI: ServerAPI }> = ({ serverAPI }) => {
  const [loaded, setLoaded] = useState(false);
  const [steamId, setSteamId] = useState<string>("");
  const [collections, setCollections] = useState<CollectionInfo>({});
  const [selectedCollection, setSelectedCollection] = useState<string>("VN");
  const [hiddenCount, setHiddenCount] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string>("");

  const loadData = async () => {
    try {
      setLoading(true);
      
      // Obtém o Steam ID
      const steamIdResponse = await serverAPI.callPluginMethod<{}, string>('get_steam_user_id', {});
      const currentSteamId = steamIdResponse.result as string;
      setSteamId(currentSteamId);

      // Obtém as coleções
      const collectionsResponse = await serverAPI.callPluginMethod<{ steamid: string }, CollectionInfo>('get_collections', { steamid: currentSteamId });
      const collectionsData = collectionsResponse.result as CollectionInfo;
      setCollections(collectionsData);

      // Obtém contagem de jogos ocultos
      const hiddenCountResponse = await serverAPI.callPluginMethod<{ steamid: string }, number>('get_hidden_games_count', { steamid: currentSteamId });
      const hiddenCountData = hiddenCountResponse.result as number;
      setHiddenCount(hiddenCountData);

      setLoaded(true);
    } catch (error) {
      console.error("Erro ao carregar dados:", error);
      setMessage("Erro ao carregar dados do Steam");
    } finally {
      setLoading(false);
    }
  };

  const hideCollectionGames = async () => {
    if (!selectedCollection) return;
    
    try {
      setLoading(true);
      setMessage("");
      
      const response = await serverAPI.callPluginMethod<{ steamid: string; collection_name: string }, any>('hide_collection_games', {
        steamid: steamId,
        collection_name: selectedCollection
      });
      
      const result = response.result as any;
      setMessage(result.message || `Jogos da coleção '${selectedCollection}' ocultados com sucesso!`);
      
      // Recarrega os dados
      await loadData();
      
    } catch (error) {
      console.error("Erro ao ocultar jogos:", error);
      setMessage("Erro ao ocultar jogos da coleção");
    } finally {
      setLoading(false);
    }
  };

  const showCollectionGames = async () => {
    if (!selectedCollection) return;
    
    try {
      setLoading(true);
      setMessage("");
      
      const response = await serverAPI.callPluginMethod<{ steamid: string; collection_name: string }, any>('show_collection_games', {
        steamid: steamId,
        collection_name: selectedCollection
      });
      
      const result = response.result as any;
      setMessage(result.message || `Jogos da coleção '${selectedCollection}' desocultados com sucesso!`);
      
      // Recarrega os dados
      await loadData();
      
    } catch (error) {
      console.error("Erro ao desocultar jogos:", error);
      setMessage("Erro ao desocultar jogos da coleção");
    } finally {
      setLoading(false);
    }
  };

  const showCollectionsModal = () => {
    showModal(
      <ModalRoot>
        <div style={{ padding: "20px" }}>
          <div style={{ fontWeight: "bold", fontSize: "18px", marginBottom: "16px" }}>
            Coleções Disponíveis
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginBottom: "20px" }}>
            {Object.entries(collections).map(([key, collection]) => (
              <div key={key} style={{ 
                padding: "8px", 
                border: "1px solid #ccc", 
                borderRadius: "4px",
                backgroundColor: selectedCollection === collection.display_name ? "#007acc" : "transparent",
                color: selectedCollection === collection.display_name ? "white" : "inherit",
                cursor: "pointer"
              }} onClick={() => setSelectedCollection(collection.display_name)}>
                <div style={{ fontWeight: "bold" }}>{collection.display_name}</div>
                <div style={{ fontSize: "12px", opacity: 0.8 }}>
                  {collection.count} jogos
                </div>
              </div>
            ))}
          </div>
          <div style={{ textAlign: "right" }}>
            <Button onClick={() => showModal(null)}>Fechar</Button>
          </div>
        </div>
      </ModalRoot>
    );
  };

  useEffect(() => {
    loadData();
  }, []);


  return (
    <>
      <PanelSection title="Gerenciador de Coleções">
        {!loaded && (
          <PanelSectionRow>
            <div style={{ textAlign: "center", padding: "20px" }}>
              {loading ? "Carregando..." : "Clique em 'Carregar Dados' para começar"}
            </div>
          </PanelSectionRow>
        )}

        {loaded && (
          <>
            <PanelSectionRow>
              <Field
                label="Coleção Selecionada"
                description={`Coleção atual: ${selectedCollection}`}
                icon={<FaList />}
              >
                <ButtonItem
                  onClick={showCollectionsModal}
                  disabled={loading}
                >
                  Selecionar Coleção
                </ButtonItem>
              </Field>
            </PanelSectionRow>

            <PanelSectionRow>
              <Field
                label="Jogos Ocultos"
                description={`Total de jogos ocultos: ${hiddenCount}`}
                icon={<FaEyeSlash />}
              />
            </PanelSectionRow>

            <PanelSectionRow>
              <ButtonItem
                onClick={hideCollectionGames}
                disabled={loading || !selectedCollection}
                icon={<FaEyeSlash />}
              >
                Ocultar Jogos da Coleção
              </ButtonItem>
            </PanelSectionRow>

            <PanelSectionRow>
              <ButtonItem
                onClick={showCollectionGames}
                disabled={loading || !selectedCollection}
                icon={<FaEye />}
              >
                Desocultar Jogos da Coleção
              </ButtonItem>
            </PanelSectionRow>

            <PanelSectionRow>
              <ButtonItem
                onClick={loadData}
                disabled={loading}
                icon={<FaGamepad />}
              >
                Recarregar Dados
              </ButtonItem>
            </PanelSectionRow>
          </>
        )}

        {message && (
          <PanelSectionRow>
            <div style={{ 
              padding: "10px", 
              backgroundColor: message.includes("Erro") ? "#ff4444" : "#44ff44",
              color: "white",
              borderRadius: "4px",
              textAlign: "center"
            }}>
              {message}
            </div>
          </PanelSectionRow>
        )}
      </PanelSection>

      <PanelSection title="Informações">
        <PanelSectionRow>
          <div style={{ fontSize: "12px", color: "#666", lineHeight: "1.4" }}>
            <strong>Como usar:</strong><br/>
            1. Selecione uma coleção da sua biblioteca Steam<br/>
            2. Use "Ocultar" para esconder todos os jogos da coleção<br/>
            3. Use "Desocultar" para mostrar todos os jogos da coleção<br/>
            4. Reinicie o Steam para ver as mudanças<br/><br/>
            <strong>Nota:</strong> Este plugin modifica arquivos do Steam. 
            Sempre faça backup antes de usar.
          </div>
        </PanelSectionRow>
      </PanelSection>
    </>
  );
};

export default definePlugin((serverApi: ServerAPI) => {
  return {
    title: <div className={staticClasses.Title}>Game Collection Manager</div>,
    content: <Content serverAPI={serverApi} />,
    icon: <FaGamepad />,
  };
});
import {
  definePlugin,
  PanelSection,
  PanelSectionRow,
  ServerAPI,
  staticClasses,
  ButtonItem,
  showModal,
  ConfirmModal,
  Focusable
} from "decky-frontend-lib";

import {
  VFC,
  useEffect,
  useState
} from "react";

import { FaEyeSlash, FaEye, FaGamepad, FaInfoCircle } from "react-icons/fa";

type VNCollectionInfo = {
  found: boolean;
  total_games?: number;
  hidden_games?: number;
  visible_games?: number;
  collection_key?: string;
  message?: string;
}

type ActionResult = {
  success: boolean;
  message: string;
  affected_games: number;
  total_hidden?: number;
  action: 'hide' | 'unhide';
  restart_recommended?: boolean;
}

const Content: VFC<{ serverAPI: ServerAPI }> = ({ serverAPI }) => {

  const [loaded, setLoaded] = useState(false);
  const [vnInfo, setVnInfo] = useState<VNCollectionInfo>({ found: false });
  const [isProcessing, setIsProcessing] = useState(false);

  const loadVNInfo = async () => {
    try {
      const response = await serverAPI.callPluginMethod<{}, VNCollectionInfo>('get_vn_collection_info', {});
      const info = response.result as VNCollectionInfo;
      setVnInfo(info);
    } catch (error) {
      console.error('Error loading VN collection info:', error);
      setVnInfo({ 
        found: false, 
        message: 'Erro ao carregar informações da coleção VN' 
      });
    }
    setLoaded(true);
  };

  const showResultModal = (result: ActionResult) => {
    const title = result.success ? "✅ Sucesso!" : "❌ Erro";
    const message = result.success && result.restart_recommended 
      ? `${result.message}\n\n⚠️ Recomenda-se reiniciar o Steam ou alternar entre Desktop/Game Mode para que as mudanças sejam refletidas na interface.`
      : result.message;

    showModal(
      <ConfirmModal
        strTitle={title}
        strDescription={message}
        strOKButtonText="OK"
        onOK={() => {
          if (result.success) {
            loadVNInfo(); // Recarrega as informações após sucesso
          }
        }}
      />
    );
  };

  const handleHideGames = async () => {
    if (!vnInfo.found || !vnInfo.visible_games) return;

    showModal(
      <ConfirmModal
        strTitle="Confirmar Ação"
        strDescription={`Tem certeza que deseja ocultar todos os ${vnInfo.visible_games} jogos visíveis da coleção 'VN'?`}
        strOKButtonText="Sim, Ocultar"
        strCancelButtonText="Cancelar"
        onOK={async () => {
          setIsProcessing(true);
          try {
            const response = await serverAPI.callPluginMethod<{}, ActionResult>('hide_vn_games', {});
            const result = response.result as ActionResult;
            showResultModal(result);
          } catch (error) {
            console.error('Error hiding VN games:', error);
            showResultModal({
              success: false,
              message: 'Erro inesperado ao ocultar jogos',
              affected_games: 0,
              action: 'hide'
            });
          } finally {
            setIsProcessing(false);
          }
        }}
      />
    );
  };

  const handleUnhideGames = async () => {
    if (!vnInfo.found || !vnInfo.hidden_games) return;

    showModal(
      <ConfirmModal
        strTitle="Confirmar Ação"
        strDescription={`Tem certeza que deseja desocultar todos os ${vnInfo.hidden_games} jogos ocultos da coleção 'VN'?`}
        strOKButtonText="Sim, Desocultar"
        strCancelButtonText="Cancelar"
        onOK={async () => {
          setIsProcessing(true);
          try {
            const response = await serverAPI.callPluginMethod<{}, ActionResult>('unhide_vn_games', {});
            const result = response.result as ActionResult;
            showResultModal(result);
          } catch (error) {
            console.error('Error unhiding VN games:', error);
            showResultModal({
              success: false,
              message: 'Erro inesperado ao desocultar jogos',
              affected_games: 0,
              action: 'unhide'
            });
          } finally {
            setIsProcessing(false);
          }
        }}
      />
    );
  };

  const showInfoModal = () => {
    const infoText = `Este plugin permite ocultar/desocultar todos os jogos da coleção 'VN' da sua biblioteca Steam.

Como funciona:
• O plugin edita o arquivo localconfig.vdf do Steam
• Jogos ocultos são adicionados à coleção interna "Hidden"
• É recomendado reiniciar o Steam após as mudanças

Requisitos:
• Deve existir uma coleção chamada "VN" na sua biblioteca
• O Steam deve estar fechado ou você deve reiniciá-lo após as mudanças

⚠️ Um backup do arquivo de configuração é criado automaticamente antes de cada modificação.`;

    showModal(
      <ConfirmModal
        strTitle="ℹ️ Como Funciona"
        strDescription={infoText}
        strOKButtonText="Entendi"
      />
    );
  };

  useEffect(() => {
    loadVNInfo();
  }, []);

  return (
    <Focusable>
      <PanelSection title="Coleção VN">
        
        {!loaded && (
          <PanelSectionRow>
            <div style={{ textAlign: 'center', padding: '10px' }}>
              Carregando informações...
            </div>
          </PanelSectionRow>
        )}

        {loaded && !vnInfo.found && (
          <PanelSectionRow>
            <div style={{ 
              textAlign: 'center', 
              padding: '10px',
              color: '#ff6b6b'
            }}>
              <FaGamepad style={{ marginBottom: '8px', fontSize: '24px' }} />
              <div>{vnInfo.message || 'Coleção VN não encontrada'}</div>
            </div>
          </PanelSectionRow>
        )}

        {loaded && vnInfo.found && (
          <>
            <PanelSectionRow>
              <div style={{ 
                padding: '10px',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                borderRadius: '8px',
                marginBottom: '10px'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px' }}>
                  <span>Total de jogos:</span>
                  <strong>{vnInfo.total_games}</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px' }}>
                  <span>Jogos visíveis:</span>
                  <strong style={{ color: '#4ecdc4' }}>{vnInfo.visible_games}</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Jogos ocultos:</span>
                  <strong style={{ color: '#ff9f43' }}>{vnInfo.hidden_games}</strong>
                </div>
              </div>
            </PanelSectionRow>

            <PanelSectionRow>
              <ButtonItem
                layout="below"
                disabled={isProcessing || !vnInfo.visible_games}
                onClick={handleHideGames}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <FaEyeSlash />
                  <span>
                    {isProcessing ? 'Processando...' : 
                     !vnInfo.visible_games ? 'Nenhum jogo para ocultar' :
                     `Ocultar ${vnInfo.visible_games} jogos`}
                  </span>
                </div>
              </ButtonItem>
            </PanelSectionRow>

            <PanelSectionRow>
              <ButtonItem
                layout="below"
                disabled={isProcessing || !vnInfo.hidden_games}
                onClick={handleUnhideGames}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <FaEye />
                  <span>
                    {isProcessing ? 'Processando...' : 
                     !vnInfo.hidden_games ? 'Nenhum jogo para desocultar' :
                     `Desocultar ${vnInfo.hidden_games} jogos`}
                  </span>
                </div>
              </ButtonItem>
            </PanelSectionRow>
          </>
        )}

        <PanelSectionRow>
          <ButtonItem
            layout="below"
            onClick={() => loadVNInfo()}
            disabled={isProcessing}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FaGamepad />
              <span>Atualizar Informações</span>
            </div>
          </ButtonItem>
        </PanelSectionRow>

      </PanelSection>

      <PanelSection title="Ajuda">
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            onClick={showInfoModal}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FaInfoCircle />
              <span>Como Funciona</span>
            </div>
          </ButtonItem>
        </PanelSectionRow>
      </PanelSection>
    </Focusable>
  );
};

export default definePlugin((serverApi: ServerAPI) => {
  return {
    title: <div className={staticClasses.Title}>VN Hider</div>,
    content: <Content serverAPI={serverApi} />,
    icon: <FaEyeSlash />,
  };
});
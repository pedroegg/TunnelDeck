import {
  definePlugin,
  PanelSection,
  PanelSectionRow,
  ServerAPI,
  staticClasses,
  ButtonItem,
} from "decky-frontend-lib";

import {
  VFC,
  useEffect,
  useState
} from "react";

import { FaEyeSlash, FaEye } from "react-icons/fa";

const getSteamId = (): string | undefined => {
  try {
    // @ts-ignore Steam environment provides SteamClient
    const id = window.SteamClient?.User?.GetSteamID?.();
    return id?.toString?.();
  } catch (e) {
    return undefined;
  }
};

const Content: VFC<{ serverAPI: ServerAPI }> = ({ serverAPI }) => {

  const [steamId, setSteamId] = useState<string | undefined>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | undefined>();

  const act = async (hide: boolean) => {
    const sid = steamId || getSteamId();
    if (!sid) {
      setMessage("SteamID não encontrado. Abra no Steam UI.");
      return;
    }
    setSteamId(sid);
    setBusy(true);
    setMessage(undefined);
    try {
      const res = await serverAPI.callPluginMethod('set_hidden_for_collection', { steamid: sid, display_name: 'VN', hide });
      const data = res.result as { hidden_count?: number, affected?: number, error?: string };
      if ((data as any)?.error) {
        setMessage((data as any).error as string);
      } else {
        setMessage(`OK. Afetados: ${data?.affected ?? 0}. Ocultos agora: ${data?.hidden_count ?? 0}.`);
      }
    } catch (e: any) {
      setMessage(e?.message || 'Falha ao executar.');
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    setSteamId(getSteamId());
  }, []);

  return (
    <>
      <PanelSection title="VN Hider">
        <PanelSectionRow>
          <ButtonItem disabled={busy} onClick={() => act(true)}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <FaEyeSlash /> Ocultar todos da "VN"
            </div>
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem disabled={busy} onClick={() => act(false)}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <FaEye /> Desocultar todos da "VN"
            </div>
          </ButtonItem>
        </PanelSectionRow>
        {message && (
          <PanelSectionRow>
            {message}
          </PanelSectionRow>
        )}
      </PanelSection>
    </>
  );
};

export default definePlugin((serverApi: ServerAPI) => {
  return {
    title: <div className={staticClasses.Title}>VN Hider</div>,
    content: <Content serverAPI={serverApi} />,
    icon: <FaEyeSlash />,
  };
});

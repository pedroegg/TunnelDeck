declare module "*.svg" {
  const content: string;
  export default content;
}

declare module "*.png" {
  const content: string;
  export default content;
}

declare module "*.jpg" {
  const content: string;
  export default content;
}

// Tipos específicos do plugin
export interface VNCollectionInfo {
  found: boolean;
  total_games?: number;
  hidden_games?: number;
  visible_games?: number;
  collection_key?: string;
  message?: string;
}

export interface ActionResult {
  success: boolean;
  message: string;
  affected_games: number;
  total_hidden?: number;
  action: 'hide' | 'unhide';
  restart_recommended?: boolean;
}
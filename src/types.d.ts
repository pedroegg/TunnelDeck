// Tipos para o plugin Game Collection Manager

export interface Collection {
  display_name: string;
  appids: number[];
  count: number;
}

export interface CollectionInfo {
  [key: string]: Collection;
}

export interface PluginResponse<T> {
  result: T;
  success: boolean;
}

export interface HideShowResult {
  hidden_count: number;
  affected: number;
  message: string;
}
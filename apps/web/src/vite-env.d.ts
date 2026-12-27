/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_COMPARE_API_BASE_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

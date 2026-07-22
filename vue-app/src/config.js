// Single source of truth for the deployment's public origin. Set VITE_PUBLIC_ORIGIN
// once per environment; everything that needs the domain imports it from here.
export const PUBLIC_ORIGIN = import.meta.env.VITE_PUBLIC_ORIGIN || 'http://localhost:3000'

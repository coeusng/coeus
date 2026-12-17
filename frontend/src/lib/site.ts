// Base URL of the COEUS web app (Django). Set NEXT_PUBLIC_APP_URL at build time,
// e.g. NEXT_PUBLIC_APP_URL=https://app.example.com npm run build
export const APP_URL = (process.env.NEXT_PUBLIC_APP_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

export const appUrl = (path: string) => `${APP_URL}${path.startsWith("/") ? path : `/${path}`}`;

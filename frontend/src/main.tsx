import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { setNonce } from "get-nonce";
import { App } from "./App";
import "@/styles/globals.css";

// W3-PR3: Wire per-request server CSP nonce into react-remove-scroll / Radix UI
// before mounting the React tree so injected dialog scroll-lock <style> tags
// carry the valid nonce under strict `style-src 'self' 'nonce-...'` CSP.
const cspNonceMeta = document.querySelector<HTMLMetaElement>('meta[name="csp-nonce"]');
const cspNonce = cspNonceMeta?.content?.trim();
if (cspNonce && cspNonce !== "__QUANTFLOW_CSP_NONCE__") {
  setNonce(cspNonce);
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5_000,
      retry: 1,
      refetchOnWindowFocus: false,
      // Odyssey-UI REV-012: stop polling while the tab is hidden — the
      // session panel polls every 5s and would otherwise keep hitting a
      // live-trading backend from a background tab.
      refetchIntervalInBackground: false,
    },
  },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </StrictMode>,
);

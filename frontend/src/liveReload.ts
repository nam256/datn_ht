import { useEffect } from "react";

function isTyping(): boolean {
  const el = document.activeElement;
  return el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement;
}

/** Tải lại màn khi có tín hiệu đúng đường dẫn, trừ lúc đang gõ ô nhập. */
export function useLiveReload(hrefs: readonly string[], reload: () => void) {
  const key = hrefs.join("|");
  useEffect(() => {
    const wanted = new Set(key.split("|").filter(Boolean));
    const onLive = (event: Event) => {
      const href = (event as CustomEvent<string>).detail;
      if (!wanted.has(href)) return;
      if (isTyping()) return;
      reload();
    };
    window.addEventListener("oxeyns-live", onLive);
    return () => window.removeEventListener("oxeyns-live", onLive);
  }, [key, reload]);
}

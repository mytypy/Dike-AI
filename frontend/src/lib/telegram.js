// Тонкая обёртка над Telegram Mini Apps SDK.
export const tg = typeof window !== 'undefined' ? window.Telegram?.WebApp : undefined;

export function initTelegram() {
  if (!tg) return;
  tg.ready();
  tg.expand();
  try {
    tg.setHeaderColor('#0d0f14');
    tg.setBackgroundColor('#0d0f14');
  } catch (_) {}
}

export const tgInitData = tg?.initData || '';
export const tgUser = tg?.initDataUnsafe?.user || null;
export const isTelegram = Boolean(tg && tg.initData);

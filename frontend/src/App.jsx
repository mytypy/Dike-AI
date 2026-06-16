import { useCallback, useEffect, useState } from 'react';
import { authorize, getHistory } from './api/client';
import { initTelegram, tgInitData, tgUser, isTelegram } from './lib/telegram';
import Header from './components/Header';
import Tabs from './components/Tabs';
import Toaster from './components/Toaster';
import CheckView from './views/CheckView';
import HistoryView from './views/HistoryView';
import StatsView from './views/StatsView';
import FilesView from './views/FilesView';
import ReportScreen from './views/ReportScreen';

export default function App() {
  const [auth, setAuth] = useState('loading'); // loading | ok | error
  const [authError, setAuthError] = useState('');
  const [tab, setTab] = useState('check');
  const [reloadKey, setReloadKey] = useState(0); // дёргаем для перезагрузки истории/статистики
  const [count, setCount] = useState(0);
  const [reportId, setReportId] = useState(null);

  const refreshCount = useCallback(async () => {
    try {
      const h = await getHistory();
      setCount(Array.isArray(h) ? h.length : 0);
    } catch (_) {}
  }, []);

  // Авторизация при старте.
  const doAuth = useCallback(async () => {
    setAuth('loading');
    setAuthError('');
    try {
      await authorize(tgInitData);
      setAuth('ok');
      refreshCount();
    } catch (err) {
      setAuth('error');
      setAuthError(err.message || 'Ошибка авторизации');
    }
  }, [refreshCount]);

  useEffect(() => {
    initTelegram();
    doAuth();
  }, [doAuth]);

  const onDone = useCallback(() => {
    setReloadKey((k) => k + 1);
    refreshCount();
  }, [refreshCount]);

  if (auth === 'loading') {
    return (
      <>
        <Header userName="…" count={count} outsideTelegram={!isTelegram} />
        <main className="view">
          <div className="state"><div className="state__icon">⏳</div><h3>Подключение…</h3><p>Авторизация в Dike AI</p></div>
        </main>
      </>
    );
  }

  if (auth === 'error') {
    return (
      <>
        <Header userName="Гость" count={0} outsideTelegram={!isTelegram} />
        <main className="view">
          <div className="state">
            <div className="state__icon">🔌</div>
            <h3>Не удалось авторизоваться</h3>
            <p>{authError}</p>
            <button className="btn btn--primary" style={{ marginTop: 18 }} onClick={doAuth}>Повторить</button>
          </div>
        </main>
      </>
    );
  }

  const userName = tgUser?.first_name || (isTelegram ? 'Пользователь' : 'Демо-режим');

  return (
    <>
      <Header userName={userName} count={count} outsideTelegram={!isTelegram} />
      <Tabs active={tab} onChange={setTab} />

      <main className="view">
        {tab === 'check' && <CheckView onDone={onDone} onOpenReport={setReportId} />}
        {tab === 'history' && <HistoryView reloadKey={reloadKey} onOpenReport={setReportId} />}
        {tab === 'stats' && <StatsView reloadKey={reloadKey} />}
        {tab === 'files' && <FilesView />}
      </main>

      {reportId != null && <ReportScreen id={reportId} onClose={() => setReportId(null)} />}

      <Toaster />
    </>
  );
}

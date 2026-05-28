import { createContext, useState, useEffect, useContext } from 'react';
import { Auth, HandShake } from '../requests/auth';
import DownloadPage from '../pages/loadingpage';


const UserContext = createContext(null);


export function UserProvider({ children }) {
  const [isAuthChecked, setIsAuthChecked] = useState(false);
  const [user, setUser] = useState(null);

  const url = "https://collegeboard.ru/api";
  // -----------------------------
  // localStorage helpers
  // -----------------------------
  const setToken = (key, token) => {
    try {
      localStorage.setItem(key, token);
    } catch (e) {
      console.error('localStorage error:', e);
    }
  };

  const getToken = (key) => {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  };

  const removeToken = (key) => {
    localStorage.removeItem(key);
  };

  // -----------------------------
  // AUTH FLOW (ОДИН РАЗ)
  // -----------------------------
  const initAuth = async () => {
    try {
      const token = getToken('accessToken');

      // 1. если токен есть → проверяем его
      if (token) {
        const handshake = await HandShake(url + '/auth/handshake/');
        console.log('Ответ от HandShake: ', handshake)

        if (handshake?.response === 'Ok') {
          setUser({ token });
          setIsAuthChecked(true);
          return;
        }

        // 2. handshake провалился (токен истёк/невалиден) → чистим и идём в Telegram auth
        console.log('Токен невалидный, переавторизация через Telegram')
        removeToken('accessToken');
      }

      // 3. логинимся через Telegram WebApp (как при отсутствии токена, так и после провала handshake)
      const tg = window.Telegram?.WebApp;
      if (!tg) {
        console.error('Telegram WebApp SDK is not available');
        setUser(null);
        setIsAuthChecked(true);
        return;
      }

      tg.ready();
      const initData = tg.initData;

      if (!initData) {
        console.error('Telegram initData is empty');
        setUser(null);
        setIsAuthChecked(true);
        return;
      }

      const auth = await Auth(url + '/auth/authorization/', initData);
      console.log('Результат логина: ')

      if (auth?.accessToken) {
        setToken('accessToken', auth.accessToken);
        setUser({ token: auth.accessToken });
      } else {
        console.log('Auth error:', auth?.error);
      }

      setIsAuthChecked(true);
    } catch (e) {
      console.error('Ошибка авторизации', e);
      setIsAuthChecked(true);
    }
  };

  useEffect(() => {
    initAuth();
  }, []);


  if (!isAuthChecked) return <DownloadPage />;


  return (
    <UserContext.Provider
      value={{
        user,
        url,
        getToken,
        setToken,
        removeToken,
        setUser,
      }}
    >
      {children}
    </UserContext.Provider>
  );
}

export const useUser = () => useContext(UserContext);

import { createContext, useState, useEffect, useContext } from 'react';
import { Auth, HandShake, RefreshTokens } from '../requests/auth';
import DownloadPage from '../pages/loadingpage';


const UserContext = createContext(null);


export function UserProvider({ children }) {
  const [isAuthChecked, setIsAuthChecked] = useState(false);
  const [user, setUser] = useState(null);

  const url = import.meta.env.VITE_API_URL;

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
        const handshake = await HandShake(token, url + '/auth/handshake/');
        console.log('Ответ от HandShake: ', handshake)

        if (handshake?.response === 'Ok') {
          setUser({ token });
          setIsAuthChecked(true);
          return;
        }

        // 2. пробуем refresh
        const refresh = await RefreshTokens(url + '/auth/refresh/');
        console.log('Ответ от Refresh: ', refresh)

        if (refresh?.accessToken) {
          setToken('accessToken', refresh.accessToken);
          setUser({ token: refresh.accessToken });
          setIsAuthChecked(true);
          return;
        }

        // 3. если всё упало — чистим
        console.log('Все сломалось')
        removeToken('accessToken');
        setUser(null);
        setIsAuthChecked(true);
        return;
      }

      // 4. если токена нет → логинимся
      const auth = await Auth('asdasd', url + '/auth/authorization/');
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
import { createContext, useState, useEffect, useContext } from 'react';
import { Auth,  HandShake, RefreshTokens } from '../requests/auth';
import DownloadPage from '../pages/loadingpage';

const UserContext = createContext(null);


export function UserProvider({ children }) {
  const [isLoading, setIsLoading] = useState(true);
  const url = import.meta.env.VITE_API_URL

  const setLocalStoarge = (key, token) => {
    localStorage.setItem(key, token)
  }

  const getFromLocalStoarge = (key) => {
    return localStorage.getItem(key)
  }

  useEffect(() => {
    async function fetchUser() {
      const token = getFromLocalStoarge('accessToken')

      if (token) {
        const response_handshake = await HandShake(token, url + '/auth/handshake/')
        console.log('Response HandShake: ', response_handshake.response)

        if (response_handshake.response === 'Ok') {
          setIsLoading(false);
          return

        } else {
          const refresh_response = await RefreshTokens(url + '/auth/refresh/')
          console.log('Refresh Response ', refresh_response.accessToken)

          if (refresh_response.accessToken) {
            setLocalStoarge('accessToken', refresh_response.accessToken)
            setIsLoading(false);
            return 
          } 
        }
      } else {
          const response_auth = await Auth('asdasd', url + '/auth/authorization/')

          if (response_auth.accessToken) {
            console.log(response_auth)
            setLocalStoarge('accessToken', response_auth.accessToken)
            setIsLoading(false);

          } else {
            console.log('Ошибка авториазции: ', response_auth.error)
          }

          return
      }
    }

    fetchUser();
  }, []);

  if (isLoading) return <DownloadPage />;

  return <UserContext.Provider value={{ getFromLocalStoarge, setLocalStoarge, url }}>{children}</UserContext.Provider>;
}

export const useUser = () => useContext(UserContext);
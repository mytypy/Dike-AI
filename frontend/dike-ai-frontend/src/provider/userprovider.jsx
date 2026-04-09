import { createContext, useState, useEffect, useContext } from 'react';
import { Auth } from '../requests/user';
import DownloadPage from '../pages/loadingpage';

const UserContext = createContext(null);


export function UserProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const url = import.meta.env.VITE_API_URL


  const token = localStorage.getItem('accessToken')

  if (token) {
    const response_handshake = ''

    if (response_handshake) {
      setUser(null);
      setIsLoading(false);
      return

    } else {
      const refresh_response = ''

      if (refresh_response) {
        setLocalStoarge('acccessToken', refresh_response)
        setUser(null);
        setIsLoading(false);
        return 
      } else {
        const response_auth = ''
        setLocalStoarge('acccessToken', response_auth)
        setUser(null);
        setIsLoading(false);
        return
      }
    }
  }

  useEffect(() => {
    async function fetchUser() {
      const localUser = localStorage.getItem('accessToken');

      if (localUser) {
        setUser(null);
        setIsLoading(false);
        return;
      }

      try {
        const res = await fetch('');
        // const data = await res.json();
        setUser(null);

      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(true);
      }
    }

    fetchUser();
  }, []);

  // if (isLoading) return <DownloadPage />;

  return <UserContext.Provider value={{ user }}>{children}</UserContext.Provider>;
}

export const useUser = () => useContext(UserContext);
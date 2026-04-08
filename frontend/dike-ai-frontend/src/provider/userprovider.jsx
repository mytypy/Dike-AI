import { createContext, useState, useEffect, useContext } from 'react';
import DownloadPage from '../pages/loadingpage';

const UserContext = createContext(null);


export function UserProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function fetchUser() {
      const localUser = localStorage.getItem('user');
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

//   if (isLoading) return <DownloadPage />;

  return <UserContext.Provider value={{ user }}>{children}</UserContext.Provider>;
}

export const useUser = () => useContext(UserContext);
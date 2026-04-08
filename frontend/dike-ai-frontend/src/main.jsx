import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { UserProvider } from './provider/userprovider.jsx'
import Page from './pages/mainPage.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <UserProvider>
      <Page />
    </UserProvider>
  </StrictMode>
)

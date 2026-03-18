import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import ErrorBoundary from './components/ErrorBoundary';
import ChatPage from './pages/ChatPage';
import LogsPage from './pages/LogsPage';
import UserDataPage from './pages/UserDataPage';
import ProjectsPage from './pages/ProjectsPage';
import ProjectDetailPage from './pages/ProjectDetailPage';
import { TemporaryChatProvider } from './contexts/TemporaryChatContext';
import { SessionProvider } from './contexts/SessionContext';

function App() {
  const handleNewChat = () => {
    // Reset chat state or navigate to new chat
    window.location.href = '/';
  };

  return (
    <ErrorBoundary>
      <SessionProvider>
        <TemporaryChatProvider>
          <Router>
            <div className="flex h-screen bg-dark-300">
              <Sidebar onNewChat={handleNewChat} />
              <div className="flex-1 overflow-hidden">
                <Routes>
                  <Route path="/" element={<ChatPage />} />
                  <Route path="/logs" element={<LogsPage />} />
                  <Route path="/user-data" element={<UserDataPage />} />
                  <Route path="/projects" element={<ProjectsPage />} />
                  <Route path="/projects/:projectId" element={<ProjectDetailPage />} />
                </Routes>
              </div>
            </div>
          </Router>
        </TemporaryChatProvider>
      </SessionProvider>
    </ErrorBoundary>
  );
}

export default App;

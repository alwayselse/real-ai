import React, { createContext, useContext, useState, type ReactNode } from 'react';

interface TemporaryChatContextType {
  isTemporaryMode: boolean;
  setTemporaryMode: (enabled: boolean) => void;
}

const TemporaryChatContext = createContext<TemporaryChatContextType | undefined>(undefined);

export const useTemporaryChat = () => {
  const context = useContext(TemporaryChatContext);
  if (!context) {
    throw new Error('useTemporaryChat must be used within TemporaryChatProvider');
  }
  return context;
};

interface TemporaryChatProviderProps {
  children: ReactNode;
}

export const TemporaryChatProvider: React.FC<TemporaryChatProviderProps> = ({ children }) => {
  const [isTemporaryMode, setTemporaryMode] = useState(false);

  return (
    <TemporaryChatContext.Provider value={{ isTemporaryMode, setTemporaryMode }}>
      {children}
    </TemporaryChatContext.Provider>
  );
};

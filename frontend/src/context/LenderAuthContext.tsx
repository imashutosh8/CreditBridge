'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';

interface LenderAuthContextType {
  isLenderAuthenticated: boolean;
  loginLender: (passkey: string) => boolean;
  logoutLender: () => void;
}

const LenderAuthContext = createContext<LenderAuthContextType | undefined>(undefined);

export const LenderAuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isLenderAuthenticated, setIsLenderAuthenticated] = useState<boolean>(false);

  useEffect(() => {
    const auth = localStorage.getItem('creditbridge_lender_auth');
    if (auth === 'true') {
      setIsLenderAuthenticated(true);
    }
  }, []);

  const loginLender = (passkey: string): boolean => {
    if (passkey.trim() === 'lender123') {
      setIsLenderAuthenticated(true);
      localStorage.setItem('creditbridge_lender_auth', 'true');
      return true;
    }
    return false;
  };

  const logoutLender = () => {
    setIsLenderAuthenticated(false);
    localStorage.removeItem('creditbridge_lender_auth');
  };

  return (
    <LenderAuthContext.Provider value={{ isLenderAuthenticated, loginLender, logoutLender }}>
      {children}
    </LenderAuthContext.Provider>
  );
};

export const useLenderAuth = () => {
  const context = useContext(LenderAuthContext);
  if (!context) {
    throw new Error('useLenderAuth must be used within a LenderAuthProvider');
  }
  return context;
};

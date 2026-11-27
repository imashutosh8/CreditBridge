'use client';

import React from 'react';
import { LanguageProvider } from '@/context/LanguageContext';
import { LenderAuthProvider } from '@/context/LenderAuthContext';

export default function Providers({ children }: { children: React.ReactNode }) {
  return (
    <LanguageProvider>
      <LenderAuthProvider>
        {children}
      </LenderAuthProvider>
    </LanguageProvider>
  );
}

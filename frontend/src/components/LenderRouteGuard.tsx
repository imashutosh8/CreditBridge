'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { ShieldAlert, KeyRound, ArrowLeft, ShieldCheck } from 'lucide-react';
import { useLenderAuth } from '@/context/LenderAuthContext';
import { useLanguage } from '@/context/LanguageContext';

export default function LenderRouteGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { isLenderAuthenticated, loginLender } = useLenderAuth();
  const { t } = useLanguage();

  const [passkeyInput, setPasskeyInput] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  if (isLenderAuthenticated) {
    return <>{children}</>;
  }

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    const success = loginLender(passkeyInput);
    if (!success) {
      setErrorMsg(t.lenderGuard.invalidPasskey);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col justify-center items-center px-4 font-sans">
      <div className="bg-white border border-slate-200 rounded-3xl p-8 max-w-md w-full shadow-lg space-y-6">
        
        <div className="text-center space-y-3">
          <div className="w-12 h-12 bg-amber-100 border border-amber-300 text-amber-800 rounded-2xl flex items-center justify-center mx-auto">
            <KeyRound className="w-6 h-6 stroke-[2.5]" />
          </div>
          <h2 className="text-xl font-extrabold text-slate-900">
            {t.lenderGuard.title}
          </h2>
          <p className="text-xs text-slate-600 leading-relaxed">
            {t.lenderGuard.subtitle}
          </p>
        </div>

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="text-xs font-bold text-slate-700 block mb-1.5 uppercase tracking-wider">
              {t.lenderGuard.passkeyLabel}
            </label>
            <input
              type="password"
              placeholder={t.lenderGuard.passkeyPlaceholder}
              value={passkeyInput}
              onChange={(e) => setPasskeyInput(e.target.value)}
              className="w-full px-4 py-3 bg-slate-50 border border-slate-300 rounded-xl text-xs font-mono text-slate-900 focus:outline-none focus:border-teal-600 focus:bg-white transition"
              required
            />
          </div>

          {errorMsg && (
            <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 font-medium">
              {errorMsg}
            </div>
          )}

          <button
            type="submit"
            className="w-full py-3 bg-teal-600 hover:bg-teal-700 text-white text-xs font-bold rounded-xl transition shadow-md shadow-teal-600/20"
          >
            {t.lenderGuard.submitBtn}
          </button>
        </form>

        <div className="pt-4 border-t border-slate-100 text-center">
          <button
            onClick={() => router.push('/applicant')}
            className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-teal-700 transition"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>{t.lenderGuard.cancelBtn}</span>
          </button>
        </div>

      </div>
    </div>
  );
}

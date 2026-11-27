'use client';

import { useState, useEffect } from 'react';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { Clock, Phone, Lock, LogIn, ShieldCheck, RefreshCw, AlertCircle, TrendingUp, FileText, History } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { fetchUserHistory, ScoreCheckRecord, ScoreCheckUser } from '@/lib/api';

function formatDateTime(isoStr: string): { date: string; time: string } {
  const d = new Date(isoStr);
  const date = d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'Asia/Kolkata' });
  const time = d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata' });
  return { date, time };
}

function getRiskStyle(risk: string) {
  if (risk.toLowerCase().includes('low')) return 'bg-emerald-50 text-emerald-800 border-emerald-300';
  if (risk.toLowerCase().includes('medium')) return 'bg-amber-50 text-amber-800 border-amber-300';
  return 'bg-rose-50 text-rose-800 border-rose-300';
}

function getScoreColor(score: number) {
  if (score >= 750) return 'text-emerald-700';
  if (score >= 600) return 'text-amber-700';
  return 'text-rose-700';
}

export default function UserHistoryPage() {
  const router = useRouter();

  const [phone, setPhone] = useState('');
  const [pin, setPin] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [user, setUser] = useState<ScoreCheckUser | null>(null);
  const [history, setHistory] = useState<ScoreCheckRecord[]>([]);

  // Auto-load from sessionStorage on mount — if user already logged in via upload page
  useEffect(() => {
    const sessionPhone = sessionStorage.getItem('cb_user_phone');
    const sessionPin = sessionStorage.getItem('cb_user_pin');
    if (sessionPhone && sessionPin) {
      setPhone(sessionPhone);
      setPin(sessionPin);
      loadHistory(sessionPhone, sessionPin);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const loadHistory = async (ph: string, p: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetchUserHistory(ph, p);
      setUser(res.user);
      setHistory(res.history);
    } catch (err: any) {
      setError(err.message || 'Invalid phone number or PIN.');
      setUser(null);
      setHistory([]);
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    loadHistory(phone.trim(), pin.trim());
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-3xl w-full mx-auto px-4 sm:px-6 py-10 space-y-8">

        {/* Header */}
        <div className="text-center space-y-2">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-teal-100 border border-teal-200 mb-1">
            <History className="w-7 h-7 text-teal-600" />
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">My Score History</h1>
          <p className="text-xs text-slate-500 leading-relaxed max-w-md mx-auto">
            View all your past CreditBridge score checks with date and time.
          </p>
        </div>

        {/* Loading spinner — shown during auto-login from session or manual login */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-16 gap-3">
            <RefreshCw className="w-7 h-7 animate-spin text-teal-500" />
            <p className="text-sm font-semibold text-slate-500">Loading your history...</p>
          </div>
        )}

        {/* Login form — only shown when NOT loading and user not yet loaded */}
        {!loading && !user && (
          <form onSubmit={handleLogin} className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 space-y-5 shadow-sm max-w-sm mx-auto">
            <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <LogIn className="w-4 h-4 text-teal-600" /> Log In to View History
            </h2>

            {error && (
              <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 font-medium flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                {error}
              </div>
            )}

            <div className="space-y-1">
              <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                <Phone className="w-3 h-3" /> Phone Number
              </label>
              <input
                type="tel" required value={phone}
                onChange={e => setPhone(e.target.value)}
                placeholder="Your registered phone"
                className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
              />
            </div>

            <div className="space-y-1">
              <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                <Lock className="w-3 h-3" /> PIN
              </label>
              <input
                type="password" required value={pin}
                onChange={e => setPin(e.target.value)}
                placeholder="Your PIN"
                className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
              />
            </div>

            <button
              type="submit" disabled={loading}
              className="w-full py-3 bg-teal-600 hover:bg-teal-700 disabled:bg-slate-300 text-white font-bold text-sm rounded-xl transition shadow-md flex items-center justify-center gap-2"
            >
              <LogIn className="w-4 h-4" />
              View My History
            </button>

            <button
              type="button"
              onClick={() => router.push('/applicant/upload')}
              className="w-full text-xs text-slate-500 hover:text-teal-600 transition text-center"
            >
              ← Back to Upload
            </button>
          </form>
        )}

        {/* History view — shown once user is authenticated */}
        {!loading && user && (
          <div className="space-y-6">

            {/* User info strip */}
            <div className="flex items-center justify-between p-4 bg-teal-50 border border-teal-200 rounded-2xl">
              <div className="space-y-0.5">
                <p className="text-sm font-extrabold text-teal-900">{user.name}</p>
                <p className="text-xs text-teal-700 font-mono">{user.phone}</p>
                {user.email && <p className="text-xs text-teal-600">{user.email}</p>}
              </div>
              <div className="text-right">
                <p className="text-xs font-bold text-slate-700">
                  {history.length} Score Check{history.length !== 1 ? 's' : ''}
                </p>
                <button
                  onClick={() => {
                    setUser(null);
                    setHistory([]);
                    setPhone('');
                    setPin('');
                    sessionStorage.removeItem('cb_user_phone');
                    sessionStorage.removeItem('cb_user_pin');
                    sessionStorage.removeItem('cb_user_name');
                  }}
                  className="text-[11px] text-rose-500 hover:underline mt-0.5"
                >
                  Log out
                </button>
              </div>
            </div>

            {/* Empty state */}
            {history.length === 0 ? (
              <div className="p-10 text-center text-slate-400 bg-white border border-slate-200 rounded-2xl">
                <History className="w-8 h-8 mx-auto mb-3 text-slate-300" />
                <p className="text-sm font-semibold">No score checks yet.</p>
                <p className="text-xs mt-1">Upload your documents to get your first CreditBridge Score.</p>
                <button
                  onClick={() => router.push('/applicant/upload')}
                  className="mt-4 px-5 py-2 bg-teal-600 hover:bg-teal-700 text-white text-xs font-bold rounded-xl transition"
                >
                  Check Score Now
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                {history.map((check, idx) => {
                  const { date, time } = formatDateTime(check.checked_at);
                  return (
                    <div key={check.id} className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-3">
                      <div className="flex items-start justify-between gap-4">
                        <div className="space-y-1">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className={`text-2xl font-black ${getScoreColor(check.creditbridge_score)}`}>
                              {check.creditbridge_score}
                            </span>
                            <span className="text-xs text-slate-400 font-medium">/ 900</span>
                            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[11px] font-bold ${getRiskStyle(check.risk_category)}`}>
                              <TrendingUp className="w-3 h-3" />
                              {check.risk_category}
                            </span>
                          </div>
                          <p className="text-xs text-slate-500">
                            Repayment probability:{' '}
                            <span className="font-bold text-slate-700">
                              {(check.repayment_probability * 100).toFixed(1)}%
                            </span>
                          </p>
                        </div>

                        <div className="text-right shrink-0">
                          <div className="flex items-center gap-1 text-xs text-slate-700 font-semibold justify-end">
                            <Clock className="w-3.5 h-3.5 text-teal-600" />
                            {time}
                          </div>
                          <p className="text-[11px] text-slate-500 mt-0.5">{date}</p>
                          {idx === 0 && (
                            <span className="inline-block mt-1 px-2 py-0.5 bg-teal-100 text-teal-700 rounded-full text-[10px] font-bold">
                              Latest
                            </span>
                          )}
                        </div>
                      </div>

                      <div className="flex items-center gap-4 pt-2 border-t border-slate-100 text-xs text-slate-500">
                        {check.documents_count > 0 && (
                          <span className="flex items-center gap-1">
                            <FileText className="w-3.5 h-3.5 text-teal-500" />
                            {check.documents_count} document{check.documents_count !== 1 ? 's' : ''} analyzed
                          </span>
                        )}
                        <span className="font-mono text-slate-400 text-[10px] ml-auto">{check.id}</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Action buttons */}
            <div className="flex gap-3">
              <button
                onClick={() => router.push('/applicant/upload')}
                className="flex-1 py-3 border border-teal-300 text-teal-700 hover:bg-teal-50 font-bold text-sm rounded-xl transition flex items-center justify-center gap-2"
              >
                <ShieldCheck className="w-4 h-4" /> Check Score Again
              </button>
              <button
                onClick={() => loadHistory(phone, pin)}
                className="py-3 px-4 border border-slate-300 text-slate-600 hover:bg-slate-50 font-bold text-sm rounded-xl transition"
                title="Refresh"
              >
                <RefreshCw className="w-4 h-4" />
              </button>
            </div>

          </div>
        )}

      </main>
    </div>
  );
}

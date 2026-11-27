'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { UploadCloud, FileText, Info, ShieldCheck, CheckCircle2, AlertCircle, X, RefreshCw, Trash2, ArrowRight, User, Phone, Lock, Mail, LogIn, UserPlus, Clock, History } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';
import { uploadDocuments, scoreFromDocuments, registerUser, loginUser } from '@/lib/api';

interface FileItem {
  file: File;
  id: string;
  status: 'idle' | 'uploading' | 'success' | 'failed';
  message?: string;
  docId?: string;
}

type AuthMode = 'choose' | 'register' | 'login';

export default function UploadGuidancePage() {
  const { t, language } = useLanguage();
  const g = t.uploadGuidance;
  const p = t.processingSteps;
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);

  // ── Auth gate state ──────────────────────────────────────────────────────
  const [authMode, setAuthMode] = useState<AuthMode>('choose');
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(() => {
    if (typeof window !== 'undefined') {
      return !!sessionStorage.getItem('cb_user_phone');
    }
    return false;
  });
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);

  // Register form
  const [regName, setRegName] = useState('');
  const [regPhone, setRegPhone] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPin, setRegPin] = useState('');

  // Login form
  const [loginPhone, setLoginPhone] = useState('');
  const [loginPin, setLoginPin] = useState('');

  // ── Upload state ─────────────────────────────────────────────────────────
  const [files, setFiles] = useState<FileItem[]>([]);
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [currentStep, setCurrentStep] = useState<number>(0);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [scoreResult, setScoreResult] = useState<any>(null);
  const [globalError, setGlobalError] = useState<string | null>(null);

  const stepsList = [p.step1, p.step2, p.step3, p.step4, p.step5];

  // ── Auth handlers ────────────────────────────────────────────────────────

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthLoading(true);
    setAuthError(null);
    try {
      const res = await registerUser({
        name: regName.trim(),
        phone: regPhone.trim(),
        pin: regPin.trim(),
        email: regEmail.trim() || undefined
      });
      sessionStorage.setItem('cb_user_phone', res.user.phone);
      sessionStorage.setItem('cb_user_pin', regPin.trim());
      sessionStorage.setItem('cb_user_name', res.user.name);
      setIsAuthenticated(true);
    } catch (err: any) {
      setAuthError(err.message || 'Registration failed. Please try again.');
    } finally {
      setAuthLoading(false);
    }
  };

  const handleLogin = async (e: React.FormEvent, redirectToHistory = false) => {
    e.preventDefault();
    setAuthLoading(true);
    setAuthError(null);
    try {
      const res = await loginUser(loginPhone.trim(), loginPin.trim());
      sessionStorage.setItem('cb_user_phone', res.user.phone);
      sessionStorage.setItem('cb_user_pin', loginPin.trim());
      sessionStorage.setItem('cb_user_name', res.user.name);
      setIsAuthenticated(true);
      if (redirectToHistory) {
        router.push('/applicant/history');
      }
    } catch (err: any) {
      setAuthError(err.message || 'Invalid phone or PIN. Please try again.');
    } finally {
      setAuthLoading(false);
    }
  };

  // ── Upload handlers ──────────────────────────────────────────────────────

  const handleFilesAdded = (newFiles: FileList | File[]) => {
    setGlobalError(null);
    const addedList: FileItem[] = [];

    if (files.length + newFiles.length > 5) {
      setGlobalError(g.maxLimitReached);
    }

    Array.from(newFiles).forEach((file) => {
      if (files.length + addedList.length >= 5) return;

      let status: 'idle' | 'failed' = 'idle';
      let message: string | undefined = undefined;

      const ext = file.name.split('.').pop()?.toLowerCase();
      if (ext !== 'pdf') {
        status = 'failed';
        message = g.invalidPdf;
      } else if (file.size > 10 * 1024 * 1024) {
        status = 'failed';
        message = g.fileTooLarge;
      }

      addedList.push({
        file,
        id: Math.random().toString(36).substring(2, 9),
        status,
        message
      });
    });

    setFiles((prev) => [...prev, ...addedList]);
  };

  const handleDragOver = (e: React.DragEvent) => { e.preventDefault(); setIsDragging(true); };
  const handleDragLeave = (e: React.DragEvent) => { e.preventDefault(); setIsDragging(false); };
  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) handleFilesAdded(e.dataTransfer.files);
  };
  const removeFile = (id: string) => setFiles((prev) => prev.filter((f) => f.id !== id));

  const handleFullPipelineExecution = async () => {
    const validFiles = files.filter((f) => f.status !== 'failed');
    if (validFiles.length === 0) { setGlobalError(g.invalidPdf); return; }

    setIsSubmitting(true);
    setGlobalError(null);
    setUploadResult(null);
    setScoreResult(null);

    setCurrentStep(1);
    await new Promise((r) => setTimeout(r, 600));

    const formData = new FormData();
    validFiles.forEach((item) => formData.append('files', item.file));

    try {
      setCurrentStep(2);
      const uploadRes = await uploadDocuments(formData);
      setUploadResult(uploadRes);

      setFiles((prev) =>
        prev.map((item) => {
          const match = uploadRes.documents?.find((d: any) => d.file_name === item.file.name);
          if (match) {
            return {
              ...item,
              status: match.upload_status === 'success' ? 'success' : 'failed',
              message: match.error_message || (match.upload_status === 'success' ? g.uploadSuccess : g.unableToRead),
              docId: match.document_id
            };
          }
          return item;
        })
      );

      setCurrentStep(3);
      await new Promise((r) => setTimeout(r, 700));
      setCurrentStep(4);
      await new Promise((r) => setTimeout(r, 700));
      setCurrentStep(5);

      const scoreRes = await scoreFromDocuments({
        upload_id: uploadRes.upload_id,
        documents: uploadRes.documents
      });

      setScoreResult(scoreRes);
      // Store for result page + auto-save metadata
      sessionStorage.setItem('creditbridge_doc_score', JSON.stringify(scoreRes));
      sessionStorage.setItem('cb_docs_count', String(validFiles.length));

      setTimeout(() => { router.push('/applicant/result'); }, 800);

    } catch (err: any) {
      setGlobalError(err.message || g.unableToRead);
    } finally {
      setIsSubmitting(false);
    }
  };

  // ── Auth Gate UI ─────────────────────────────────────────────────────────

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
        <ApplicantNavbar />
        <main className="flex-1 max-w-md w-full mx-auto px-4 py-12 flex flex-col justify-center space-y-6">

          <div className="text-center space-y-2">
            <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-teal-100 border border-teal-200 mb-2">
              <ShieldCheck className="w-7 h-7 text-teal-600" />
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900">Identify Yourself</h1>
            <p className="text-xs text-slate-500 leading-relaxed">
              Register or log in so we can save your score check history.
              Your PIN keeps your history private.
            </p>
          </div>

          {/* Choose mode */}
          {authMode === 'choose' && (
            <div className="grid grid-cols-2 gap-4">
              <button
                onClick={() => setAuthMode('register')}
                className="flex flex-col items-center justify-center gap-2 p-5 bg-white border-2 border-teal-200 hover:border-teal-500 rounded-2xl transition shadow-sm group"
              >
                <UserPlus className="w-6 h-6 text-teal-600 group-hover:scale-110 transition-transform" />
                <span className="text-sm font-bold text-slate-900">New User</span>
                <span className="text-[11px] text-slate-500 text-center">First time here? Register with phone + PIN</span>
              </button>
              <button
                onClick={() => setAuthMode('login')}
                className="flex flex-col items-center justify-center gap-2 p-5 bg-white border-2 border-slate-200 hover:border-teal-400 rounded-2xl transition shadow-sm group"
              >
                <LogIn className="w-6 h-6 text-slate-600 group-hover:text-teal-600 group-hover:scale-110 transition-transform" />
                <span className="text-sm font-bold text-slate-900">Returning User</span>
                <span className="text-[11px] text-slate-500 text-center">Already registered? Log in with phone + PIN</span>
              </button>
            </div>
          )}

          {/* Register form */}
          {authMode === 'register' && (
            <form onSubmit={handleRegister} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-sm">
              <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
                <UserPlus className="w-4 h-4 text-teal-600" /> Create Your Account
              </h2>

              {authError && (
                <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 font-medium flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                  {authError}
                </div>
              )}

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <User className="w-3 h-3" /> Full Name *
                </label>
                <input
                  type="text" required value={regName} onChange={e => setRegName(e.target.value)}
                  placeholder="e.g. Ravi Kumar"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition"
                />
              </div>

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <Phone className="w-3 h-3" /> Phone Number *
                </label>
                <input
                  type="tel" required value={regPhone} onChange={e => setRegPhone(e.target.value)}
                  placeholder="e.g. 9876543210"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
                />
              </div>

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <Mail className="w-3 h-3" /> Email (Optional)
                </label>
                <input
                  type="email" value={regEmail} onChange={e => setRegEmail(e.target.value)}
                  placeholder="e.g. ravi@email.com"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition"
                />
              </div>

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <Lock className="w-3 h-3" /> Create PIN (4–10 digits) *
                </label>
                <input
                  type="password" required minLength={4} maxLength={10} value={regPin} onChange={e => setRegPin(e.target.value)}
                  placeholder="Choose a PIN you'll remember"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
                />
                <p className="text-[10px] text-slate-500">Remember this PIN — you'll use it to view your history later.</p>
              </div>

              <button
                type="submit" disabled={authLoading}
                className="w-full py-3 bg-teal-600 hover:bg-teal-700 disabled:bg-slate-300 text-white font-bold text-sm rounded-xl transition shadow-md flex items-center justify-center gap-2"
              >
                {authLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <UserPlus className="w-4 h-4" />}
                {authLoading ? 'Registering...' : 'Register & Continue'}
              </button>

              <button type="button" onClick={() => { setAuthMode('choose'); setAuthError(null); }} className="w-full text-xs text-slate-500 hover:text-teal-600 transition text-center">
                ← Back
              </button>
            </form>
          )}

          {/* Login form */}
          {authMode === 'login' && (
            <form onSubmit={handleLogin} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4 shadow-sm">
              <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
                <LogIn className="w-4 h-4 text-teal-600" /> Log In
              </h2>

              {authError && (
                <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 font-medium flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                  {authError}
                </div>
              )}

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <Phone className="w-3 h-3" /> Phone Number
                </label>
                <input
                  type="tel" required value={loginPhone} onChange={e => setLoginPhone(e.target.value)}
                  placeholder="Your registered phone number"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
                />
              </div>

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-600 uppercase tracking-wider flex items-center gap-1">
                  <Lock className="w-3 h-3" /> PIN
                </label>
                <input
                  type="password" required value={loginPin} onChange={e => setLoginPin(e.target.value)}
                  placeholder="Your PIN"
                  className="w-full px-3 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-500 transition font-mono"
                />
              </div>

              <div className="space-y-2 pt-1">
                <button
                  type="button"
                  onClick={(e) => handleLogin(e, false)}
                  disabled={authLoading}
                  className="w-full py-3 bg-teal-600 hover:bg-teal-700 disabled:bg-slate-300 text-white font-bold text-sm rounded-xl transition shadow-md flex items-center justify-center gap-2"
                >
                  {authLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <LogIn className="w-4 h-4" />}
                  {authLoading ? 'Logging in...' : 'Log In & Upload Documents'}
                </button>
                <button
                  type="button"
                  onClick={(e) => handleLogin(e, true)}
                  disabled={authLoading}
                  className="w-full py-2.5 bg-white border border-teal-300 text-teal-700 hover:bg-teal-50 disabled:bg-slate-100 font-bold text-xs rounded-xl transition flex items-center justify-center gap-2 shadow-sm"
                >
                  <History className="w-3.5 h-3.5 text-teal-600" />
                  Log In &amp; View Past Score History
                </button>
              </div>

              <button type="button" onClick={() => { setAuthMode('choose'); setAuthError(null); }} className="w-full text-xs text-slate-500 hover:text-teal-600 transition text-center pt-1">
                ← Back
              </button>
            </form>
          )}

          <div className="flex items-center gap-2 p-3 bg-amber-50 border border-amber-200 rounded-xl text-[11px] text-amber-800">
            <Clock className="w-4 h-4 shrink-0 text-amber-600" />
            After your score is calculated, it will be saved to your history automatically.
          </div>
        </main>
      </div>
    );
  }

  // ── Upload UI (after auth) ────────────────────────────────────────────────

  const userName = typeof window !== 'undefined' ? sessionStorage.getItem('cb_user_name') : null;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 py-10 space-y-10">

        {/* Welcome strip */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3.5 bg-teal-50 border border-teal-200 rounded-2xl text-xs">
          <div className="flex items-center gap-2 text-teal-800 font-semibold">
            <CheckCircle2 className="w-4 h-4 text-teal-600 shrink-0" />
            <span>Logged in as <span className="font-extrabold">{userName}</span></span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href="/applicant/history"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-white hover:bg-teal-100/50 text-teal-800 border border-teal-300 rounded-xl font-bold shadow-sm transition"
            >
              <History className="w-3.5 h-3.5 text-teal-600" />
              <span>View Past Score History</span>
            </Link>
            <button
              onClick={() => {
                sessionStorage.removeItem('cb_user_phone');
                sessionStorage.removeItem('cb_user_pin');
                sessionStorage.removeItem('cb_user_name');
                setIsAuthenticated(false);
                setAuthMode('choose');
              }}
              className="text-slate-500 hover:text-rose-600 transition font-semibold"
            >
              Log out
            </button>
          </div>
        </div>

        {/* Page Header */}
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
            <UploadCloud className="w-4 h-4 text-teal-600" />
            <span>{g.badge}</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">{g.title}</h1>
          <p className="text-sm text-slate-600 leading-relaxed">{g.subtitle}</p>
        </div>

        {/* Processing State Indicator */}
        {isSubmitting && (
          <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-4 shadow-md max-w-2xl mx-auto">
            <h3 className="text-sm font-extrabold text-slate-900 flex items-center space-x-2">
              <RefreshCw className="w-4 h-4 animate-spin text-teal-600" />
              <span>Processing Document Pipeline...</span>
            </h3>
            <div className="space-y-2.5">
              {stepsList.map((stepTitle, idx) => {
                const stepNum = idx + 1;
                const isDone = currentStep > stepNum;
                const isCurrent = currentStep === stepNum;
                return (
                  <div key={idx} className={`flex items-center justify-between p-3 rounded-xl border text-xs font-semibold transition ${isDone ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : isCurrent ? 'bg-teal-50 border-teal-300 text-teal-900 shadow-sm' : 'bg-slate-50 border-slate-200 text-slate-400 opacity-60'}`}>
                    <div className="flex items-center space-x-2.5">
                      {isDone ? <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" /> : isCurrent ? <RefreshCw className="w-4 h-4 animate-spin text-teal-600 shrink-0" /> : <div className="w-4 h-4 rounded-full border-2 border-slate-300 shrink-0" />}
                      <span>{stepTitle}</span>
                    </div>
                    {isDone && <span className="text-[10px] uppercase tracking-wider font-extrabold text-emerald-700">Completed ✓</span>}
                    {isCurrent && <span className="text-[10px] uppercase tracking-wider font-extrabold text-teal-700 animate-pulse">In Progress...</span>}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Drag & Drop Upload Zone */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm">
          <div
            onDragOver={handleDragOver} onDragLeave={handleDragLeave} onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition flex flex-col items-center justify-center space-y-3 ${isDragging ? 'border-teal-500 bg-teal-50/60 scale-[1.01]' : 'border-slate-300 hover:border-teal-500 bg-slate-50/50 hover:bg-teal-50/30'}`}
          >
            <input type="file" ref={fileInputRef} onChange={(e) => e.target.files && handleFilesAdded(e.target.files)} multiple accept=".pdf,application/pdf" className="hidden" />
            <div className="p-3 bg-teal-100 border border-teal-200 text-teal-700 rounded-2xl">
              <UploadCloud className="w-8 h-8 stroke-[2]" />
            </div>
            <div className="space-y-1">
              <p className="text-xs sm:text-sm font-bold text-slate-900">{g.dragDropText}</p>
              <p className="text-xs text-slate-500 font-medium">{g.supportedTypesNotice}</p>
            </div>
          </div>

          {globalError && (
            <div className="p-4 bg-rose-50 border border-rose-200 rounded-2xl flex items-center space-x-3 text-xs text-rose-800 font-semibold">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
              <span>{globalError}</span>
            </div>
          )}

          {files.length > 0 && (
            <div className="space-y-3 pt-2">
              <div className="flex items-center justify-between text-xs font-bold text-slate-700 uppercase tracking-wider">
                <span>Selected Documents ({files.length}/5)</span>
                <button onClick={() => setFiles([])} className="text-xs text-rose-600 hover:underline font-normal">Clear All</button>
              </div>
              <div className="space-y-2">
                {files.map((item) => (
                  <div key={item.id} className="p-3.5 bg-slate-50 border border-slate-200 rounded-xl space-y-2 text-xs">
                    <div className="flex items-center justify-between space-x-4">
                      <div className="flex items-center space-x-3 truncate">
                        <FileText className="w-5 h-5 text-teal-600 shrink-0" />
                        <div className="truncate">
                          <span className="font-bold text-slate-900 truncate block">{item.file.name}</span>
                          <span className="text-[10px] text-slate-500">{(item.file.size / (1024 * 1024)).toFixed(2)} MB &bull; {item.file.type || 'PDF'}</span>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3 shrink-0">
                        {item.status === 'success' && (
                          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-[10px] font-bold">
                            <CheckCircle2 className="w-3 h-3 text-emerald-600" /><span>{g.uploadSuccess}</span>
                          </span>
                        )}
                        {item.status === 'failed' && (
                          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200 text-[10px] font-bold">
                            <AlertCircle className="w-3 h-3 text-rose-600" /><span>{item.message || g.invalidPdf}</span>
                          </span>
                        )}
                        <button onClick={() => removeFile(item.id)} className="p-1 text-slate-400 hover:text-rose-600 transition" title="Remove File">
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <button
                onClick={handleFullPipelineExecution}
                disabled={isSubmitting || files.every((f) => f.status === 'failed')}
                className="w-full py-3.5 bg-teal-600 hover:bg-teal-700 disabled:bg-slate-300 text-white font-bold text-xs sm:text-sm rounded-xl transition shadow-md shadow-teal-600/20 flex items-center justify-center space-x-2 mt-4"
              >
                {isSubmitting ? (
                  <><RefreshCw className="w-4 h-4 animate-spin text-white" /><span>Processing Document Pipeline...</span></>
                ) : (
                  <><ShieldCheck className="w-4 h-4" /><span>Validate &amp; Calculate CreditBridge Score</span></>
                )}
              </button>
            </div>
          )}

          {scoreResult && scoreResult.status === 'insufficient_information' && (
            <div className="p-5 bg-amber-50 border border-amber-300 rounded-2xl space-y-2 text-xs text-amber-900 font-medium">
              <div className="flex items-center space-x-2 font-extrabold text-sm text-amber-800">
                <AlertCircle className="w-5 h-5 text-amber-700 shrink-0" />
                <span>Insufficient Information</span>
              </div>
              <p>{scoreResult.message}</p>
            </div>
          )}
        </div>

        {/* Disclaimer */}
        <div className="p-6 bg-amber-50/90 border border-amber-200 rounded-3xl space-y-3 shadow-sm">
          <div className="flex items-center space-x-2 text-amber-900 font-extrabold text-sm">
            <Info className="w-5 h-5 shrink-0 text-amber-700" />
            <span>{t.disclaimer.title}</span>
          </div>
          <p className="text-xs leading-relaxed text-slate-700 font-medium">{t.disclaimer.mainText}</p>
          <p className="text-xs leading-relaxed text-slate-600 pt-2 border-t border-amber-200/80">{t.disclaimer.noticeText}</p>
        </div>

      </main>
    </div>
  );
}


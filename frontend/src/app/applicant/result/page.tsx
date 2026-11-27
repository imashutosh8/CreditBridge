'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { ShieldCheck, TrendingUp, CheckCircle2, AlertCircle, ArrowLeft, Info, FileText, Sparkles, HelpCircle, Download, Clock } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';
import { downloadCreditReportPDF, saveScoreCheck } from '@/lib/api';
import { translatePositiveFactors, translateImprovementTips } from '@/lib/shapTranslator';

export default function ApplicantScoreResultPage() {
  const { t, language } = useLanguage();
  const r = t.resultPage;
  const router = useRouter();

  const [scoreData, setScoreData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle');

  useEffect(() => {
    const cached = sessionStorage.getItem('creditbridge_doc_score');
    if (cached) {
      try {
        const parsed = JSON.parse(cached);
        setScoreData(parsed);

        // Auto-save score check if user is logged in
        const phone = sessionStorage.getItem('cb_user_phone');
        const pin = sessionStorage.getItem('cb_user_pin');
        const docsCount = parseInt(sessionStorage.getItem('cb_docs_count') || '0', 10);
        if (phone && pin && parsed?.creditbridge_score) {
          setSaveStatus('saving');
          saveScoreCheck({
            phone,
            pin,
            creditbridge_score: parsed.creditbridge_score,
            risk_category: parsed.risk_category || 'Unknown',
            repayment_probability: parsed.repayment_probability || 0,
            documents_count: docsCount,
            applicant_id: parsed.applicant_id
          }).then(() => setSaveStatus('saved')).catch(() => setSaveStatus('error'));
        }
      } catch (err) {
        console.error('Failed to parse score session cache:', err);
      }
    }
    setLoading(false);
  }, []);


  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center font-sans">
        <div className="text-center space-y-3">
          <div className="w-8 h-8 border-4 border-teal-600 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs font-bold text-slate-600">Loading your score result...</p>
        </div>
      </div>
    );
  }

  // Fallback if no upload result cached
  if (!scoreData || scoreData.status === 'insufficient_information') {
    return (
      <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
        <ApplicantNavbar />
        <main className="flex-1 max-w-2xl w-full mx-auto px-4 py-12 flex flex-col justify-center items-center text-center space-y-6">
          <div className="p-4 bg-amber-50 border border-amber-300 rounded-3xl text-amber-800 space-y-3 shadow-sm w-full">
            <AlertCircle className="w-8 h-8 text-amber-700 mx-auto" />
            <h2 className="text-lg font-extrabold text-amber-900">
              {scoreData?.message || "No Document Score Found"}
            </h2>
            <p className="text-xs text-slate-700 leading-relaxed">
              We need more financial information to calculate a reliable prototype score. Please upload utility or mobile bill PDFs.
            </p>
          </div>
          <button
            onClick={() => router.push('/applicant/upload')}
            className="inline-flex items-center space-x-2 px-5 py-2.5 bg-teal-600 hover:bg-teal-700 text-white text-xs font-bold rounded-xl transition shadow-md"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>{r.backToUpload}</span>
          </button>
        </main>
      </div>
    );
  }

  const score = scoreData.creditbridge_score || 720;
  const probPct = scoreData.repayment_probability ? (scoreData.repayment_probability * 100).toFixed(1) : '85.0';
  const riskCat = scoreData.risk_category || 'Low Risk';

  const positiveDrivers = translatePositiveFactors(scoreData.explanation?.top_positive_factors, language);
  const improvementTips = translateImprovementTips(scoreData.explanation?.top_negative_factors, language);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 py-10 space-y-8">

        {/* Save Status Toast */}
        {saveStatus === 'saved' && (
          <div className="flex items-center gap-2 p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-xs text-emerald-800 font-semibold max-w-2xl mx-auto">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            Score saved to your history!
            <button onClick={() => router.push('/applicant/history')} className="ml-auto text-teal-600 hover:underline font-bold flex items-center gap-1">
              <Clock className="w-3 h-3" /> View History
            </button>
          </div>
        )}
        {saveStatus === 'saving' && (
          <div className="flex items-center gap-2 p-3 bg-teal-50 border border-teal-200 rounded-xl text-xs text-teal-800 font-medium max-w-2xl mx-auto">
            <div className="w-3.5 h-3.5 border-2 border-teal-500 border-t-transparent rounded-full animate-spin shrink-0" />
            Saving your score to history...
          </div>
        )}

        <div className="text-center space-y-2 max-w-2xl mx-auto">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-bold">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            <span>Document-Derived Credit Evaluation</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-black text-slate-900 tracking-tight">
            {r.title}
          </h1>

          <p className="text-xs sm:text-sm text-slate-600">
            {r.subtitle}
          </p>
        </div>

        {/* Score Gauge Card */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm relative overflow-hidden">
          
          <div className="flex flex-col sm:flex-row items-center justify-between gap-6 pb-6 border-b border-slate-100">
            
            {/* Score Number Gauge */}
            <div className="space-y-1 text-center sm:text-left">
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block">
                {r.yourScore}
              </span>
              <div className="flex items-baseline space-x-2">
                <span className="text-5xl sm:text-6xl font-black text-slate-900 tracking-tight">
                  {score}
                </span>
                <span className="text-sm font-semibold text-slate-400">/ 900</span>
              </div>
              <span className="text-[11px] text-slate-500 font-medium block">
                {r.scaleNotice}
              </span>
            </div>

            {/* Risk Tier Badge & Repayment Probability */}
            <div className="space-y-3 text-center sm:text-right">
              <div>
                <span className={`inline-flex items-center space-x-1.5 px-4 py-1.5 rounded-full text-xs font-extrabold border ${
                  riskCat.toLowerCase().includes('low')
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                    : riskCat.toLowerCase().includes('medium')
                    ? 'bg-amber-50 text-amber-800 border-amber-300'
                    : 'bg-rose-50 text-rose-800 border-rose-300'
                }`}>
                  <TrendingUp className="w-3.5 h-3.5" />
                  <span>{riskCat}</span>
                </span>
              </div>

              <div className="bg-slate-50 p-3 rounded-2xl border border-slate-200 text-xs">
                <span className="text-slate-500 block text-[10px] uppercase font-bold tracking-wider">{r.repaymentProb}</span>
                <span className="text-base font-black text-slate-900">{probPct}%</span>
              </div>
            </div>

          </div>

          {/* Document Summary Row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl space-y-1">
              <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block flex items-center space-x-1">
                <FileText className="w-3.5 h-3.5 text-teal-600" />
                <span>{r.docsAnalyzed}</span>
              </span>
              <span className="text-sm font-extrabold text-slate-900 block">
                Verified PDF Bills & Statements
              </span>
            </div>

            <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl space-y-1">
              <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block flex items-center space-x-1">
                <Sparkles className="w-3.5 h-3.5 text-teal-600" />
                <span>{r.summaryTitle}</span>
              </span>
              <p className="text-xs text-slate-700 font-medium leading-snug">
                {r.summaryText}
              </p>
            </div>
          </div>

        </div>

        {/* Positive Drivers & Actionable Improvement Tips Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          
          {/* Positive Factors Card */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-4 shadow-sm">
            <h3 className="text-sm font-extrabold text-slate-900 flex items-center space-x-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <span>{r.helpingTitle}</span>
            </h3>

            <ul className="space-y-3">
              {positiveDrivers.map((driver, idx) => (
                <li key={idx} className="p-3 bg-emerald-50/60 border border-emerald-200 rounded-xl text-xs text-slate-800 font-medium flex items-start space-x-2.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 mt-1.5 shrink-0" />
                  <span className="leading-snug">{driver}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Improvement Tips Card */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-4 shadow-sm">
            <h3 className="text-sm font-extrabold text-slate-900 flex items-center space-x-2">
              <HelpCircle className="w-4 h-4 text-amber-600" />
              <span>{r.improvingTitle}</span>
            </h3>

            <ul className="space-y-3">
              {improvementTips.map((tip, idx) => (
                <li key={idx} className="p-3 bg-amber-50/60 border border-amber-200 rounded-xl text-xs text-slate-800 font-medium flex items-start space-x-2.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-600 mt-1.5 shrink-0" />
                  <span className="leading-snug">{tip}</span>
                </li>
              ))}
            </ul>
          </div>

        </div>

        {/* Action Buttons: Download PDF Report & Back to Upload */}
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-2">
          <button
            onClick={async () => {
              try {
                const blob = await downloadCreditReportPDF({
                  lang: language,
                  applicant_id: scoreData?.applicant_id || "APP_REF_894123",
                  creditbridge_score: score,
                  repayment_probability: scoreData?.repayment_probability || 0.85,
                  risk_category: riskCat
                });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `CreditBridge_Report_${language}.pdf`;
                document.body.appendChild(a);
                a.click();
                a.remove();
              } catch (err: any) {
                alert('PDF Download Error: ' + err.message);
              }
            }}
            className="w-full sm:w-auto inline-flex items-center justify-center space-x-2 px-6 py-3 bg-teal-600 hover:bg-teal-700 text-white text-xs font-bold rounded-xl transition shadow-md shadow-teal-600/20"
          >
            <Download className="w-4 h-4" />
            <span>{language === 'hi' ? 'क्रेडिटब्रिज रिपोर्ट डाउनलोड करें' : 'Download CreditBridge Report'}</span>
          </button>

          <button
            onClick={() => router.push('/applicant/upload')}
            className="w-full sm:w-auto inline-flex items-center justify-center space-x-2 px-6 py-3 bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold rounded-xl transition shadow-md"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>{r.backToUpload}</span>
          </button>
        </div>

        {/* Mandatory Academic Disclaimer Banner */}
        <div className="p-6 bg-amber-50/90 border border-amber-200 rounded-3xl space-y-3 shadow-sm">
          <div className="flex items-center space-x-2 text-amber-900 font-extrabold text-sm">
            <Info className="w-5 h-5 shrink-0 text-amber-700" />
            <span>{t.disclaimer.title}</span>
          </div>

          <p className="text-xs leading-relaxed text-slate-700 font-medium">
            {r.disclaimerText}
          </p>

          <p className="text-xs leading-relaxed text-slate-600 pt-2 border-t border-amber-200/80">
            {t.disclaimer.noticeText}
          </p>
        </div>

      </main>
    </div>
  );
}

'use client';

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { ArrowLeft, CheckCircle2, TrendingUp, Lightbulb, Info, RefreshCw, AlertCircle, ShieldCheck } from 'lucide-react';
import Link from 'next/link';
import { fetchApplicantById, scoreApplicant, Applicant, SHAPExplanation } from '@/lib/api';
import { useLanguage } from '@/context/LanguageContext';

export default function BorrowerScoreView() {
  const params = useParams();
  const applicantId = params.id as string;

  const { t, language } = useLanguage();

  const [loading, setLoading] = useState<boolean>(true);
  const [applicant, setApplicant] = useState<Applicant | null>(null);
  const [explanation, setExplanation] = useState<SHAPExplanation | null>(null);
  const [scoreData, setScoreData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadBorrowerData() {
      setLoading(true);
      setError(null);
      try {
        const app = await fetchApplicantById(applicantId);
        setApplicant(app);

        // Fetch score + SHAP explanation
        try {
          const scored = await scoreApplicant(app);
          setScoreData(scored);
          setExplanation(scored.explanation);
        } catch (scoreErr) {
          console.warn('Scoring endpoint fallback:', scoreErr);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load borrower profile');
      } finally {
        setLoading(false);
      }
    }

    if (applicantId) loadBorrowerData();
  }, [applicantId]);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
        <ApplicantNavbar />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center space-y-3">
            <RefreshCw className="w-8 h-8 animate-spin mx-auto text-teal-600" />
            <p className="text-xs text-slate-600 font-medium">{t.scorePage.loadingText}</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !applicant) {
    return (
      <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
        <ApplicantNavbar />
        <div className="flex-1 max-w-2xl mx-auto px-6 py-12">
          <div className="p-6 bg-red-50 border border-red-200 rounded-2xl space-y-3 shadow-sm">
            <div className="flex items-center space-x-2 text-red-800 font-bold">
              <AlertCircle className="w-5 h-5 text-red-600" />
              <span>{t.scorePage.errorTitle}</span>
            </div>
            <p className="text-xs text-slate-700">
              {t.scorePage.errorDesc} <span className="font-mono text-teal-700 font-bold">{applicantId}</span>
            </p>
            <Link href="/applicant" className="inline-block text-xs text-teal-700 font-bold hover:underline pt-2">
              &larr; {t.scorePage.backToLookup}
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const score = scoreData?.creditbridge_score || applicant.creditbridge_score || 740;
  const rawRisk = scoreData?.risk_category || applicant.risk_category || 'Low Risk';
  const repaymentProb = scoreData?.repayment_probability || 0.78;
  const probPct = Math.round(repaymentProb * 100);

  // WCAG compliant risk badges with explicit text labels
  let riskBadgeStyle = 'bg-emerald-50 text-emerald-800 border-emerald-300';
  let riskLabelText = t.scorePage.riskLow;

  if (rawRisk === 'Medium Risk') {
    riskBadgeStyle = 'bg-amber-50 text-amber-800 border-amber-300';
    riskLabelText = t.scorePage.riskMedium;
  } else if (rawRisk === 'High Risk') {
    riskBadgeStyle = 'bg-rose-50 text-rose-800 border-rose-300';
    riskLabelText = t.scorePage.riskHigh;
  }

  // Format positive drivers for borrowers in friendly language
  const rawPositive = explanation?.top_positive_factors || [
    'Consistent utility payments',
    'Stable transaction activity',
    'Consistent business income'
  ];

  const positiveHabits = rawPositive.map((p) => {
    if (p.toLowerCase().includes('repayment')) return t.positiveHabits.repayment;
    if (p.toLowerCase().includes('recharge')) return t.positiveHabits.recharge;
    if (p.toLowerCase().includes('utility')) return t.positiveHabits.utility;
    if (p.toLowerCase().includes('transaction') || p.toLowerCase().includes('wallet')) return t.positiveHabits.wallet;
    if (p.toLowerCase().includes('business')) return t.positiveHabits.business;
    return p.replace(/\(\+.*?\)/g, '').trim();
  });

  // Actionable tips for score improvement
  const rawNegative = explanation?.top_negative_factors || [
    'Improve payment consistency',
    'Maintain stable financial activity',
    'Reduce income volatility'
  ];

  const improvementTips = rawNegative.map((n) => {
    if (n.toLowerCase().includes('inventory')) return t.improvementTips.inventory;
    if (n.toLowerCase().includes('activity') || n.toLowerCase().includes('wallet')) return t.improvementTips.wallet;
    if (n.toLowerCase().includes('recharge')) return t.improvementTips.recharge;
    if (n.toLowerCase().includes('income')) return t.improvementTips.income;
    return n.replace(/\(-.*?\)/g, '').trim();
  });

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 py-8 space-y-8">
        
        {/* Back Link */}
        <Link href="/applicant" className="inline-flex items-center space-x-2 text-xs font-semibold text-slate-600 hover:text-teal-700 transition">
          <ArrowLeft className="w-4 h-4" />
          <span>{t.scorePage.backToLookup}</span>
        </Link>

        {/* Hero Score Banner */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm relative overflow-hidden">
          
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-6">
            <div>
              <span className="text-xs font-mono font-bold text-teal-800 px-3 py-1 bg-teal-50 border border-teal-200 rounded-full">
                {t.scorePage.idLabel}: {applicant.applicant_id}
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-2">
                {t.scorePage.yourScore}
              </h1>
            </div>

            <div className="flex items-center space-x-3">
              <span className={`px-3.5 py-1.5 rounded-full border text-xs font-bold ${riskBadgeStyle}`}>
                {riskLabelText}
              </span>
            </div>
          </div>

          {/* Big Score Display */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
            
            {/* Left: Score Number */}
            <div className="flex items-center space-x-6 p-5 bg-slate-50/80 rounded-2xl border border-slate-200">
              <div className="space-y-1">
                <span className="text-[11px] uppercase font-bold text-slate-500 tracking-wider block">
                  {t.scorePage.yourScore}
                </span>
                <div className="text-5xl font-extrabold text-teal-700 tracking-tight">
                  {score}
                </div>
                <span className="text-[11px] text-slate-500 font-medium block">{t.scorePage.scaleNotice}</span>
              </div>
            </div>

            {/* Right: Repayment Likelihood */}
            <div className="p-5 bg-slate-50/80 rounded-2xl border border-slate-200 space-y-2">
              <div className="flex justify-between text-xs font-bold">
                <span className="text-slate-700">{t.scorePage.repaymentProb}</span>
                <span className="text-teal-700 font-extrabold">{probPct}%</span>
              </div>
              <div className="w-full bg-slate-200 h-3 rounded-full overflow-hidden border border-slate-300">
                <div className="bg-teal-600 h-full rounded-full transition-all duration-1000" style={{ width: `${probPct}%` }} />
              </div>
              <span className="text-[11px] text-slate-600 block pt-1 leading-snug">
                {t.scorePage.repaymentDesc}
              </span>
            </div>

          </div>

        </div>

        {/* Section 1: What's Helping Your Score */}
        <div className="bg-white border border-emerald-200 rounded-3xl p-6 sm:p-8 space-y-4 shadow-sm">
          <div className="flex items-center space-x-3">
            <div className="p-2.5 bg-emerald-100 border border-emerald-300 rounded-xl text-emerald-800">
              <CheckCircle2 className="w-5 h-5 stroke-[2.5]" />
            </div>
            <div>
              <h2 className="text-base sm:text-lg font-extrabold text-slate-900">
                {t.scorePage.helpingTitle}
              </h2>
              <p className="text-xs text-slate-600">
                {t.scorePage.helpingDesc}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5 pt-2">
            {positiveHabits.map((habit, idx) => (
              <div key={idx} className="p-4 rounded-2xl bg-emerald-50/60 border border-emerald-200 flex items-start space-x-3">
                <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                <span className="text-xs font-bold text-emerald-950 leading-snug">{habit}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Section 2: What Could Improve Your Score */}
        <div className="bg-white border border-amber-200 rounded-3xl p-6 sm:p-8 space-y-4 shadow-sm">
          <div className="flex items-center space-x-3">
            <div className="p-2.5 bg-amber-100 border border-amber-300 rounded-xl text-amber-900">
              <Lightbulb className="w-5 h-5 stroke-[2.5]" />
            </div>
            <div>
              <h2 className="text-base sm:text-lg font-extrabold text-slate-900">
                {t.scorePage.improvingTitle}
              </h2>
              <p className="text-xs text-slate-600">
                {t.scorePage.improvingDesc}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5 pt-2">
            {improvementTips.map((tip, idx) => (
              <div key={idx} className="p-4 rounded-2xl bg-amber-50/60 border border-amber-200 flex items-start space-x-3">
                <TrendingUp className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
                <span className="text-xs font-bold text-amber-950 leading-snug">{tip}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Mandatory Academic Disclaimer Banner */}
        <div className="p-6 bg-amber-50/90 border border-amber-200 rounded-3xl space-y-3 shadow-sm">
          <div className="flex items-center space-x-2 text-amber-900 font-extrabold text-sm">
            <Info className="w-5 h-5 shrink-0 text-amber-700" />
            <span>{t.disclaimer.title}</span>
          </div>

          <p className="text-xs leading-relaxed text-slate-700 font-medium">
            {t.disclaimer.mainText}
          </p>

          <p className="text-xs leading-relaxed text-slate-600 pt-2 border-t border-amber-200/80">
            {t.disclaimer.noticeText}
          </p>
        </div>

      </main>
    </div>
  );
}

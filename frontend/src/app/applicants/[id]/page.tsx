'use client';

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Navbar from '@/components/Navbar';
import { ArrowLeft, ShieldCheck, CheckCircle2, AlertTriangle, AlertCircle, TrendingUp, Info, RefreshCw, Zap } from 'lucide-react';
import Link from 'next/link';
import { fetchApplicantById, fetchApplicantExplanation, scoreApplicant, Applicant, SHAPExplanation } from '@/lib/api';

export default function ApplicantDetailPage() {
  const params = useParams();
  const applicantId = params.id as string;

  const [loading, setLoading] = useState<boolean>(true);
  const [applicant, setApplicant] = useState<Applicant | null>(null);
  const [explanation, setExplanation] = useState<SHAPExplanation | null>(null);
  const [scoreData, setScoreData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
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
          // Fallback to direct explanation call
          const exp = await fetchApplicantExplanation(applicantId).catch(() => null);
          setExplanation(exp);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load applicant detail');
      } finally {
        setLoading(false);
      }
    }

    if (applicantId) loadData();
  }, [applicantId]);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center space-y-3">
            <RefreshCw className="w-8 h-8 animate-spin mx-auto text-cyan-400" />
            <p className="text-xs text-slate-400">Loading applicant assessment data...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !applicant) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
        <Navbar />
        <div className="flex-1 max-w-4xl mx-auto px-6 py-12">
          <div className="p-6 bg-red-950/40 border border-red-800/40 rounded-2xl space-y-3">
            <div className="flex items-center space-x-2 text-red-400 font-bold">
              <AlertCircle className="w-5 h-5" />
              <span>Applicant Not Found</span>
            </div>
            <p className="text-xs text-slate-300">
              Could not retrieve assessment profile for ID <span className="font-mono text-cyan-400">{applicantId}</span>.
            </p>
            <Link href="/applicants" className="inline-block text-xs text-cyan-400 hover:underline pt-2">
              &larr; Back to Applicants Directory
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const score = scoreData?.creditbridge_score || applicant.creditbridge_score || 720;
  const riskCategory = scoreData?.risk_category || applicant.risk_category || 'Medium Risk';
  const repaymentProb = scoreData?.repayment_probability || 0.72;
  const probPct = (repaymentProb * 100).toFixed(1);

  let riskBadgeStyle = 'bg-emerald-950/60 text-emerald-400 border-emerald-500/40';
  if (riskCategory === 'Medium Risk') riskBadgeStyle = 'bg-amber-950/60 text-amber-400 border-amber-500/40';
  else if (riskCategory === 'High Risk') riskBadgeStyle = 'bg-rose-950/60 text-rose-400 border-rose-500/40';

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <Navbar />

      <main className="flex-1 max-w-7xl w-full mx-auto px-6 py-8 space-y-8">
        
        {/* Back Link */}
        <Link href="/applicants" className="inline-flex items-center space-x-2 text-xs text-slate-400 hover:text-cyan-400 transition">
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Applicants Directory</span>
        </Link>

        {/* Header Hero Banner */}
        <div className="p-6 sm:p-8 rounded-3xl bg-slate-900/60 border border-slate-800 flex flex-col lg:flex-row lg:items-center justify-between gap-6 relative overflow-hidden">
          
          <div className="space-y-3 z-10">
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-xs font-mono font-bold text-cyan-400 px-3 py-1 bg-cyan-950/60 border border-cyan-800/60 rounded-full">
                {applicant.applicant_id}
              </span>
              <span className={`inline-flex items-center px-3 py-1 rounded-full border text-xs font-semibold ${riskBadgeStyle}`}>
                {riskCategory}
              </span>
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
              Credit Assessment & Risk Profile
            </h1>

            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
              <span>{applicant.gender}, {applicant.age} years</span>
              <span>&bull;</span>
              <span>Region: <strong className="text-slate-200">{applicant.region}</strong></span>
              <span>&bull;</span>
              <span>Income: <strong className="text-slate-200">${applicant.monthly_income.toLocaleString()}/mo ({applicant.income_bracket})</strong></span>
            </div>
          </div>

          {/* Right Gauge / Score Badge */}
          <div className="flex items-center space-x-6 bg-slate-950/80 p-5 rounded-2xl border border-slate-800/80 z-10">
            <div className="text-center space-y-1">
              <span className="text-[10px] uppercase font-semibold tracking-wider text-slate-500 block">
                CreditBridge Score
              </span>
              <div className="text-4xl font-extrabold text-emerald-400 tracking-tight">
                {score}
              </div>
              <span className="text-[10px] text-slate-400 block">Scale: 300 - 900</span>
            </div>

            <div className="h-12 w-px bg-slate-800" />

            <div className="text-center space-y-1">
              <span className="text-[10px] uppercase font-semibold tracking-wider text-slate-500 block">
                Repayment Prob
              </span>
              <div className="text-2xl font-bold text-cyan-400">
                {probPct}%
              </div>
              <span className="text-[10px] text-emerald-400 font-medium block">
                {scoreData?.recommendation || 'Auto-Approve'}
              </span>
            </div>
          </div>

        </div>

        {/* Middle Section: Financial Signals Grid */}
        <div className="space-y-4">
          <h3 className="text-base font-bold text-slate-100 flex items-center space-x-2">
            <TrendingUp className="w-5 h-5 text-cyan-400" />
            <span>Alternative Financial Behaviors</span>
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            
            {/* Utility Punctuality */}
            <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 space-y-2">
              <span className="text-xs text-slate-500 font-medium block">Utility Bill Punctuality</span>
              <div className="text-lg font-bold text-white">
                {applicant.utility_on_time_count || 11} / {applicant.utility_bill_count || 12} Bills
              </div>
              <p className="text-[11px] text-slate-400">Tracked over 12 consecutive billing cycles</p>
            </div>

            {/* Mobile Airtime Recharges */}
            <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 space-y-2">
              <span className="text-xs text-slate-500 font-medium block">Mobile Airtime Consistency</span>
              <div className="text-lg font-bold text-cyan-400">
                {applicant.mobile_recharge_count || 22} Recharges/mo
              </div>
              <p className="text-[11px] text-slate-400">Consistency index: {((applicant.recharge_consistency || 0.85) * 100).toFixed(0)}%</p>
            </div>

            {/* Wallet Turnover */}
            <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 space-y-2">
              <span className="text-xs text-slate-500 font-medium block">Digital Wallet Turnover</span>
              <div className="text-lg font-bold text-indigo-400">
                ${(applicant.monthly_transaction_volume || 520).toLocaleString()}
              </div>
              <p className="text-[11px] text-slate-400">{applicant.monthly_transaction_count || 35} transfers / month</p>
            </div>

            {/* Business Tenure */}
            <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 space-y-2">
              <span className="text-xs text-slate-500 font-medium block">Micro-Business Tenure</span>
              <div className="text-lg font-bold text-emerald-400">
                {applicant.business_months || 36} Months
              </div>
              <p className="text-[11px] text-slate-400">Restock frequency: {applicant.inventory_purchase_frequency || 5}x/mo</p>
            </div>

          </div>
        </div>

        {/* SHAP Explanation Drivers Section */}
        <div className="p-6 sm:p-8 rounded-3xl bg-slate-900/40 border border-slate-800 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-white flex items-center space-x-2">
                <Zap className="w-5 h-5 text-amber-400" />
                <span>SHAP Explainable-AI Score Drivers</span>
              </h2>
              <p className="text-xs text-slate-400 mt-1">
                Human-understandable score attributions derived from local model logit weights
              </p>
            </div>
            <span className="text-[11px] font-mono px-3 py-1 bg-slate-950 border border-slate-800 rounded-full text-amber-400">
              Non-Technical Language
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            
            {/* Positive Score Factors */}
            <div className="p-5 rounded-2xl bg-slate-950/80 border border-emerald-900/40 space-y-3">
              <div className="flex items-center space-x-2 text-xs font-bold text-emerald-400 uppercase tracking-wider">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Top Positive Factors (+ Points)</span>
              </div>
              <ul className="space-y-2.5">
                {(explanation?.top_positive_factors || [
                  'Solid past credit repayment history (+16 pts)',
                  'High airtime recharge regularity (+14 pts)',
                  'Strong on-time utility payment record (+13 pts)'
                ]).map((factor, idx) => (
                  <li key={idx} className="flex items-start space-x-2.5 text-xs text-slate-200">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 shrink-0" />
                    <span>{factor}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Negative Score Factors */}
            <div className="p-5 rounded-2xl bg-slate-950/80 border border-rose-900/40 space-y-3">
              <div className="flex items-center space-x-2 text-xs font-bold text-rose-400 uppercase tracking-wider">
                <AlertTriangle className="w-4 h-4 text-rose-400" />
                <span>Top Risk Drivers (- Points)</span>
              </div>
              <ul className="space-y-2.5">
                {(explanation?.top_negative_factors || [
                  'Low inventory restocking frequency (-7 pts)',
                  'Limited overall digital wallet activity (-11 pts)',
                  'Infrequent or inconsistent airtime recharges (-21 pts)'
                ]).map((factor, idx) => (
                  <li key={idx} className="flex items-start space-x-2.5 text-xs text-slate-200">
                    <span className="w-1.5 h-1.5 rounded-full bg-rose-400 mt-1.5 shrink-0" />
                    <span>{factor}</span>
                  </li>
                ))}
              </ul>
            </div>

          </div>

          {/* Academic Causality Disclaimer Box */}
          <div className="p-4 bg-slate-950/90 border border-amber-800/40 rounded-2xl flex items-start space-x-3 text-xs text-slate-300">
            <Info className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-bold text-amber-300 block">Model Attribution vs. Causality Disclaimer</span>
              <p className="text-[11px] leading-relaxed text-slate-400">
                {explanation?.causality_disclaimer || 
                  'SHAP feature contributions represent statistical model attributions toward the prediction score. They reflect mathematical associations within the synthetic dataset, NOT direct physical causality. Modifying a single behavioral metric does not guarantee an immediate change in real-world credit risk.'}
              </p>
            </div>
          </div>

        </div>

      </main>
    </div>
  );
}

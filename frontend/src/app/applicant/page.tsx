'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { Search, ShieldCheck, ArrowRight, Info, ChevronDown, ChevronUp, HelpCircle } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function ApplicantPortalLanding() {
  const router = useRouter();
  const { t } = useLanguage();

  const [applicantIdInput, setApplicantIdInput] = useState<string>('');
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (applicantIdInput.trim()) {
      router.push(`/applicant/${applicantIdInput.trim()}`);
    }
  };

  const sampleApplicants = [
    { id: 'APP_00001', label: t.landing.sampleLow, score: 810, risk: 'Low Risk' },
    { id: 'APP_00042', label: t.landing.sampleMed, score: 680, risk: 'Medium Risk' },
    { id: 'APP_00100', label: t.landing.sampleUnderbanked, score: 740, risk: 'Low Risk' },
  ];

  const toggleFaq = (index: number) => {
    setOpenFaqIndex(openFaqIndex === index ? null : index);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-10 space-y-12">
        
        {/* Hero Welcome Section */}
        <div className="text-center space-y-4 max-w-2xl mx-auto pt-4">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
            <ShieldCheck className="w-4 h-4 text-teal-600" />
            <span>{t.landing.badge}</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight leading-tight">
            {t.landing.title}
          </h1>

          <p className="text-sm sm:text-base text-slate-600 leading-relaxed">
            {t.landing.subtitle}
          </p>
        </div>

        {/* Lookup Card */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-6 max-w-xl mx-auto w-full">
          <form onSubmit={handleSubmit} className="space-y-4">
            <label className="text-xs font-bold text-slate-700 block uppercase tracking-wider">
              {t.landing.formLabel}
            </label>

            <div className="relative">
              <Search className="w-5 h-5 text-slate-400 absolute left-4 top-3.5" />
              <input
                type="text"
                placeholder={t.landing.inputPlaceholder}
                value={applicantIdInput}
                onChange={(e) => setApplicantIdInput(e.target.value)}
                className="w-full pl-12 pr-4 py-3 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-600 focus:bg-white transition font-mono"
                required
              />
            </div>

            <button
              type="submit"
              className="w-full py-3.5 bg-teal-600 hover:bg-teal-700 text-white font-bold text-xs sm:text-sm rounded-xl transition shadow-md shadow-teal-600/20 flex items-center justify-center space-x-2"
            >
              <span>{t.landing.submitBtn}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          {/* Sample Applicant Quick Links */}
          <div className="pt-5 border-t border-slate-100 space-y-3">
            <span className="text-xs font-bold text-slate-700 block">
              {t.landing.sampleTitle}
            </span>
            <p className="text-xs text-slate-500">
              {t.landing.sampleDesc}
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
              {sampleApplicants.map((sample) => (
                <button
                  key={sample.id}
                  onClick={() => router.push(`/applicant/${sample.id}`)}
                  className="p-3.5 bg-slate-50 hover:bg-teal-50/50 border border-slate-200 hover:border-teal-300 rounded-xl text-left transition group"
                >
                  <span className="text-xs font-mono font-bold text-teal-800 block group-hover:text-teal-900">
                    {sample.id}
                  </span>
                  <span className="text-[11px] text-slate-600 block mt-0.5 font-medium">
                    {sample.label}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Academic Prototype Disclaimer Box */}
        <div className="max-w-xl mx-auto w-full p-5 bg-amber-50/80 border border-amber-200 rounded-2xl space-y-2 text-xs text-slate-800">
          <div className="flex items-center space-x-2 text-amber-900 font-bold text-sm">
            <Info className="w-4 h-4 text-amber-700" />
            <span>{t.disclaimer.title}</span>
          </div>
          <p className="text-xs leading-relaxed text-slate-700 font-medium">
            {t.disclaimer.mainText}
          </p>
          <p className="text-[11px] leading-relaxed text-slate-600 pt-1.5 border-t border-amber-200/80">
            {t.disclaimer.noticeText}
          </p>
        </div>

        {/* FAQ Accordion Section */}
        <div className="max-w-3xl mx-auto w-full space-y-6 pt-4">
          <div className="text-center space-y-1">
            <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 flex items-center justify-center space-x-2">
              <HelpCircle className="w-5 h-5 text-teal-600" />
              <span>{t.landing.faqTitle}</span>
            </h2>
            <p className="text-xs text-slate-500">
              {t.landing.faqSubtitle}
            </p>
          </div>

          <div className="space-y-3">
            {t.faqs.map((faq, idx) => {
              const isOpen = openFaqIndex === idx;
              return (
                <div
                  key={idx}
                  className="bg-white border border-slate-200 rounded-2xl overflow-hidden shadow-sm transition"
                >
                  <button
                    onClick={() => toggleFaq(idx)}
                    className="w-full p-4 sm:p-5 text-left flex items-center justify-between space-x-4 focus:outline-none"
                  >
                    <span className="text-sm font-bold text-slate-900">{faq.q}</span>
                    {isOpen ? (
                      <ChevronUp className="w-4 h-4 text-teal-600 shrink-0" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-slate-400 shrink-0" />
                    )}
                  </button>
                  {isOpen && (
                    <div className="px-4 sm:px-5 pb-5 text-xs sm:text-sm text-slate-600 leading-relaxed border-t border-slate-100 pt-3">
                      {faq.a}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

      </main>
    </div>
  );
}

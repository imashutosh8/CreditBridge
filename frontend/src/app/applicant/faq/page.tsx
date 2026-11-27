'use client';

import { useState } from 'react';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { HelpCircle, ChevronDown, ChevronUp, Search, Info, ShieldCheck } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function ApplicantFaqPage() {
  const { t } = useLanguage();
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);
  const [searchQuery, setSearchQuery] = useState<string>('');

  const toggleFaq = (index: number) => {
    setOpenFaqIndex(openFaqIndex === index ? null : index);
  };

  const filteredFaqs = t.faqs.filter((faq) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return faq.q.toLowerCase().includes(q) || faq.a.toLowerCase().includes(q);
  });

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 py-10 space-y-10">
        
        {/* Page Header */}
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
            <HelpCircle className="w-4 h-4 text-teal-600" />
            <span>Comprehensive Help Center</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
            {t.landing.faqTitle}
          </h1>

          <p className="text-sm text-slate-600 leading-relaxed">
            {t.landing.faqSubtitle}
          </p>
        </div>

        {/* Search Bar */}
        <div className="max-w-xl mx-auto w-full relative">
          <Search className="w-5 h-5 text-slate-400 absolute left-4 top-3.5" />
          <input
            type="text"
            placeholder="Search FAQs (e.g. CIBIL, documents, loan guarantee)..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-12 pr-4 py-3 bg-white border border-slate-300 rounded-2xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:border-teal-600 shadow-sm transition"
          />
        </div>

        {/* 14 Accordion Questions */}
        <div className="max-w-3xl mx-auto w-full space-y-3">
          {filteredFaqs.length === 0 ? (
            <div className="p-8 text-center text-xs text-slate-500 bg-white border border-slate-200 rounded-2xl">
              No matching questions found for "{searchQuery}".
            </div>
          ) : (
            filteredFaqs.map((faq, idx) => {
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
                    <span className="text-xs sm:text-sm font-bold text-slate-900 leading-snug">
                      {faq.q}
                    </span>
                    {isOpen ? (
                      <ChevronUp className="w-4 h-4 text-teal-600 shrink-0" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-slate-400 shrink-0" />
                    )}
                  </button>
                  {isOpen && (
                    <div className="px-4 sm:px-5 pb-5 text-xs sm:text-sm text-slate-600 leading-relaxed border-t border-slate-100 pt-3 font-normal">
                      {faq.a}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>

        {/* Mandatory Academic Disclaimer Banner */}
        <div className="max-w-3xl mx-auto w-full p-6 bg-amber-50/90 border border-amber-200 rounded-3xl space-y-3 shadow-sm">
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

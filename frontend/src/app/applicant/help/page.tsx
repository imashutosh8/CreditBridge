'use client';

import ApplicantNavbar from '@/components/ApplicantNavbar';
import { LifeBuoy, Search, BarChart2, Mail, Info, ShieldCheck } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function ApplicantHelpPage() {
  const { t } = useLanguage();
  const h = t.helpPage;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      <ApplicantNavbar />

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 py-10 space-y-10">
        
        {/* Page Header */}
        <div className="text-center space-y-3 max-w-2xl mx-auto">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
            <LifeBuoy className="w-4 h-4 text-teal-600" />
            <span>Applicant Help & Support</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
            {h.title}
          </h1>

          <p className="text-sm text-slate-600 leading-relaxed">
            {h.subtitle}
          </p>
        </div>

        {/* Support Cards Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
          
          {/* Card 1 */}
          <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-3 shadow-sm">
            <div className="p-3 bg-teal-50 border border-teal-200 rounded-2xl text-teal-700 w-fit">
              <Search className="w-6 h-6 stroke-[2.5]" />
            </div>
            <h3 className="text-sm font-bold text-slate-900">{h.card1Title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{h.card1Desc}</p>
          </div>

          {/* Card 2 */}
          <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-3 shadow-sm">
            <div className="p-3 bg-cyan-50 border border-cyan-200 rounded-2xl text-cyan-700 w-fit">
              <BarChart2 className="w-6 h-6 stroke-[2.5]" />
            </div>
            <h3 className="text-sm font-bold text-slate-900">{h.card2Title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{h.card2Desc}</p>
          </div>

          {/* Card 3 */}
          <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-3 shadow-sm">
            <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-2xl text-emerald-700 w-fit">
              <Mail className="w-6 h-6 stroke-[2.5]" />
            </div>
            <h3 className="text-sm font-bold text-slate-900">{h.card3Title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{h.card3Desc}</p>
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

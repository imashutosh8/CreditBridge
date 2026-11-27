'use client';

import Link from 'next/link';
import ApplicantNavbar from '@/components/ApplicantNavbar';
import { ShieldCheck, UploadCloud, Search, HelpCircle, LifeBuoy, CheckCircle2, ArrowRight, Info, Sparkles, FileText } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function Home() {
  const { t, language } = useLanguage();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      {/* Consistent Applicant Navigation Bar */}
      <ApplicantNavbar />

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-12">
        
        {/* Hero Banner Section */}
        <section className="text-center space-y-5 max-w-3xl mx-auto">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
            <Sparkles className="w-4 h-4 text-teal-600" />
            <span>AI-Driven Alternative Credit Scoring</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-extrabold text-slate-900 tracking-tight leading-tight">
            Financial Inclusion via <br />
            <span className="bg-clip-text text-transparent bg-gradient-to-r from-teal-600 to-emerald-600">
              Alternative Bill Intelligence
            </span>
          </h1>

          <p className="text-slate-600 text-sm sm:text-base leading-relaxed max-w-2xl mx-auto">
            CreditBridge helps individuals and micro-entrepreneurs build alternative credit profiles using regular utility, mobile airtime, and internet bill payments.
          </p>

          {/* Action CTAs */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-3">
            <Link
              href="/applicant"
              className="w-full sm:w-auto inline-flex items-center justify-center space-x-2 px-6 py-3.5 bg-teal-600 hover:bg-teal-700 text-white font-bold text-xs sm:text-sm rounded-xl transition shadow-md shadow-teal-600/20"
            >
              <Search className="w-4 h-4" />
              <span>{t.nav.checkScore}</span>
            </Link>

            <Link
              href="/applicant/upload"
              className="w-full sm:w-auto inline-flex items-center justify-center space-x-2 px-6 py-3.5 bg-white hover:bg-slate-100 text-slate-800 border border-slate-300 font-bold text-xs sm:text-sm rounded-xl transition shadow-sm"
            >
              <UploadCloud className="w-4 h-4 text-teal-600" />
              <span>{t.nav.uploadBills}</span>
            </Link>
          </div>
        </section>

        {/* 3 Core Value Pillar Cards */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-3 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-2xl bg-teal-50 border border-teal-200 flex items-center justify-center text-teal-600">
              <FileText className="w-5 h-5" />
            </div>
            <h3 className="text-base font-extrabold text-slate-900">
              1. Alternative Bill Processing
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed font-medium">
              Upload electricity, water, mobile airtime, or internet bill PDFs to demonstrate recurring financial responsibility.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-3 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-2xl bg-teal-50 border border-teal-200 flex items-center justify-center text-teal-600">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <h3 className="text-base font-extrabold text-slate-900">
              2. Clear & Transparent Score
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed font-medium">
              Receive a CreditBridge Score on a 300–900 scale along with plain-language positive factors and improvement tips.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-3xl p-6 space-y-3 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-2xl bg-teal-50 border border-teal-200 flex items-center justify-center text-teal-600">
              <CheckCircle2 className="w-5 h-5" />
            </div>
            <h3 className="text-base font-extrabold text-slate-900">
              3. Privacy & Safety First
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed font-medium">
              Your sensitive account numbers are automatically masked (`XXXX-8491`) and documents are processed strictly in-memory.
            </p>
          </div>
        </section>

        {/* Quick Portal Navigation Grid */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-6 shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-100 pb-4">
            <h2 className="text-base font-extrabold text-slate-900">
              Applicant Services
            </h2>
            <span className="text-xs text-teal-700 font-semibold uppercase tracking-wider">
              {language === 'hi' ? 'आवेदक सेवाएँ' : 'Quick Access'}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Link
              href="/applicant"
              className="p-4 bg-slate-50 border border-slate-200 rounded-2xl hover:bg-teal-50/50 hover:border-teal-300 transition flex items-center justify-between group"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2.5 bg-teal-100 text-teal-700 rounded-xl">
                  <Search className="w-5 h-5" />
                </div>
                <div>
                  <span className="font-extrabold text-slate-900 text-sm block">
                    {t.nav.checkScore}
                  </span>
                  <span className="text-xs text-slate-500 font-medium">
                    Look up prototype score using Applicant ID
                  </span>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-teal-600 group-hover:translate-x-1 transition" />
            </Link>

            <Link
              href="/applicant/upload"
              className="p-4 bg-slate-50 border border-slate-200 rounded-2xl hover:bg-teal-50/50 hover:border-teal-300 transition flex items-center justify-between group"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2.5 bg-teal-100 text-teal-700 rounded-xl">
                  <UploadCloud className="w-5 h-5" />
                </div>
                <div>
                  <span className="font-extrabold text-slate-900 text-sm block">
                    {t.nav.uploadBills}
                  </span>
                  <span className="text-xs text-slate-500 font-medium">
                    Upload electricity, water, or mobile bill PDFs
                  </span>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-teal-600 group-hover:translate-x-1 transition" />
            </Link>

            <Link
              href="/applicant/faq"
              className="p-4 bg-slate-50 border border-slate-200 rounded-2xl hover:bg-teal-50/50 hover:border-teal-300 transition flex items-center justify-between group"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2.5 bg-teal-100 text-teal-700 rounded-xl">
                  <HelpCircle className="w-5 h-5" />
                </div>
                <div>
                  <span className="font-extrabold text-slate-900 text-sm block">
                    {t.nav.faqs}
                  </span>
                  <span className="text-xs text-slate-500 font-medium">
                    Frequently asked questions about scoring
                  </span>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-teal-600 group-hover:translate-x-1 transition" />
            </Link>

            <Link
              href="/applicant/help"
              className="p-4 bg-slate-50 border border-slate-200 rounded-2xl hover:bg-teal-50/50 hover:border-teal-300 transition flex items-center justify-between group"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2.5 bg-teal-100 text-teal-700 rounded-xl">
                  <LifeBuoy className="w-5 h-5" />
                </div>
                <div>
                  <span className="font-extrabold text-slate-900 text-sm block">
                    {t.nav.help}
                  </span>
                  <span className="text-xs text-slate-500 font-medium">
                    Applicant help center and support lookup
                  </span>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-400 group-hover:text-teal-600 group-hover:translate-x-1 transition" />
            </Link>
          </div>
        </section>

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

      {/* Footer */}
      <footer className="border-t border-slate-200 py-6 bg-white text-center text-xs text-slate-500 font-medium">
        <div className="max-w-5xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <ShieldCheck className="w-4 h-4 text-teal-600" />
            <span className="font-extrabold text-slate-800">CreditBridge &copy; 2026</span>
          </div>
          <span>Academic Research Prototype for Alternative Credit Scoring</span>
        </div>
      </footer>
    </div>
  );
}

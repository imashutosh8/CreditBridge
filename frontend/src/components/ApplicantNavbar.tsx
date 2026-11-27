'use client';

import Link from 'next/link';
import Image from 'next/image';
import { usePathname } from 'next/navigation';
import { Home, Search, UploadCloud, HelpCircle, LifeBuoy, ArrowRight, History } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function ApplicantNavbar() {
  const pathname = usePathname();
  const { language, setLanguage, t } = useLanguage();

  const navLinks = [
    { href: '/', label: t.nav.home, icon: Home },
    { href: '/applicant', label: t.nav.checkScore, icon: Search },
    { href: '/applicant/upload', label: t.nav.uploadBills, icon: UploadCloud },
    { href: '/applicant/history', label: language === 'hi' ? 'स्कोर इतिहास' : 'Score History', icon: History },
    { href: '/applicant/faq', label: t.nav.faqs, icon: HelpCircle },
    { href: '/applicant/help', label: t.nav.help, icon: LifeBuoy },
  ];

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-50 shadow-sm font-sans">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between">
        
        {/* Brand Logo */}
        <Link href="/applicant" className="flex items-center space-x-3 group">
          <div className="relative w-9 h-9 rounded-xl overflow-hidden shadow-sm group-hover:scale-105 transition flex items-center justify-center bg-slate-50 border border-slate-200">
            <Image
              src="/logo.png"
              alt="CreditBridge Logo"
              width={36}
              height={36}
              className="w-full h-full object-contain"
              priority
            />
          </div>
          <div>
            <span className="text-base sm:text-lg font-extrabold text-slate-900 tracking-tight">
              CreditBridge
            </span>
            <span className="block text-[10px] text-teal-700 font-semibold tracking-wide uppercase">
              {t.nav.brandSubtitle}
            </span>
          </div>
        </Link>

        {/* Public Applicant Navigation Links */}
        <nav className="hidden md:flex items-center space-x-1 bg-slate-50 p-1 rounded-xl border border-slate-200">
          {navLinks.map((link) => {
            const Icon = link.icon;
            const isActive = pathname === link.href || (link.href !== '/' && pathname.startsWith(link.href));
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                  isActive
                    ? 'bg-white text-teal-800 shadow-sm font-bold border border-slate-200'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{link.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Language Switcher & Lender Link */}
        <div className="flex items-center space-x-3">
          
          {/* Language Switcher Tabs: English | हिंदी */}
          <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs font-semibold">
            <button
              onClick={() => setLanguage('en')}
              className={`px-2.5 py-1 rounded-lg transition ${
                language === 'en'
                  ? 'bg-white text-teal-800 shadow-sm font-bold border border-slate-200'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              English
            </button>
            <span className="text-slate-300 px-0.5 font-normal">|</span>
            <button
              onClick={() => setLanguage('hi')}
              className={`px-2.5 py-1 rounded-lg transition ${
                language === 'hi'
                  ? 'bg-white text-teal-800 shadow-sm font-bold border border-slate-200'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              हिंदी
            </button>
          </div>

          {/* Switch to Lender Console */}
          <Link
            href="/dashboard"
            className="hidden lg:flex items-center space-x-1 text-xs text-slate-500 hover:text-teal-700 font-medium transition"
          >
            <span>{t.nav.lenderLink}</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>

        </div>

      </div>
    </header>
  );
}

'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Users, Cpu, Scale, Activity, RefreshCw } from 'lucide-react';
import { fetchHealth } from '@/lib/api';

export default function Navbar() {
  const pathname = usePathname();
  const [healthStatus, setHealthStatus] = useState<string>('checking');
  const [loading, setLoading] = useState<boolean>(false);

  const checkHealth = async () => {
    setLoading(true);
    const data = await fetchHealth();
    setHealthStatus(data.status === 'healthy' ? 'online' : 'offline');
    setLoading(false);
  };

  useEffect(() => {
    checkHealth();
  }, []);

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { name: 'Applicants', path: '/applicants', icon: Users },
    { name: 'Model Governance', path: '/model', icon: Cpu },
    { name: 'Fairness Audit', path: '/fairness', icon: Scale },
  ];

  return (
    <header className="border-b border-slate-800/80 backdrop-blur-md sticky top-0 z-50 bg-slate-950/80">
      <div className="max-w-7xl mx-auto px-6 py-3.5 flex items-center justify-between">
        
        {/* Brand */}
        <Link href="/" className="flex items-center space-x-3 group">
          <div className="relative w-9 h-9 rounded-xl overflow-hidden shadow-lg shadow-cyan-500/10 group-hover:scale-105 transition flex items-center justify-center bg-slate-900 border border-slate-800">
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
            <div className="flex items-center space-x-2">
              <span className="text-lg font-bold bg-clip-text text-transparent bg-gradient-to-r from-white via-slate-200 to-slate-400">
                CreditBridge
              </span>
              <span className="text-[10px] uppercase font-semibold tracking-wider px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800/50">
                Lender Console
              </span>
            </div>
          </div>
        </Link>

        {/* Navigation Tabs */}
        <nav className="hidden md:flex items-center space-x-1 bg-slate-900/60 p-1 rounded-xl border border-slate-800/80">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.path || pathname.startsWith(item.path + '/');
            return (
              <Link
                key={item.path}
                href={item.path}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-xs font-medium transition ${
                  isActive
                    ? 'bg-gradient-to-r from-cyan-500/20 to-blue-500/20 text-cyan-300 border border-cyan-500/30 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>

        {/* Backend Status Pill */}
        <div className="flex items-center space-x-3">
          <button
            onClick={checkHealth}
            disabled={loading}
            className="p-1.5 text-slate-400 hover:text-slate-200 bg-slate-900 border border-slate-800 rounded-lg hover:border-slate-700 transition"
            title="Refresh Backend API Status"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-full border text-xs font-medium ${
            healthStatus === 'online'
              ? 'bg-emerald-950/50 border-emerald-500/30 text-emerald-400'
              : 'bg-amber-950/50 border-amber-500/30 text-amber-400'
          }`}>
            <span className={`w-2 h-2 rounded-full ${
              healthStatus === 'online' ? 'bg-emerald-400 animate-ping' : 'bg-amber-400'
            }`} />
            <span className="hidden sm:inline">API: {healthStatus === 'online' ? 'Online (8000)' : 'Connecting...'}</span>
          </div>
        </div>

      </div>
    </header>
  );
}

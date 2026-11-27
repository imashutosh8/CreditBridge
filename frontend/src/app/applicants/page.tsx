'use client';

import { useState, useEffect, useMemo } from 'react';
import Navbar from '@/components/Navbar';
import { Search, Filter, ArrowUpDown, ChevronRight, User, ShieldCheck, AlertCircle, RefreshCw, Clock, Phone, Mail, BarChart3, Users, Sparkles, FileText, CheckCircle2, TrendingUp, X } from 'lucide-react';
import Link from 'next/link';
import LenderRouteGuard from '@/components/LenderRouteGuard';
import { fetchApplicants, Applicant, fetchScoreCheckLogs, ScoreCheckRecord } from '@/lib/api';

type ActiveTab = 'logs' | 'directory';

function formatDateTime(isoStr: string): { date: string; time: string } {
  try {
    const d = new Date(isoStr);
    const date = d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'Asia/Kolkata' });
    const time = d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true, timeZone: 'Asia/Kolkata' });
    return { date, time };
  } catch {
    return { date: '—', time: '—' };
  }
}

function getRiskBadgeStyle(risk: string) {
  const r = (risk || '').toLowerCase();
  if (r.includes('low')) return 'bg-emerald-950/60 text-emerald-400 border-emerald-500/30';
  if (r.includes('medium')) return 'bg-amber-950/60 text-amber-400 border-amber-500/30';
  return 'bg-rose-950/60 text-rose-400 border-rose-500/30';
}

function getScoreColor(score: number) {
  if (score >= 750) return 'text-emerald-400';
  if (score >= 600) return 'text-amber-400';
  return 'text-rose-400';
}

export default function ApplicantsPage() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('logs');

  // Score check logs state (Live Inbound)
  const [logsLoading, setLogsLoading] = useState(false);
  const [logs, setLogs] = useState<ScoreCheckRecord[]>([]);
  const [logsTotal, setLogsTotal] = useState(0);
  const [logsError, setLogsError] = useState<string | null>(null);
  const [logsSortBy, setLogsSortBy] = useState<'date' | 'score'>('date');
  const [logsSearch, setLogsSearch] = useState('');
  const [selectedLog, setSelectedLog] = useState<ScoreCheckRecord | null>(null);

  // Synthetic directory state
  const [loading, setLoading] = useState<boolean>(true);
  const [applicants, setApplicants] = useState<Applicant[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [riskFilter, setRiskFilter] = useState<string>('ALL');
  const [regionFilter, setRegionFilter] = useState<string>('ALL');
  const [incomeFilter, setIncomeFilter] = useState<string>('ALL');
  const [sortBy, setSortBy] = useState<'score' | 'income' | 'age' | 'punctuality'>('score');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  // Load Score Check Logs (Live Inbound)
  const loadScoreLogs = async () => {
    setLogsLoading(true);
    setLogsError(null);
    try {
      const res = await fetchScoreCheckLogs(1, 200);
      setLogs(res.checks || []);
      setLogsTotal(res.total || (res.checks ? res.checks.length : 0));
    } catch (err: any) {
      setLogsError(err.message || 'Failed to load score check logs');
    } finally {
      setLogsLoading(false);
    }
  };

  // Load Synthetic Directory
  const loadApplicantsData = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetchApplicants(1, 100);
      const enriched = (res.applicants || []).map((a: Applicant) => {
        const punctuality = a.utility_bill_count && a.utility_bill_count > 0 
          ? (a.utility_on_time_count || 0) / a.utility_bill_count 
          : 0.50;
        const prob = 0.35 + (punctuality * 0.30) + ((a.repayment_history || 0.70) * 0.25) + ((a.recharge_consistency || 0.60) * 0.10);
        const score = a.creditbridge_score || Math.min(900, Math.max(300, Math.round(300 + prob * 600)));
        let risk = 'Low Risk';
        if (score < 600) risk = 'High Risk';
        else if (score < 750) risk = 'Medium Risk';
        
        return {
          ...a,
          creditbridge_score: score,
          risk_category: a.risk_category || risk,
          punctuality_ratio: punctuality
        };
      });
      setApplicants(enriched);
    } catch (err: any) {
      setError(err.message || 'Failed to load applicants');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScoreLogs();
    loadApplicantsData();
  }, []);

  // Filtered live score check logs
  const filteredLogs = useMemo(() => {
    let result = [...logs];
    if (logsSearch.trim()) {
      const q = logsSearch.toLowerCase();
      result = result.filter(l =>
        (l.name && l.name.toLowerCase().includes(q)) ||
        (l.phone && l.phone.includes(q)) ||
        (l.id && l.id.toLowerCase().includes(q)) ||
        (l.risk_category && l.risk_category.toLowerCase().includes(q))
      );
    }
    if (logsSortBy === 'date') {
      result.sort((a, b) => (b.checked_at || '').localeCompare(a.checked_at || ''));
    } else {
      result.sort((a, b) => (b.creditbridge_score || 0) - (a.creditbridge_score || 0));
    }
    return result;
  }, [logs, logsSearch, logsSortBy]);

  // Filtered synthetic applicants
  const filteredApplicants = useMemo(() => {
    return applicants
      .filter((a) => {
        if (searchQuery.trim() !== '') {
          const q = searchQuery.toLowerCase();
          if (!a.applicant_id.toLowerCase().includes(q)) return false;
        }
        if (riskFilter !== 'ALL') {
          if (riskFilter === 'LOW' && a.risk_category !== 'Low Risk') return false;
          if (riskFilter === 'MEDIUM' && a.risk_category !== 'Medium Risk') return false;
          if (riskFilter === 'HIGH' && a.risk_category !== 'High Risk') return false;
        }
        if (regionFilter !== 'ALL' && a.region !== regionFilter) return false;
        if (incomeFilter !== 'ALL' && a.income_bracket !== incomeFilter) return false;
        return true;
      })
      .sort((a, b) => {
        let valA = 0, valB = 0;
        if (sortBy === 'score') {
          valA = a.creditbridge_score || 0;
          valB = b.creditbridge_score || 0;
        } else if (sortBy === 'income') {
          valA = a.monthly_income || 0;
          valB = b.monthly_income || 0;
        } else if (sortBy === 'age') {
          valA = a.age || 0;
          valB = b.age || 0;
        } else if (sortBy === 'punctuality') {
          valA = (a as any).punctuality_ratio || 0;
          valB = (b as any).punctuality_ratio || 0;
        }
        return sortOrder === 'desc' ? valB - valA : valA - valB;
      });
  }, [applicants, searchQuery, riskFilter, regionFilter, incomeFilter, sortBy, sortOrder]);

  const toggleSort = (field: 'score' | 'income' | 'age' | 'punctuality') => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
  };

  // Live stats summary
  const liveAvgScore = logs.length > 0 ? Math.round(logs.reduce((acc, l) => acc + (l.creditbridge_score || 0), 0) / logs.length) : 0;
  const liveLowRiskCount = logs.filter(l => (l.risk_category || '').toLowerCase().includes('low')).length;

  return (
    <LenderRouteGuard>
      <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
        <Navbar />

        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8 space-y-6">

          {/* Header */}
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-cyan-950/80 text-cyan-400 border border-cyan-800/60 uppercase tracking-wider">
                  <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
                  Applicant Assessment Directory
                </span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
                Applicant Directory &amp; Score Logs
              </h1>
              <p className="text-xs sm:text-sm text-slate-400 mt-1">
                Alternative Credit Evaluations, Inbound Document Scores &amp; Full Check Records
              </p>
            </div>

            <div className="flex items-center gap-3">
              <div className="text-xs text-slate-400 bg-slate-900 px-3.5 py-2 rounded-xl border border-slate-800">
                {activeTab === 'logs' ? (
                  <>Showing <span className="text-cyan-400 font-bold">{filteredLogs.length}</span> of {logsTotal} Inbound Score Checks</>
                ) : (
                  <>Showing <span className="text-cyan-400 font-bold">{filteredApplicants.length}</span> of {applicants.length} Sampled Applicants</>
                )}
              </div>
            </div>
          </div>

          {/* Tab Switcher */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-1.5 bg-slate-900/90 border border-slate-800 rounded-2xl">
            <div className="flex items-center gap-1 p-1 bg-slate-950/80 border border-slate-800 rounded-xl">
              <button
                onClick={() => setActiveTab('logs')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition ${
                  activeTab === 'logs'
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-600 text-slate-950 shadow-md shadow-cyan-500/20'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <Sparkles className="w-4 h-4" />
                <span>Verified Score Checks (Live Inbound)</span>
                <span className={`px-1.5 py-0.5 rounded-md text-[10px] font-black ${activeTab === 'logs' ? 'bg-slate-950/40 text-slate-950' : 'bg-slate-800 text-cyan-400'}`}>
                  {logsTotal}
                </span>
              </button>

              <button
                onClick={() => setActiveTab('directory')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition ${
                  activeTab === 'directory'
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-600 text-slate-950 shadow-md shadow-cyan-500/20'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <Users className="w-4 h-4" />
                <span>Synthetic Portfolio (10k Dataset)</span>
                <span className={`px-1.5 py-0.5 rounded-md text-[10px] font-black ${activeTab === 'directory' ? 'bg-slate-950/40 text-slate-950' : 'bg-slate-800 text-slate-400'}`}>
                  100
                </span>
              </button>
            </div>

            <div className="flex items-center gap-2 px-2 text-xs text-slate-400">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>Real-time persistence enabled</span>
            </div>
          </div>

          {/* ═══════════════════════════════════════════════════════════════
              TAB 1: LIVE INBOUND SCORE CHECK LOGS
             ═══════════════════════════════════════════════════════════════ */}
          {activeTab === 'logs' && (
            <div className="space-y-6">

              {/* Quick Summary Cards */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">Total Inbound Checks</span>
                  <span className="text-2xl font-black text-white">{logsTotal}</span>
                  <span className="text-[10px] text-cyan-400 block font-medium">Uploaded &amp; verified bills</span>
                </div>

                <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">Average Inbound Score</span>
                  <div className="flex items-baseline gap-1">
                    <span className={`text-2xl font-black ${liveAvgScore > 0 ? getScoreColor(liveAvgScore) : 'text-slate-400'}`}>
                      {liveAvgScore > 0 ? liveAvgScore : '—'}
                    </span>
                    <span className="text-xs text-slate-500 font-normal">/ 900</span>
                  </div>
                  <span className="text-[10px] text-slate-500 block">From PDF inference</span>
                </div>

                <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">Low Risk Inbound %</span>
                  <span className="text-2xl font-black text-emerald-400">
                    {logsTotal > 0 ? `${Math.round((liveLowRiskCount / logsTotal) * 100)}%` : '—'}
                  </span>
                  <span className="text-[10px] text-emerald-500 block font-medium">{liveLowRiskCount} Auto-Approved</span>
                </div>

                <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">Score Evaluation Mode</span>
                  <span className="text-base font-extrabold text-white block">Document Pipeline</span>
                  <span className="text-[10px] text-indigo-400 block font-medium">SHAP explainable ML</span>
                </div>
              </div>

              {/* Toolbar */}
              <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="relative flex-1 min-w-[240px]">
                  <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3" />
                  <input
                    type="text"
                    placeholder="Search by name, phone, or Check ID (e.g. Ashutosh, 8299819711)..."
                    value={logsSearch}
                    onChange={e => setLogsSearch(e.target.value)}
                    className="w-full pl-10 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition"
                  />
                </div>

                <div className="flex items-center gap-2 text-xs text-slate-400">
                  <span className="font-medium">Sort by:</span>
                  <button
                    onClick={() => setLogsSortBy('date')}
                    className={`px-3 py-1.5 rounded-lg font-semibold transition ${logsSortBy === 'date' ? 'bg-cyan-600 text-white' : 'bg-slate-800 hover:bg-slate-700 text-slate-300'}`}
                  >
                    Newest First
                  </button>
                  <button
                    onClick={() => setLogsSortBy('score')}
                    className={`px-3 py-1.5 rounded-lg font-semibold transition ${logsSortBy === 'score' ? 'bg-cyan-600 text-white' : 'bg-slate-800 hover:bg-slate-700 text-slate-300'}`}
                  >
                    Highest Score
                  </button>
                  <button
                    onClick={loadScoreLogs}
                    className="p-1.5 text-slate-500 hover:text-cyan-400 transition ml-1"
                    title="Refresh Inbound Logs"
                  >
                    <RefreshCw className={`w-4 h-4 ${logsLoading ? 'animate-spin' : ''}`} />
                  </button>
                </div>
              </div>

              {logsError && (
                <div className="p-4 bg-red-950/40 border border-red-800/40 rounded-2xl text-xs text-red-300">
                  Error: {logsError}
                </div>
              )}

              {/* Inbound Score Checks Table */}
              <div className="rounded-2xl bg-slate-900/40 border border-slate-800 overflow-hidden shadow-xl">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs text-slate-300">
                    <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                      <tr>
                        <th className="py-3.5 px-4 font-semibold">Applicant Name</th>
                        <th className="py-3.5 px-4 font-semibold">Phone Number</th>
                        <th className="py-3.5 px-4 font-semibold">CreditBridge Score</th>
                        <th className="py-3.5 px-4 font-semibold">Risk Classification</th>
                        <th className="py-3.5 px-4 font-semibold">Repayment Prob</th>
                        <th className="py-3.5 px-4 font-semibold">Verified Documents</th>
                        <th className="py-3.5 px-4 font-semibold">Checked Date &amp; Time (IST)</th>
                        <th className="py-3.5 px-4 font-semibold text-right">Details</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {logsLoading ? (
                        <tr>
                          <td colSpan={8} className="py-12 text-center text-slate-500">
                            <RefreshCw className="w-5 h-5 animate-spin mx-auto text-cyan-400 mb-2" />
                            Loading verified inbound score checks...
                          </td>
                        </tr>
                      ) : filteredLogs.length === 0 ? (
                        <tr>
                          <td colSpan={8} className="py-12 text-center text-slate-500">
                            {logsSearch ? 'No inbound records match your search query.' : 'No inbound score checks found yet.'}
                          </td>
                        </tr>
                      ) : (
                        filteredLogs.map((log, idx) => {
                          const { date, time } = formatDateTime(log.checked_at);
                          const score = log.creditbridge_score || 0;
                          const risk = log.risk_category || 'Low Risk';
                          const badgeStyle = getRiskBadgeStyle(risk);
                          const probPct = log.repayment_probability ? (log.repayment_probability * 100).toFixed(1) : '85.0';

                          return (
                            <tr
                              key={log.id}
                              onClick={() => setSelectedLog(log)}
                              className="hover:bg-slate-800/50 transition cursor-pointer group"
                            >
                              <td className="py-3.5 px-4 font-semibold text-white">
                                <div className="flex items-center gap-2.5">
                                  <div className="w-7 h-7 rounded-xl bg-cyan-950 border border-cyan-700/60 flex items-center justify-center text-xs font-bold text-cyan-300 shrink-0">
                                    {log.name ? log.name.charAt(0).toUpperCase() : 'U'}
                                  </div>
                                  <div>
                                    <span className="block font-bold text-white group-hover:text-cyan-300 transition">
                                      {log.name}
                                    </span>
                                    {log.email && <span className="block text-[10px] text-slate-500">{log.email}</span>}
                                  </div>
                                  {idx === 0 && (
                                    <span className="px-2 py-0.5 rounded-full bg-cyan-950 border border-cyan-500/40 text-cyan-300 text-[9px] font-extrabold uppercase">
                                      Latest
                                    </span>
                                  )}
                                </div>
                              </td>

                              <td className="py-3.5 px-4 font-mono text-cyan-300">
                                <div className="flex items-center gap-1.5">
                                  <Phone className="w-3 h-3 text-slate-500" />
                                  <span>{log.phone}</span>
                                </div>
                              </td>

                              <td className="py-3.5 px-4 font-bold">
                                <div className="flex items-baseline gap-1">
                                  <span className={`text-base font-black ${getScoreColor(score)}`}>{score}</span>
                                  <span className="text-[10px] text-slate-500 font-normal">/ 900</span>
                                </div>
                              </td>

                              <td className="py-3.5 px-4">
                                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full border text-[11px] font-bold ${badgeStyle}`}>
                                  {risk}
                                </span>
                              </td>

                              <td className="py-3.5 px-4">
                                <span className="font-mono font-semibold text-slate-200">{probPct}%</span>
                              </td>

                              <td className="py-3.5 px-4 text-slate-400">
                                <span className="inline-flex items-center gap-1.5 text-slate-300">
                                  <FileText className="w-3.5 h-3.5 text-cyan-400" />
                                  <span>{log.documents_count > 0 ? `${log.documents_count} Verified PDF${log.documents_count !== 1 ? 's' : ''}` : 'Verified Bills'}</span>
                                </span>
                              </td>

                              <td className="py-3.5 px-4">
                                <div className="flex items-center gap-1.5 text-slate-200 font-semibold text-xs">
                                  <Clock className="w-3.5 h-3.5 text-cyan-500 shrink-0" />
                                  <span>{time}</span>
                                </div>
                                <span className="block text-[10px] text-slate-500 mt-0.5">{date}</span>
                              </td>

                              <td className="py-3.5 px-4 text-right">
                                <button className="text-xs text-cyan-400 group-hover:text-cyan-300 font-bold flex items-center justify-end gap-1 ml-auto">
                                  <span>Inspect</span>
                                  <ChevronRight className="w-3.5 h-3.5" />
                                </button>
                              </td>
                            </tr>
                          );
                        })
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

            </div>
          )}

          {/* ═══════════════════════════════════════════════════════════════
              TAB 2: SYNTHETIC DIRECTORY (10k Dataset)
             ═══════════════════════════════════════════════════════════════ */}
          {activeTab === 'directory' && (
            <div className="space-y-4">
              {error && (
                <div className="p-4 bg-red-950/40 border border-red-800/40 rounded-2xl text-xs text-red-300">
                  Error loading data: {error}. Check backend server on http://localhost:8000.
                </div>
              )}

              {/* Filter & Search Bar Toolbar */}
              <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                <div className="relative flex-1 min-w-[240px]">
                  <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3" />
                  <input
                    type="text"
                    placeholder="Search by Applicant ID (e.g. APP_00042)..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full pl-10 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition"
                  />
                </div>

                <div className="flex flex-wrap items-center gap-3">
                  <div className="flex items-center space-x-1 bg-slate-950 px-2 py-1 rounded-xl border border-slate-800 text-xs">
                    <span className="text-slate-500 pl-1 font-medium">Risk:</span>
                    <select
                      value={riskFilter}
                      onChange={(e) => setRiskFilter(e.target.value)}
                      className="bg-transparent text-slate-200 focus:outline-none cursor-pointer py-1 pr-1 font-medium"
                    >
                      <option value="ALL" className="bg-slate-900">All Risks</option>
                      <option value="LOW" className="bg-slate-900 text-emerald-400">Low Risk (750+)</option>
                      <option value="MEDIUM" className="bg-slate-900 text-amber-400">Medium Risk (600-749)</option>
                      <option value="HIGH" className="bg-slate-900 text-rose-400">High Risk (&lt;600)</option>
                    </select>
                  </div>

                  <div className="flex items-center space-x-1 bg-slate-950 px-2 py-1 rounded-xl border border-slate-800 text-xs">
                    <span className="text-slate-500 pl-1 font-medium">Region:</span>
                    <select
                      value={regionFilter}
                      onChange={(e) => setRegionFilter(e.target.value)}
                      className="bg-transparent text-slate-200 focus:outline-none cursor-pointer py-1 pr-1 font-medium"
                    >
                      <option value="ALL" className="bg-slate-900">All Regions</option>
                      <option value="Urban" className="bg-slate-900">Urban</option>
                      <option value="Peri-Urban" className="bg-slate-900">Peri-Urban</option>
                      <option value="Rural" className="bg-slate-900">Rural</option>
                    </select>
                  </div>

                  <div className="flex items-center space-x-1 bg-slate-950 px-2 py-1 rounded-xl border border-slate-800 text-xs">
                    <span className="text-slate-500 pl-1 font-medium">Income:</span>
                    <select
                      value={incomeFilter}
                      onChange={(e) => setIncomeFilter(e.target.value)}
                      className="bg-transparent text-slate-200 focus:outline-none cursor-pointer py-1 pr-1 font-medium"
                    >
                      <option value="ALL" className="bg-slate-900">All Incomes</option>
                      <option value="Low" className="bg-slate-900">Low (&lt;$300)</option>
                      <option value="Lower-Middle" className="bg-slate-900">Lower-Middle ($300-$800)</option>
                      <option value="Middle" className="bg-slate-900">Middle (&gt;$800)</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Applicants Data Table */}
              <div className="rounded-2xl bg-slate-900/40 border border-slate-800 overflow-hidden shadow-xl">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs text-slate-300">
                    <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                      <tr>
                        <th className="py-3.5 px-4 font-semibold">Applicant ID</th>
                        <th 
                          className="py-3.5 px-4 font-semibold cursor-pointer hover:text-cyan-400 select-none"
                          onClick={() => toggleSort('score')}
                        >
                          <div className="flex items-center space-x-1">
                            <span>Credit Score</span>
                            <ArrowUpDown className="w-3 h-3" />
                          </div>
                        </th>
                        <th className="py-3.5 px-4 font-semibold">Risk Category</th>
                        <th 
                          className="py-3.5 px-4 font-semibold cursor-pointer hover:text-cyan-400 select-none"
                          onClick={() => toggleSort('income')}
                        >
                          <div className="flex items-center space-x-1">
                            <span>Monthly Income</span>
                            <ArrowUpDown className="w-3 h-3" />
                          </div>
                        </th>
                        <th className="py-3.5 px-4 font-semibold">Demographics</th>
                        <th 
                          className="py-3.5 px-4 font-semibold cursor-pointer hover:text-cyan-400 select-none"
                          onClick={() => toggleSort('punctuality')}
                        >
                          <div className="flex items-center space-x-1">
                            <span>Utility Punctuality</span>
                            <ArrowUpDown className="w-3 h-3" />
                          </div>
                        </th>
                        <th className="py-3.5 px-4 font-semibold">Wallet Turnover</th>
                        <th className="py-3.5 px-4 font-semibold text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {loading ? (
                        <tr>
                          <td colSpan={8} className="py-12 text-center text-slate-500 space-y-2">
                            <RefreshCw className="w-5 h-5 animate-spin mx-auto text-cyan-400" />
                            <div>Loading synthetic applicants...</div>
                          </td>
                        </tr>
                      ) : filteredApplicants.length === 0 ? (
                        <tr>
                          <td colSpan={8} className="py-12 text-center text-slate-500">
                            No applicants match the selected filters.
                          </td>
                        </tr>
                      ) : (
                        filteredApplicants.map((applicant) => {
                          const score = applicant.creditbridge_score || 700;
                          const risk = applicant.risk_category || 'Medium Risk';
                          let badgeStyle = 'bg-emerald-950/60 text-emerald-400 border-emerald-500/30';
                          if (risk === 'Medium Risk') badgeStyle = 'bg-amber-950/60 text-amber-400 border-amber-500/30';
                          else if (risk === 'High Risk') badgeStyle = 'bg-rose-950/60 text-rose-400 border-rose-500/30';

                          const pRatio = (applicant as any).punctuality_ratio;
                          const pPct = Math.round(pRatio * 100);

                          return (
                            <tr 
                              key={applicant.applicant_id}
                              className="hover:bg-slate-800/40 transition group cursor-pointer"
                            >
                              <td className="py-3.5 px-4 font-mono font-semibold text-cyan-300">
                                <Link href={`/applicants/${applicant.applicant_id}`} className="hover:underline">
                                  {applicant.applicant_id}
                                </Link>
                              </td>

                              <td className="py-3.5 px-4 font-bold text-white">
                                <span className="text-sm">{score}</span>
                                <span className="text-[10px] text-slate-500 font-normal"> / 900</span>
                              </td>

                              <td className="py-3.5 px-4">
                                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full border text-[11px] font-medium ${badgeStyle}`}>
                                  {risk}
                                </span>
                              </td>

                              <td className="py-3.5 px-4 font-mono text-slate-200">
                                ${applicant.monthly_income.toLocaleString()}
                                <span className="block text-[10px] text-slate-500">{applicant.income_bracket}</span>
                              </td>

                              <td className="py-3.5 px-4 text-slate-400">
                                {applicant.region}
                                <span className="block text-[10px] text-slate-500">{applicant.gender}, {applicant.age}y</span>
                              </td>

                              <td className="py-3.5 px-4">
                                <div className="flex items-center space-x-2">
                                  <div className="w-16 bg-slate-950 rounded-full h-1.5 overflow-hidden border border-slate-800">
                                    <div 
                                      className={`h-full rounded-full ${pPct >= 80 ? 'bg-emerald-400' : pPct >= 60 ? 'bg-amber-400' : 'bg-rose-400'}`}
                                      style={{ width: `${pPct}%` }}
                                    />
                                  </div>
                                  <span className="text-[11px] font-mono text-slate-300">{pPct}%</span>
                                </div>
                              </td>

                              <td className="py-3.5 px-4 font-mono text-slate-300">
                                ${(applicant.monthly_transaction_volume || 400).toLocaleString()}
                                <span className="block text-[10px] text-slate-500">{applicant.monthly_transaction_count || 20} txns/mo</span>
                              </td>

                              <td className="py-3.5 px-4 text-right">
                                <Link 
                                  href={`/applicants/${applicant.applicant_id}`}
                                  className="inline-flex items-center space-x-1 text-xs text-cyan-400 group-hover:text-cyan-300 hover:underline"
                                >
                                  <span>Inspect</span>
                                  <ChevronRight className="w-3.5 h-3.5" />
                                </Link>
                              </td>
                            </tr>
                          );
                        })
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

        </main>

        {/* ── INSPECTION MODAL FOR LIVE SCORE CHECK ─────────────────── */}
        {selectedLog && (
          <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <div className="bg-slate-900 border border-slate-800 rounded-3xl max-w-lg w-full p-6 space-y-6 shadow-2xl animate-in fade-in zoom-in-95 duration-150">
              <div className="flex items-start justify-between pb-4 border-b border-slate-800">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-cyan-950 border border-cyan-600 flex items-center justify-center text-base font-extrabold text-cyan-300">
                    {selectedLog.name ? selectedLog.name.charAt(0).toUpperCase() : 'U'}
                  </div>
                  <div>
                    <h3 className="text-base font-extrabold text-white">{selectedLog.name}</h3>
                    <p className="text-xs font-mono text-cyan-400">{selectedLog.phone}</p>
                  </div>
                </div>
                <button
                  onClick={() => setSelectedLog(null)}
                  className="p-1.5 rounded-xl bg-slate-800 text-slate-400 hover:text-white transition"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {/* Score Gauge Block */}
              <div className="p-4 rounded-2xl bg-slate-950 border border-slate-800 flex items-center justify-between">
                <div>
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">CreditBridge Score</span>
                  <div className="flex items-baseline gap-1.5">
                    <span className={`text-4xl font-black ${getScoreColor(selectedLog.creditbridge_score)}`}>
                      {selectedLog.creditbridge_score}
                    </span>
                    <span className="text-xs text-slate-500 font-semibold">/ 900</span>
                  </div>
                </div>
                <div className="text-right space-y-1">
                  <span className={`inline-flex items-center px-3 py-1 rounded-full border text-xs font-bold ${getRiskBadgeStyle(selectedLog.risk_category)}`}>
                    {selectedLog.risk_category}
                  </span>
                  <span className="text-xs text-slate-400 block font-mono">
                    {(selectedLog.repayment_probability * 100).toFixed(1)}% Repayment Prob
                  </span>
                </div>
              </div>

              {/* Verification Details */}
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 space-y-0.5">
                  <span className="text-[10px] text-slate-500 font-bold uppercase">Documents Analyzed</span>
                  <p className="font-bold text-white flex items-center gap-1.5">
                    <FileText className="w-3.5 h-3.5 text-cyan-400" />
                    {selectedLog.documents_count > 0 ? `${selectedLog.documents_count} Verified PDFs` : 'Utility/Mobile Bills'}
                  </p>
                </div>

                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 space-y-0.5">
                  <span className="text-[10px] text-slate-500 font-bold uppercase">Check Reference ID</span>
                  <p className="font-mono text-cyan-300 font-bold">{selectedLog.id}</p>
                </div>

                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 space-y-0.5 col-span-2">
                  <span className="text-[10px] text-slate-500 font-bold uppercase">Timestamp (IST)</span>
                  <p className="font-semibold text-slate-200 flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5 text-cyan-500" />
                    {formatDateTime(selectedLog.checked_at).date} at {formatDateTime(selectedLog.checked_at).time}
                  </p>
                </div>
              </div>

              <button
                onClick={() => setSelectedLog(null)}
                className="w-full py-2.5 bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs rounded-xl transition"
              >
                Close Inspection
              </button>
            </div>
          </div>
        )}

      </div>
    </LenderRouteGuard>
  );
}

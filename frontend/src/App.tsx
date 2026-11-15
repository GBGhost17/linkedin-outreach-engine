import React, { useState, useEffect, useRef } from 'react';
import {
  Play,
  Square,
  RefreshCw,
  ShieldCheck,
  Zap,
  Send,
  Inbox,
  Users,
  Terminal,
  Sparkles,
  ExternalLink,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';

interface Lead {
  Name: string;
  Headline: string;
  'Profile URL': string;
  'AI Message': string;
  Status: string;
}

interface InboxLog {
  Timestamp: string;
  'Contact Name': string;
  'Incoming Message': string;
  'AI Reply': string;
  Status: string;
}

export default function App() {
  // Campaign Configuration State
  const [keyword, setKeyword] = useState('Marketing Director');
  const [maxResults, setMaxResults] = useState(3);
  const [pageNum, setPageNum] = useState(1);
  const [dailyLimit, setDailyLimit] = useState(15);
  const [dryRun, setDryRun] = useState(true);
  const [enableOutbound, setEnableOutbound] = useState(true);
  const [enableInbox, setEnableInbox] = useState(false);
  const [valueProp, setValueProp] = useState(
    'I build lightweight Python & AI automation workflows that help B2B teams save 10+ hours/week on manual outreach and CRM ops.'
  );

  // Runtime & CRM State
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState('System standby. Configure your campaign and click Launch...');
  const [leads, setLeads] = useState<Lead[]>([]);
  const [inboxLogs, setInboxLogs] = useState<InboxLog[]>([]);
  const [activeTab, setActiveTab] = useState<'leads' | 'inbox'>('leads');
  const [loadingCrm, setLoadingCrm] = useState(false);

  const logEndRef = useRef<HTMLDivElement>(null);

  // Poll backend status & logs every 2 seconds
  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await fetch('/api/status');
        if (res.ok) {
          const data = await res.json();
          setIsRunning(data.is_running);
          setLogs(data.logs);
        }
      } catch {
        // Backend starting or offline
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);
    return () => clearInterval(interval);
  }, []);

  // Auto-scroll live terminal
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  // Fetch CRM data from Google Sheets
  const fetchCrmData = async () => {
    setLoadingCrm(true);
    try {
      const res = await fetch('/api/crm');
      if (res.ok) {
        const data = await res.json();
        setLeads(data.leads || []);
        setInboxLogs(data.inbox_logs || []);
      }
    } catch (err) {
      console.error('CRM fetch failed:', err);
    } finally {
      setLoadingCrm(false);
    }
  };

  useEffect(() => {
    fetchCrmData();
  }, []);

  // Refresh CRM automatically when campaign finishes
  const prevRunning = useRef(isRunning);
  useEffect(() => {
    if (prevRunning.current && !isRunning) {
      fetchCrmData();
    }
    prevRunning.current = isRunning;
  }, [isRunning]);

  const handleStart = async () => {
    try {
      const res = await fetch('/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          keyword,
          max_results: Number(maxResults),
          page_num: Number(pageNum),
          dry_run: dryRun,
          daily_limit: Number(dailyLimit),
          enable_outbound: enableOutbound,
          enable_inbox: enableInbox,
          value_prop: valueProp,
        }),
      });
      if (res.ok) {
        setIsRunning(true);
      }
    } catch (err) {
      console.error('Failed to start campaign:', err);
    }
  };

  const handleStop = async () => {
    try {
      await fetch('/api/stop', { method: 'POST' });
      setIsRunning(false);
    } catch (err) {
      console.error('Failed to stop campaign:', err);
    }
  };

  const getStatusBadge = (status: string) => {
    const s = (status || '').toLowerCase();
    if (s.includes('sent') || s.includes('replied')) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
          <CheckCircle2 className="w-3 h-3" /> {status}
        </span>
      );
    }
    if (s.includes('dry-run') || s.includes('draft')) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-500/30">
          <ShieldCheck className="w-3 h-3" /> {status}
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-700/70 text-slate-300 border border-slate-600">
        <AlertCircle className="w-3 h-3" /> {status || 'Pending'}
      </span>
    );
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-indigo-500/30">
      {/* Top Navbar */}
      <header className="sticky top-0 z-20 border-b border-slate-800/80 bg-slate-950/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <Sparkles className="w-5 h-5 text-slate-950" />
            </div>
            <div>
              <h1 className="text-base font-semibold tracking-tight text-white flex items-center gap-2">
                NexusAI Outreach Engine
                <span className="text-[11px] font-medium px-2 py-0.5 rounded-md bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                  v2.0 SaaS
                </span>
              </h1>
              <p className="text-xs text-slate-400">
                B2B LinkedIn Prospecting & Conversational Assistant
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-xs">
              <span
                className={`w-2 h-2 rounded-full ${
                  isRunning ? 'bg-emerald-400 animate-ping' : 'bg-slate-500'
                }`}
              />
              <span className="text-slate-300 font-medium">
                {isRunning ? 'Engine Active' : 'Standby'}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
        {/* Top Grid: Campaign Controls + Live Terminal */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Panel: Campaign Configuration (7 cols) */}
          <div className="lg:col-span-7 bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-6 shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
                  Campaign Command Center
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Configure target audience, AI brand voice, and safety guardrails
                </p>
              </div>

              {/* Dry-Run Safety Pill */}
              <button
                type="button"
                onClick={() => setDryRun(!dryRun)}
                className={`flex items-center gap-2 px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition cursor-pointer ${
                  dryRun
                    ? 'bg-amber-500/15 text-amber-300 border-amber-500/40 hover:bg-amber-500/20'
                    : 'bg-rose-500/15 text-rose-300 border-rose-500/40 hover:bg-rose-500/20'
                }`}
              >
                {dryRun ? (
                  <>
                    <ShieldCheck className="w-4 h-4" /> SAFE DRY-RUN ON
                  </>
                ) : (
                  <>
                    <Zap className="w-4 h-4" /> LIVE SEND MODE
                  </>
                )}
              </button>
            </div>

            {/* Search & Pagination Inputs */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-slate-400 mb-1.5">
                  Target Role / Search Keyword
                </label>
                <input
                  type="text"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                  placeholder="e.g. SaaS Founder, VP of Marketing"
                  className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500 transition"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-xs font-medium text-slate-400 mb-1.5">
                    Leads / Run
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={25}
                    value={maxResults}
                    onChange={(e) => setMaxResults(Number(e.target.value))}
                    className="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-400 mb-1.5">
                    Page #
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={50}
                    value={pageNum}
                    onChange={(e) => setPageNum(Number(e.target.value))}
                    className="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>
            </div>

            {/* Workflow Modules Toggles */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <label
                onClick={() => setEnableOutbound(!enableOutbound)}
                className={`flex items-center justify-between p-3.5 rounded-xl border cursor-pointer transition ${
                  enableOutbound
                    ? 'bg-indigo-500/10 border-indigo-500/40 text-white'
                    : 'bg-slate-950/60 border-slate-800 text-slate-400'
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <Send className="w-4 h-4 text-indigo-400" />
                  <div>
                    <div className="text-xs font-semibold">Outbound Prospecting</div>
                    <div className="text-[11px] text-slate-400">
                      Scrape & send AI connect notes
                    </div>
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={enableOutbound}
                  onChange={() => {}}
                  className="accent-indigo-500 w-4 h-4"
                />
              </label>

              <label
                onClick={() => setEnableInbox(!enableInbox)}
                className={`flex items-center justify-between p-3.5 rounded-xl border cursor-pointer transition ${
                  enableInbox
                    ? 'bg-cyan-500/10 border-cyan-500/40 text-white'
                    : 'bg-slate-950/60 border-slate-800 text-slate-400'
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <Inbox className="w-4 h-4 text-cyan-400" />
                  <div>
                    <div className="text-xs font-semibold">Inbound Inbox AI</div>
                    <div className="text-[11px] text-slate-400">
                      Draft replies to unread threads
                    </div>
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={enableInbox}
                  onChange={() => {}}
                  className="accent-cyan-500 w-4 h-4"
                />
              </label>
            </div>

            {/* Brand Voice & Offer Prompt */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-medium text-slate-400">
                  AI Brand Voice & Value Proposition Prompt
                </label>
                <span className="text-[11px] text-indigo-400">
                  Injected directly into Gemini AI
                </span>
              </div>
              <textarea
                rows={3}
                value={valueProp}
                onChange={(e) => setValueProp(e.target.value)}
                placeholder="Describe your offer, tone of voice, and call-to-action..."
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 transition resize-none"
              />
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-3 pt-1">
              {!isRunning ? (
                <button
                  onClick={handleStart}
                  disabled={!enableOutbound && !enableInbox}
                  className="flex-1 flex items-center justify-center gap-2 py-3 px-5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 disabled:opacity-40 text-white font-semibold text-sm shadow-lg shadow-indigo-500/20 transition cursor-pointer"
                >
                  <Play className="w-4 h-4 fill-current" />
                  Launch AI Outreach Engine
                </button>
              ) : (
                <button
                  onClick={handleStop}
                  className="flex-1 flex items-center justify-center gap-2 py-3 px-5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-semibold text-sm shadow-lg shadow-rose-500/20 transition cursor-pointer"
                >
                  <Square className="w-4 h-4 fill-current" />
                  Emergency Stop Execution
                </button>
              )}
            </div>
          </div>

          {/* Right Panel: Live Execution Terminal (5 cols) */}
          <div className="lg:col-span-5 bg-slate-900/70 border border-slate-800 rounded-2xl p-6 flex flex-col justify-between shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3.5 mb-4">
              <div className="flex items-center gap-2">
                <Terminal className="w-4 h-4 text-emerald-400" />
                <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
                  Live Execution Telemetry
                </h2>
              </div>
              <span className="text-[11px] font-mono text-slate-500">
                2.0s polling
              </span>
            </div>

            <div className="flex-1 bg-slate-950 border border-slate-800/90 rounded-xl p-4 font-mono text-xs text-emerald-300/90 overflow-y-auto max-h-[340px] whitespace-pre-wrap leading-relaxed">
              {logs}
              <div ref={logEndRef} />
            </div>

            <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-400">
              <span>Human-like randomized delays active</span>
              <span className="text-slate-500">Chrome CDP Session</span>
            </div>
          </div>
        </div>

        {/* Bottom Section: Google Sheets Live CRM */}
        <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setActiveTab('leads')}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition cursor-pointer ${
                  activeTab === 'leads'
                    ? 'bg-indigo-600 text-white shadow-md shadow-indigo-500/20'
                    : 'bg-slate-950 text-slate-400 hover:text-slate-200 border border-slate-800'
                }`}
              >
                <Users className="w-4 h-4" />
                Outbound Leads ({leads.length})
              </button>

              <button
                onClick={() => setActiveTab('inbox')}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition cursor-pointer ${
                  activeTab === 'inbox'
                    ? 'bg-cyan-600 text-white shadow-md shadow-cyan-500/20'
                    : 'bg-slate-950 text-slate-400 hover:text-slate-200 border border-slate-800'
                }`}
              >
                <Inbox className="w-4 h-4" />
                Inbox Conversations ({inboxLogs.length})
              </button>
            </div>

            <button
              onClick={fetchCrmData}
              disabled={loadingCrm}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-950 hover:bg-slate-800 border border-slate-800 text-xs font-medium text-slate-300 transition cursor-pointer"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loadingCrm ? 'animate-spin' : ''}`} />
              Sync Google Sheets
            </button>
          </div>

          {/* Tab 1: Outbound Leads Table */}
          {activeTab === 'leads' && (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                    <th className="py-3 px-4">Prospect</th>
                    <th className="py-3 px-4">Headline / Role</th>
                    <th className="py-3 px-4">AI Personalized Note</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4 text-right">Profile</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-sm">
                  {leads.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="py-10 text-center text-slate-500 text-xs">
                        No leads synced yet. Launch a campaign or click Sync Google Sheets.
                      </td>
                    </tr>
                  ) : (
                    leads.map((lead, idx) => (
                      <tr key={idx} className="hover:bg-slate-800/30 transition">
                        <td className="py-3.5 px-4 font-medium text-white whitespace-nowrap">
                          {lead.Name}
                        </td>
                        <td className="py-3.5 px-4 text-slate-300 text-xs max-w-xs truncate">
                          {lead.Headline}
                        </td>
                        <td className="py-3.5 px-4 text-slate-300 text-xs max-w-md">
                          {lead['AI Message']}
                        </td>
                        <td className="py-3.5 px-4 whitespace-nowrap">
                          {getStatusBadge(lead.Status)}
                        </td>
                        <td className="py-3.5 px-4 text-right whitespace-nowrap">
                          {lead['Profile URL'] && (
                            <a
                              href={lead['Profile URL']}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 text-xs text-indigo-400 hover:text-indigo-300"
                            >
                              Open <ExternalLink className="w-3 h-3" />
                            </a>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          )}

          {/* Tab 2: Inbox Logs Table */}
          {activeTab === 'inbox' && (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                    <th className="py-3 px-4">Time</th>
                    <th className="py-3 px-4">Contact</th>
                    <th className="py-3 px-4">Incoming Message</th>
                    <th className="py-3 px-4">AI Drafted Reply</th>
                    <th className="py-3 px-4">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-sm">
                  {inboxLogs.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="py-10 text-center text-slate-500 text-xs">
                        No inbox logs recorded yet. Enable "Inbound Inbox AI" and run a scan.
                      </td>
                    </tr>
                  ) : (
                    inboxLogs.map((item, idx) => (
                      <tr key={idx} className="hover:bg-slate-800/30 transition">
                        <td className="py-3.5 px-4 text-xs text-slate-400 whitespace-nowrap">
                          {item.Timestamp}
                        </td>
                        <td className="py-3.5 px-4 font-medium text-white whitespace-nowrap">
                          {item['Contact Name']}
                        </td>
                        <td className="py-3.5 px-4 text-slate-300 text-xs max-w-xs">
                          {item['Incoming Message']}
                        </td>
                        <td className="py-3.5 px-4 text-cyan-200/90 text-xs max-w-md">
                          {item['AI Reply']}
                        </td>
                        <td className="py-3.5 px-4 whitespace-nowrap">
                          {getStatusBadge(item.Status)}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
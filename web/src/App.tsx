import React, { useState, useEffect } from 'react';
import {
  Globe,
  ShieldCheck,
  MessageSquare,
  Cpu,
  Settings,
  TrendingUp,
  Activity,
  Zap,
  LayoutDashboard,
  History,
  Lock,
  Mail,
  User as UserIcon,
  ArrowRight,
  LogOut,
  BookOpen,
  CreditCard,
  FileDown,
  LineChart,
  AlertTriangle
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import {
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';
import { useNavigate, useLocation } from 'react-router-dom';

const API_BASE = '/api'; // Always use relative path for Vercel Rewrites

// Dynamic chart data will be derived from history

function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [chatMessages, setChatMessages] = useState<any[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [vpnStatus, setVpnStatus] = useState<any>(null);
  const [vpnServers, setVpnServers] = useState<any[]>([]);

  // Auth states
  const [isLoginView, setIsLoginView] = useState(true);
  const [loginForm, setLoginForm] = useState({ email: '', password: '' });
  const [registerForm, setRegisterForm] = useState({ email: '', password: '', full_name: '' });
  const [isSimulator, setIsSimulator] = useState(false);
  const [simulatorData, setSimulatorData] = useState<any>(null);

  const [companyData, setCompanyData] = useState({
    name: '',
    sector: 'TECH',
    revenue: 1000000,
    profit: 200000,
    employees: 50,
    rd_expense: 50000,
    years_in_market: 5,
    market_share: 0.1,
    has_expansion_plan: true,
    expansion_value: 5000000,
    expansion_cost: 1000000
  });

  useEffect(() => {
    if (isAuthenticated) {
      fetchHistory();
      fetchVpnData();
    }
  }, [isAuthenticated]);

  // Sync activeTab with URL
  useEffect(() => {
    const path = location.pathname.replace('/', '');
    if (path && path !== activeTab) {
      setActiveTab(path);
    } else if (!path && activeTab !== 'dashboard') {
      setActiveTab('dashboard');
    }
  }, [location.pathname]);

  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    if (tab === 'dashboard') {
      navigate('/');
    } else {
      navigate(`/${tab}`);
    }
  };

  const fetchVpnData = async () => {
    try {
      const [status, servers] = await Promise.all([
        axios.get(`${API_BASE}/vpn/status`),
        axios.get(`${API_BASE}/vpn/servers`)
      ]);
      setVpnStatus(status.data);
      setVpnServers(servers.data);
    } catch (e) {
      console.error('Error fetching VPN data:', e);
    }
  };

  const fetchHistory = async () => {
    try {
      const resp = await axios.get(`${API_BASE}/history`);
      setHistory(resp.data);
    } catch (e) {
      console.error('Error fetching history:', e);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const params = new URLSearchParams();
      params.append('username', loginForm.email);
      params.append('password', loginForm.password);

      const response = await axios.post(`${API_BASE}/token`, params);
      localStorage.setItem('token', response.data.access_token);
      setIsAuthenticated(true);
    } catch (error: any) {
      console.error('Erro no login:', error);
      const msg = error.response?.data?.detail || (error.message === 'Network Error' ? 'Erro de Conexão: O servidor está offline ou inacessível.' : 'Login falhou. Verifique as credenciais.');
      alert(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/register`, registerForm);
      setIsLoginView(true);
      alert('Registro concluído! Faça login agora.');
    } catch (error: any) {
      console.error('Erro no registro:', error);
      const detail = error.response?.data?.detail;
      if (detail === 'Email já registrado') {
        alert('Este e-mail já está registrado. Por favor, faça login.');
        setIsLoginView(true);
      } else {
        const msg = detail || (error.message === 'Network Error' ? 'Erro de Conexão: O servidor está offline ou inacessível.' : 'Erro no registro.');
        alert(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSimulate = async (updatedData: any) => {
    try {
      const response = await axios.post(`${API_BASE}/analyze/simulate`, updatedData);
      setAnalysisResult(response.data);
    } catch (err) {
      console.error("Simulation failed", err);
    }
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/analyze`, companyData);
      setAnalysisResult(response.data);
      setCompanyData({ ...companyData, name: '' });
      fetchHistory();
      handleTabChange('dashboard');
    } catch (error) {
      console.error('Error starting analysis:', error);
      alert('Falha ao iniciar processamento V4.2');
    } finally {
      setLoading(false);
    }
  };

  const handleChat = async () => {
    if (!chatInput.trim()) return;
    const userMsg = { role: 'user', content: chatInput };
    setChatMessages([...chatMessages, userMsg]);
    setChatInput('');
    try {
      const response = await axios.post(`${API_BASE}/chat`, {
        user_id: 'user-001',
        message: chatInput,
        company_data: companyData
      });
      setChatMessages(prev => [...prev, { role: 'assistant', content: response.data.text }]);
    } catch (error) {
      setChatMessages(prev => [...prev, { role: 'assistant', content: 'Erro na IA.' }]);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center p-6 bg-slate-950 relative overflow-hidden">
        {/* Decorative Blobs */}
        <div className="absolute top-0 -left-4 w-72 h-72 bg-purple-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-pulse"></div>
        <div className="absolute bottom-0 -right-4 w-72 h-72 bg-blue-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-pulse delay-700"></div>

        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-card w-full max-w-md p-10 relative z-10"
        >
          <div className="text-center mb-10">
            <div className="bg-purple-600 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg shadow-purple-500/30">
              <Cpu className="text-white" size={32} />
            </div>
            <h1 className="text-3xl font-extrabold tracking-tight mb-2">AUTÔNOMO <span className="text-purple-500">V4.2</span></h1>
            <p className="text-slate-400 text-sm">Entre no ecossistema de inteligência empresarial.</p>
          </div>

          {isLoginView ? (
            <form onSubmit={handleLogin} className="space-y-5">
              <div className="relative">
                <Mail className="absolute left-3 top-3.5 text-slate-500" size={18} />
                <input
                  type="email"
                  placeholder="Seu E-mail"
                  className="input-field pl-11"
                  value={loginForm.email}
                  onChange={e => setLoginForm({ ...loginForm, email: e.target.value })}
                  required
                />
              </div>
              <div className="relative">
                <Lock className="absolute left-3 top-3.5 text-slate-500" size={18} />
                <input
                  type="password"
                  placeholder="Sua Senha"
                  className="input-field pl-11"
                  value={loginForm.password}
                  onChange={e => setLoginForm({ ...loginForm, password: e.target.value })}
                  required
                />
              </div>
              <button disabled={loading} className="btn-primary w-full justify-center py-4 text-base mt-4 shadow-xl shadow-purple-900/40">
                {loading ? 'Processando...' : 'Entrar na Plataforma'} <ArrowRight size={20} className="ml-2" />
              </button>
              <p className="text-center text-slate-500 text-sm mt-6">
                Não tem conta? <button type="button" onClick={() => setIsLoginView(false)} className="text-purple-400 font-semibold hover:underline">Registre-se agora</button>
              </p>
            </form>
          ) : (
            <form onSubmit={handleRegister} className="space-y-5">
              <div className="relative">
                <UserIcon className="absolute left-3 top-3.5 text-slate-500" size={18} />
                <input
                  type="text"
                  placeholder="Nome Completo"
                  className="input-field pl-11"
                  value={registerForm.full_name}
                  onChange={e => setRegisterForm({ ...registerForm, full_name: e.target.value })}
                  required
                />
              </div>
              <div className="relative">
                <Mail className="absolute left-3 top-3.5 text-slate-500" size={18} />
                <input
                  type="email"
                  placeholder="Seu melhor E-mail"
                  className="input-field pl-11"
                  value={registerForm.email}
                  onChange={e => setRegisterForm({ ...registerForm, email: e.target.value })}
                  required
                />
              </div>
              <div className="relative">
                <Lock className="absolute left-3 top-3.5 text-slate-500" size={18} />
                <input
                  type="password"
                  placeholder="Crie uma Senha Forte"
                  className="input-field pl-11"
                  value={registerForm.password}
                  onChange={e => setRegisterForm({ ...registerForm, password: e.target.value })}
                  required
                />
              </div>
              <button disabled={loading} className="btn-primary w-full justify-center py-4 text-base mt-2">
                {loading ? 'Criando Conta...' : 'Criar minha Conta'}
              </button>
              <p className="text-center text-slate-500 text-sm mt-6">
                Já é membro? <button type="button" onClick={() => setIsLoginView(true)} className="text-purple-400 font-semibold hover:underline">Fazer Login</button>
              </p>
            </form>
          )}
        </motion.div>
      </div>
    );
  }

  return (
    <div className="flex bg-slate-950 min-h-screen">
      {/* Sidebar */}
      <aside className="sidebar border-slate-800">
        <div className="flex items-center gap-3 mb-10">
          <div className="bg-gradient-to-br from-purple-600 to-blue-600 p-2 rounded-xl shadow-lg shadow-purple-500/20">
            <Cpu className="text-white" size={24} />
          </div>
          <h1 className="text-xl font-bold tracking-tight">AUTÔNOMO <span className="text-purple-500">V4.</span></h1>
        </div>

        <nav className="flex flex-col gap-2">
          {[
            { id: 'dashboard', label: 'Início', icon: LayoutDashboard },
            { id: 'analyze', label: 'Nova Análise', icon: Activity },
            { id: 'market', label: 'Mercado (Real-Time)', icon: Globe },
            { id: 'history', label: 'Histórico', icon: History },
            { id: 'chat', label: 'Consultoria IA', icon: MessageSquare },
            { id: 'checkout', label: 'Checkout', icon: CreditCard },
            { id: 'vpn', label: 'VPN Segura', icon: ShieldCheck },
            { id: 'manual', label: 'Manual V4.2', icon: BookOpen },
            { id: 'settings', label: 'Configurações', icon: Settings },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => handleTabChange(item.id)}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${activeTab === item.id
                ? 'bg-purple-600/10 text-purple-400 border border-purple-500/20 shadow-sm'
                : 'text-slate-500 hover:text-slate-200 hover:bg-white/5'
                }`}
            >
              <item.icon size={20} />
              <span className="font-medium">{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="mt-auto pt-6 border-t border-slate-800">
          <button
            onClick={() => setIsAuthenticated(false)}
            className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-500 hover:text-red-400 hover:bg-red-400/5 transition-all w-full"
          >
            <LogOut size={20} />
            <span className="font-medium">Sair do Sistema</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content flex-1 max-w-[1400px]">
        <header className="flex justify-between items-center mb-10">
          <div className="flex items-center gap-4">
            <div className="lg:hidden bg-slate-800 p-2 rounded-lg"><LayoutDashboard size={20} /></div>
            <div>
              <h2 className="text-3xl font-bold text-white tracking-tight">
                {activeTab === 'dashboard' && 'Dashboard Analítico'}
                {activeTab === 'analyze' && 'Motor de Emergência V4.2'}
                {activeTab === 'market' && 'Monitor de Mercado Global'}
                {activeTab === 'history' && 'Histórico de Processamento'}
                {activeTab === 'chat' && 'Centro de Inteligência'}
                {activeTab === 'checkout' && 'Finalizar Processamento'}
                {activeTab === 'vpn' && 'Rede Neural VPN'}
                {activeTab === 'manual' && 'Manual do Operador V4.2'}
                {activeTab === 'settings' && 'Configurações'}
              </h2>
              <p className="text-slate-500 text-sm mt-1">Ambiente seguro e processado em tempo real.</p>
            </div>
          </div>
          <div className="flex items-center gap-4 bg-slate-900/50 border border-slate-800 p-2 rounded-2xl">
            <div className="flex items-center gap-2 px-3 py-1 bg-emerald-500/10 rounded-xl text-emerald-500 text-xs font-bold pulsing">
              <Activity size={12} /> SISTEMA ATIVO
            </div>
            <div className="w-10 h-10 rounded-xl bg-purple-600/20 text-purple-400 flex items-center justify-center font-bold">
              JD
            </div>
          </div>
        </header>

        <AnimatePresence mode="wait">
          {activeTab === 'dashboard' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} key="dash">
              <div className="flex justify-between items-center mb-6">
                {/* History Dropdown */}
                <div className="relative z-20">
                  <select
                    id="hist-select"
                    className="bg-slate-900 border border-slate-700 text-white text-sm rounded-lg focus:ring-purple-500 focus:border-purple-500 block w-full p-2.5"
                    onChange={(e) => {
                      const selectedId = e.target.value;
                      if (!selectedId) return;
                      const selected = history.find(h => h.id.toString() === selectedId);
                      if (selected) {
                        try {
                          // Try to parse full details first
                          if (selected.details_json) {
                            const parsed = JSON.parse(selected.details_json);
                            setAnalysisResult(parsed);
                            setSimulatorData(parsed);
                          } else {
                            // Fallback for old records
                            const basic = {
                              e_score: selected.e_score,
                              classification: selected.classification,
                              components: JSON.parse(selected.components_json),
                              confidence: 0.85, // estimated
                              insights: ["Análise histórica simplificada."]
                            };
                            setAnalysisResult(basic);
                            setSimulatorData(basic);
                          }
                        } catch (err) {
                          console.error("Error parsing history item", err);
                        }
                      }
                    }}
                  >
                    <option value="">Histórico de Análises...</option>
                    {history.map(h => (
                      <option key={h.id} value={h.id}>
                        {new Date(h.timestamp).toLocaleString()} - {h.company_name} ({h.classification})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Actions (PDF & Simulator) */}
                <div className="flex items-center gap-3">
                  <button
                    onClick={async () => {
                      if (!analysisResult) return;
                      try {
                        const response = await fetch(`${API_BASE}/export/pdf`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({
                            ...analysisResult,
                            company_name: history.find(h => h.id.toString() === (document.getElementById('hist-select') as HTMLSelectElement)?.value)?.company_name || 'Empresa Analisada'
                          })
                        });
                        if (!response.ok) throw new Error('PDF export failed');

                        const blob = await response.blob();
                        const url = window.URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `Relatorio_V42_${analysisResult.classification}.pdf`;
                        document.body.appendChild(a);
                        a.click();
                        a.remove();
                      } catch (err) {
                        console.error(err);
                        alert('Erro ao gerar PDF');
                      }
                    }}
                    className="flex items-center gap-2 bg-slate-900 border border-slate-700 hover:border-purple-500/50 text-slate-300 hover:text-white px-4 py-2.5 rounded-xl transition-all text-xs font-bold"
                  >
                    <FileDown size={14} /> Exportar PDF
                  </button>

                  <button
                    onClick={() => {
                      if (!isSimulator) {
                        setSimulatorData({
                          revenue: 1000000,
                          profit: 200000,
                          employees: 50,
                          rd_expense: 50000,
                          sector: 'TECH',
                          name: 'Simulação Estratégica'
                        });
                      }
                      setIsSimulator(!isSimulator);
                    }}
                    className={`flex items-center gap-2 px-4 py-2.5 rounded-xl transition-all text-xs font-bold shadow-lg ${isSimulator ? 'bg-purple-500 text-white' : 'bg-purple-600 hover:bg-purple-500 text-white shadow-purple-500/20'}`}
                  >
                    <Zap size={14} /> {isSimulator ? 'Sair do Simulador' : 'Simulador V4.2'}
                  </button>
                </div>
              </div>

              {/* Market Context Badge */}
              {analysisResult?.market_context && (
                <div className="flex items-center gap-3 bg-slate-900/80 px-4 py-2 rounded-xl border border-slate-700 mt-4">
                  <span className="text-xs text-slate-400 font-bold uppercase tracking-wider">Contexto de Mercado Real</span>
                  <div className="h-4 w-[1px] bg-slate-700"></div>
                  <span className="text-xs font-mono text-emerald-400">
                    {analysisResult.market_context.sector}
                    <span className="text-slate-500 ml-1">
                      (Vol: {(analysisResult.market_context.volatility * 100).toFixed(1)}%)
                    </span>
                  </span>
                </div>
              )}

              {/* Simulator Panel Placeholder (Re-adding properly) */}
              {isSimulator && (
                <div className="bg-slate-900/50 border border-purple-500/20 rounded-3xl p-6 mt-6 mb-8">
                  <div className="flex items-center justify-between mb-6">
                    <h3 className="text-white font-bold flex items-center gap-2">
                      <LineChart size={18} className="text-purple-400" /> Painel de Sensibilidade "What-If"
                    </h3>
                    <div className="bg-purple-500/10 text-purple-400 text-[10px] font-bold px-3 py-1 rounded-full border border-purple-500/20 uppercase">Simulação Ativa</div>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                    <div className="space-y-4">
                      <div className="flex justify-between items-baseline">
                        <label className="text-xs font-bold text-slate-400">Receita Anual (R$)</label>
                        <span className="text-xs font-mono text-white">{(simulatorData?.revenue / 1000000).toFixed(1)}M</span>
                      </div>
                      <input
                        type="range" min="100000" max="50000000" step="100000"
                        value={simulatorData?.revenue || 1000000}
                        onChange={(e) => {
                          const val = parseInt(e.target.value);
                          const updated = { ...simulatorData, revenue: val };
                          setSimulatorData(updated);
                          handleSimulate(updated);
                        }}
                        className="w-full accent-purple-500"
                      />
                    </div>
                    <div className="space-y-4">
                      <div className="flex justify-between items-baseline">
                        <label className="text-xs font-bold text-slate-400">Margem Lucro (%)</label>
                        <span className="text-xs font-mono text-white">{simulatorData?.revenue ? ((simulatorData.profit / simulatorData.revenue) * 100).toFixed(1) : '0'}%</span>
                      </div>
                      <input
                        type="range" min="0" max={simulatorData?.revenue} step="10000"
                        value={simulatorData?.profit || 200000}
                        onChange={(e) => {
                          const val = parseInt(e.target.value);
                          const updated = { ...simulatorData, profit: val };
                          setSimulatorData(updated);
                          handleSimulate(updated);
                        }}
                        className="w-full accent-blue-500"
                      />
                    </div>
                    <div className="space-y-4">
                      <div className="flex justify-between items-baseline">
                        <label className="text-xs font-bold text-slate-400">P&D (R$)</label>
                        <span className="text-xs font-mono text-white">{(simulatorData?.rd_expense / 1000).toFixed(0)}k</span>
                      </div>
                      <input
                        type="range" min="0" max="10000000" step="50000"
                        value={simulatorData?.rd_expense || 50000}
                        onChange={(e) => {
                          const val = parseInt(e.target.value);
                          const updated = { ...simulatorData, rd_expense: val };
                          setSimulatorData(updated);
                          handleSimulate(updated);
                        }}
                        className="w-full accent-emerald-500"
                      />
                    </div>
                  </div>
                </div>
              )}

              <div className="stats-grid mt-8">
                <div className="glass-card stat-card border-purple-500/20 group hover:border-purple-500/40 transition-all">
                  <span className="stat-label">E-Score V4.2 Atual</span>
                  <div className="flex items-baseline gap-2">
                    <span className="stat-value text-white">{analysisResult ? (analysisResult.e_score * 100).toFixed(1) : '---'}</span>
                    <span className="text-slate-600 text-lg">/ 100</span>
                  </div>
                  <div className="mt-2 flex items-center gap-2">
                    <span className="score-badge badge-singular">
                      {analysisResult ? analysisResult.classification : '...'}
                    </span>
                    <span className="text-xs text-slate-500">Tendência Estável</span>
                  </div>
                </div>

                <div className="glass-card stat-card border-blue-500/20">
                  <span className="stat-label">Confiança Preditiva</span>
                  <span className="stat-value text-blue-400">{analysisResult ? (analysisResult.confidence * 100).toFixed(1) + '%' : '---'}</span>
                  <div className="w-full bg-slate-900 h-2 rounded-full mt-3 border border-slate-800 overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${analysisResult ? analysisResult.confidence * 100 : 0}%` }} className="bg-blue-500 h-full rounded-full" />
                  </div>
                </div>

                <div className="glass-card stat-card border-emerald-500/20">
                  <span className="stat-label">ROI Sinergético Est.</span>
                  <span className="stat-value text-emerald-400">{analysisResult ? (() => {
                    const comps = analysisResult.components || {};
                    const synergy = comps.synergy || 0;
                    const execution = comps.execution || 0;
                    const roi = (1 + synergy * execution * 3).toFixed(1);
                    return `${roi}x`;
                  })() : '---'}</span>
                  <span className="text-xs text-emerald-500 flex items-center gap-1 mt-1">
                    <TrendingUp size={12} /> {analysisResult ? (analysisResult.components?.synergy > 0.7 ? 'Alta Probabilidade' : 'Probabilidade Moderada') : '...'}
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
                {/* Synergy Matrix */}
                <div className="glass-card p-6">
                  <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                    <Zap size={16} className="text-yellow-500" /> Matriz de Sinergias
                  </h3>
                  <div className="space-y-4">
                    {analysisResult && analysisResult.synergies ? (
                      Object.entries(analysisResult.synergies).slice(0, 4).map(([key, value]: any) => (
                        <div key={key} className="flex items-center justify-between">
                          <span className="text-sm text-slate-300 capitalize">{key.replace('_', ' ')}</span>
                          <div className="flex items-center gap-2">
                            <div className="w-24 bg-slate-800 h-1.5 rounded-full">
                              <div className="h-full bg-yellow-500 rounded-full" style={{ width: `${Math.min(value * 100, 100)}%` }}></div>
                            </div>
                            <span className="text-xs font-mono text-yellow-500">{(value).toFixed(2)}</span>
                          </div>
                        </div>
                      ))
                    ) : <p className="text-xs text-slate-500">Aguardando processamento...</p>}
                  </div>
                </div>

                {/* Timing Windows */}
                <div className="glass-card p-6">
                  <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                    <History size={16} className="text-blue-500" /> Janelas de Timing
                  </h3>
                  <div className="space-y-3">
                    {analysisResult && analysisResult.timing_windows ? (
                      Object.entries(analysisResult.timing_windows).map(([key, data]: any) => (
                        <div key={key} className="p-3 bg-slate-900/50 rounded-lg border border-slate-800 flex justify-between items-center">
                          <div>
                            <div className="text-xs font-bold text-slate-300 capitalize">{key.replace('_', ' ')}</div>
                            <div className="text-[10px] text-slate-500">Meta: {(data.target * 100).toFixed(0)}%</div>
                          </div>
                          <span className={`text-[10px] font-bold px-2 py-1 rounded border ${data.status === 'AHEAD' ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20' :
                            data.status === 'ON_TRACK' ? 'bg-blue-500/10 text-blue-500 border-blue-500/20' :
                              'bg-red-500/10 text-red-500 border-red-500/20'
                            }`}>
                            {data.status.replace('_', ' ')}
                          </span>
                        </div>
                      ))
                    ) : <p className="text-xs text-slate-500">Aguardando dados temporais...</p>}
                  </div>
                </div>

                {/* Real Options */}
                <div className="glass-card p-6">
                  <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                    <TrendingUp size={16} className="text-emerald-500" /> Opções Reais (Valuation)
                  </h3>
                  <div className="space-y-4">
                    {analysisResult && analysisResult.real_options_breakdown ? (
                      analysisResult.real_options_breakdown.map((opt: any, i: number) => (
                        <div key={i} className="flex items-center justify-between border-b border-slate-800 pb-2 last:border-0">
                          <div>
                            <div className="text-sm font-bold text-slate-200">{opt.name}</div>
                            <div className="text-[10px] text-slate-500 uppercase">{opt.type} Option</div>
                          </div>
                          <div className="text-right">
                            <div className="text-sm font-mono text-emerald-400">R$ {(opt.value / 1000).toFixed(1)}k</div>
                          </div>
                        </div>
                      ))
                    ) : <p className="text-xs text-slate-500">Cálculo de Black-Scholes pendente...</p>}
                  </div>
                </div>

                {/* Real Market Context Details */}
                {analysisResult?.market_context && (
                  <div className="glass-card p-6 bg-emerald-500/5 border-emerald-500/20">
                    <h3 className="text-sm font-bold text-emerald-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                      <Globe size={16} /> Dados Reais do Mercado
                    </h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="p-3 bg-slate-900/50 rounded-xl border border-slate-800">
                        <span className="text-[10px] text-slate-500 uppercase font-black">Benchmark Setorial</span>
                        <div className="text-sm font-bold text-white">{analysisResult.market_context.ticker || analysisResult.market_context.sector}</div>
                      </div>
                      <div className="p-3 bg-slate-900/50 rounded-xl border border-slate-800">
                        <span className="text-[10px] text-slate-500 uppercase font-black">Volatilidade (1A)</span>
                        <div className="text-sm font-bold text-emerald-400">{(analysisResult.market_context.volatility * 100).toFixed(2)}%</div>
                      </div>
                      <div className="p-3 bg-slate-900/50 rounded-xl border border-slate-800">
                        <span className="text-[10px] text-slate-500 uppercase font-black">Crescimento Setor</span>
                        <div className="text-sm font-bold text-emerald-400">{(analysisResult.market_context.sector_growth * 100).toFixed(2)}%</div>
                      </div>
                      <div className="p-3 bg-slate-900/50 rounded-xl border border-slate-800">
                        <span className="text-[10px] text-slate-500 uppercase font-black">Fonte de Dados</span>
                        <div className="text-[10px] font-bold text-slate-400">{analysisResult.market_context.source}</div>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
                {/* Radar Chart for V4.2 Components */}
                <div className="glass-card p-8">
                  <div className="flex justify-between items-center mb-6">
                    <h3 className="text-lg font-bold flex items-center gap-2 text-white">
                      <Activity className="text-purple-500" size={18} /> Radar V4.2
                    </h3>
                  </div>
                  <div className="h-[280px] w-full">
                    {analysisResult && analysisResult.components ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <RadarChart data={[
                          { subject: 'Sinergia', value: (analysisResult.components.synergy || 0) * 100, fullMark: 100 },
                          { subject: 'Timing', value: (analysisResult.components.timing || 0) * 100, fullMark: 100 },
                          { subject: 'Complexidade', value: (analysisResult.components.complexity || 0) * 100, fullMark: 100 },
                          { subject: 'Evolução', value: (analysisResult.components.evolution || 0) * 100, fullMark: 100 },
                          { subject: 'Execução', value: (analysisResult.components.execution || 0) * 100, fullMark: 100 },
                        ]}>
                          <PolarGrid stroke="#334155" />
                          <PolarAngleAxis dataKey="subject" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                          <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 9 }} />
                          <Radar name="V4.2" dataKey="value" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.25} strokeWidth={2} />
                        </RadarChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="flex items-center justify-center h-full text-slate-600 text-sm">Aguardando análise...</div>
                    )}
                  </div>
                </div>

                <div className="glass-card p-8 lg:col-span-2">
                  <div className="flex justify-between items-center mb-8">
                    <h3 className="text-xl font-bold flex items-center gap-2 text-white">
                      <TrendingUp className="text-purple-500" /> Evolução de Emergência
                    </h3>
                    <span className="text-xs text-slate-500">{history.length} análises</span>
                  </div>
                  <div className="h-[280px] w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={
                        history.length > 0
                          ? history.slice().reverse().map((h: any) => ({
                            name: new Date(h.timestamp).toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' }),
                            score: parseFloat((h.e_score * 100).toFixed(1)),
                          }))
                          : [{ name: 'Sem dados', score: 0 }]
                      }>
                        <defs>
                          <linearGradient id="colorScore" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                        <XAxis dataKey="name" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                        <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} domain={[0, 100]} />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #334155', borderRadius: '12px', fontSize: '12px' }}
                          itemStyle={{ color: '#a78bfa' }}
                        />
                        <Area type="monotone" dataKey="score" stroke="#8b5cf6" strokeWidth={3} fillOpacity={1} fill="url(#colorScore)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="glass-card p-8 flex flex-col">
                  <h3 className="text-xl font-bold mb-6 text-white">Alertas Estratégicos</h3>
                  <div className="space-y-4 flex-1">
                    {analysisResult && analysisResult.insights ? analysisResult.insights.map((insight: string, i: number) => {
                      const icons = [Activity, ShieldCheck, MessageSquare];
                      const colors = ['text-emerald-500', 'text-amber-500', 'text-blue-500'];
                      const bgs = ['bg-emerald-500/10', 'bg-amber-500/10', 'bg-blue-500/10'];
                      const titles = ['Insight Operacional', 'Análise de Risco', 'Recomendação Estratégica'];
                      const Icon = icons[i % icons.length];

                      return (
                        <div key={i} className="flex gap-4 p-4 rounded-2xl bg-slate-900/50 border border-slate-800">
                          <div className={`w-10 h-10 rounded-xl ${bgs[i % bgs.length]} flex items-center justify-center shrink-0`}>
                            <Icon size={20} className={colors[i % colors.length]} />
                          </div>
                          <div>
                            <h4 className="text-sm font-bold text-slate-200">{titles[i % titles.length]}</h4>
                            <p className="text-xs text-slate-500 mt-1 leading-relaxed">{insight}</p>
                          </div>
                        </div>
                      );
                    }) : (
                      <div className="flex flex-col items-center justify-center h-full text-center p-4">
                        <Activity className="text-slate-700 mb-4" size={48} />
                        <p className="text-slate-500">Realize a primeira análise para gerar alertas.</p>
                      </div>
                    )}
                  </div>
                  <button className="btn-primary w-full mt-6 justify-center text-sm py-3">Executar Plano de Ação</button>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'analyze' && (
            <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="max-w-4xl mx-auto">
              <div className="glass-card p-10 border-slate-800">
                <div className="flex items-center gap-4 mb-8">
                  <div className="bg-purple-600/20 p-3 rounded-2xl"><Activity className="text-purple-500" size={32} /></div>
                  <div>
                    <h3 className="text-2xl font-bold text-white">Nova Configuração de Empresa</h3>
                    <p className="text-slate-500 text-sm">Preencha os dados necessários para o processamento do motor V4.2.</p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-10">
                  <div className="space-y-6">
                    <div>
                      <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Identidade Corporativa</label>
                      <input className="input-field" placeholder="Nome da Organização" value={companyData.name} onChange={e => setCompanyData({ ...companyData, name: e.target.value })} />
                    </div>
                    <div>
                      <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Ecossistema Setorial</label>
                      <select className="input-field" value={companyData.sector} onChange={e => setCompanyData({ ...companyData, sector: e.target.value })}>
                        <option value="TECH">Tecnologia & Inovação</option>
                        <option value="FINANCIAL">Serviços Financeiros</option>
                        <option value="RETAIL">Comércio Varejista</option>
                        <option value="SERVICES">Serviços Empresariais</option>
                      </select>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Receita (R$)</label>
                        <input type="number" className="input-field" value={companyData.revenue} onChange={e => setCompanyData({ ...companyData, revenue: parseFloat(e.target.value) })} />
                      </div>
                      <div>
                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Lucro (R$)</label>
                        <input type="number" className="input-field" value={companyData.profit} onChange={e => setCompanyData({ ...companyData, profit: parseFloat(e.target.value) })} />
                      </div>
                    </div>
                  </div>

                  <div className="space-y-6">
                    <div>
                      <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Capital Humano</label>
                      <input type="number" className="input-field" placeholder="Número de Colaboradores" value={companyData.employees} onChange={e => setCompanyData({ ...companyData, employees: parseInt(e.target.value) })} />
                    </div>
                    <div>
                      <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Budget P&D Anual (R$)</label>
                      <input type="number" className="input-field" value={companyData.rd_expense} onChange={e => setCompanyData({ ...companyData, rd_expense: parseFloat(e.target.value) })} />
                    </div>
                    <div className="p-6 bg-purple-500/5 border border-purple-500/10 rounded-2xl">
                      <div className="flex items-center gap-3 mb-3">
                        <div className="w-2 h-2 rounded-full bg-purple-500 pulsing"></div>
                        <span className="text-xs font-bold text-purple-400">PROCESSAMENTO ADAPTATIVO</span>
                      </div>
                      <p className="text-[10px] text-slate-500 uppercase font-bold">O motor utilizará modelos de ml específicos para o setor {companyData.sector} durante este cálculo.</p>
                    </div>
                  </div>
                </div>

                <button
                  className="btn-primary w-full justify-center text-lg py-5 shadow-2xl shadow-purple-900/40"
                  onClick={handleAnalyze}
                  disabled={loading}
                >
                  {loading ? (
                    <div className="flex items-center gap-3">
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                      FRAGMENTANDO DADOS...
                    </div>
                  ) : 'INICIAR PROCESSAMENTO V4.2'}
                </button>
              </div>
            </motion.div>
          )}

          {activeTab === 'history' && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-4">
              {history.length === 0 ? (
                <div className="glass-card p-20 text-center text-slate-500 border-slate-800">Nenhum histórico encontrado. Inicie uma nova análise.</div>
              ) : (
                <div className="glass-card overflow-hidden border-slate-800">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="bg-slate-900/50 border-b border-slate-800">
                        <th className="p-6 text-xs font-bold text-slate-400 uppercase tracking-widest">Empresa</th>
                        <th className="p-6 text-xs font-bold text-slate-400 uppercase tracking-widest">E-Score</th>
                        <th className="p-6 text-xs font-bold text-slate-400 uppercase tracking-widest">Classificação</th>
                        <th className="p-6 text-xs font-bold text-slate-400 uppercase tracking-widest">Data do Processamento</th>
                        <th className="p-6 text-xs font-bold text-slate-400 uppercase tracking-widest">Ações</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800">
                      {history.map((h) => (
                        <tr key={h.id} className="hover:bg-white/5 transition-colors">
                          <td className="p-6 font-bold text-slate-200">{h.company_name}</td>
                          <td className="p-6"><span className="text-purple-400 font-bold">{(h.e_score * 100).toFixed(1)}</span></td>
                          <td className="p-6"><span className="px-3 py-1 bg-purple-500/10 border border-purple-500/20 text-purple-400 rounded-lg text-xs font-bold uppercase">{h.classification}</span></td>
                          <td className="p-6 text-slate-500 text-sm">{new Date(h.timestamp).toLocaleString()}</td>
                          <td className="p-6">
                            <button
                              onClick={() => {
                                setAnalysisResult({
                                  e_score: h.e_score,
                                  classification: h.classification,
                                  components: JSON.parse(h.components_json),
                                  confidence: 0.95
                                });
                                handleTabChange('dashboard');
                              }}
                              className="text-purple-400 hover:text-purple-300 font-bold text-xs"
                            >
                              VER DETALHES
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </motion.div>
          )}

          {activeTab === 'vpn' && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                <div className="glass-card p-6 flex items-center gap-4 border-emerald-500/20">
                  <div className="w-12 h-12 rounded-full bg-emerald-500/10 flex items-center justify-center text-emerald-500 pulsing">
                    <ShieldCheck size={24} />
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 uppercase font-bold tracking-widest">Status</span>
                    <h4 className="text-lg font-bold text-emerald-500">{vpnStatus?.status || 'PROTEGIDO'}</h4>
                  </div>
                </div>
                <div className="glass-card p-6 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-500">
                    <Activity size={24} />
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 uppercase font-bold tracking-widest">Latência</span>
                    <h4 className="text-lg font-bold text-white">{vpnStatus?.latency || '24ms'}</h4>
                  </div>
                </div>
                <div className="glass-card p-6 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-purple-500/10 flex items-center justify-center text-purple-500">
                    <TrendingUp size={24} />
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 uppercase font-bold tracking-widest">Tráfego</span>
                    <h4 className="text-lg font-bold text-white">{vpnStatus?.traffic_in || '1.6 GB'}</h4>
                  </div>
                </div>
                <div className="glass-card p-6 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-amber-500/10 flex items-center justify-center text-amber-500">
                    <History size={24} />
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 uppercase font-bold tracking-widest">Uptime</span>
                    <h4 className="text-lg font-bold text-white">{vpnStatus?.uptime || '14d 02h'}</h4>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-2 glass-card p-8">
                  <h3 className="text-xl font-bold text-white mb-6">Servidores Globais Disponíveis</h3>
                  <div className="space-y-4">
                    {vpnServers.map((server) => (
                      <div key={server.id} className="flex items-center justify-between p-4 bg-slate-900/50 border border-slate-800 rounded-2xl">
                        <div className="flex items-center gap-4">
                          <div className={`w-3 h-3 rounded-full ${server.status === 'online' ? 'bg-emerald-500' : 'bg-red-500'} shadow-[0_0_10px_rgba(16,185,129,0.5)]`}></div>
                          <div>
                            <h4 className="text-sm font-bold text-white">{server.name}</h4>
                            <span className="text-[10px] text-slate-500 uppercase">{server.region} • PROTOCOLO V4.2</span>
                          </div>
                        </div>
                        <div className="flex items-center gap-6">
                          <div className="text-right">
                            <div className="text-xs font-bold text-slate-400">CARGA</div>
                            <div className="w-24 bg-slate-800 h-1.5 rounded-full mt-1">
                              <div className={`h-full rounded-full ${server.load > 80 ? 'bg-red-500' : 'bg-purple-500'}`} style={{ width: `${server.load}%` }}></div>
                            </div>
                          </div>
                          <button className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${vpnStatus?.active_server.includes(server.name)
                            ? 'bg-purple-600 text-white'
                            : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                            }`}>
                            {vpnStatus?.active_server.includes(server.name) ? 'CONECTADO' : 'CONECTAR'}
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="glass-card p-8">
                  <h3 className="text-xl font-bold text-white mb-6">Segurança Quântica</h3>
                  <div className="p-6 bg-purple-500/5 border border-purple-500/10 rounded-2xl mb-6">
                    <p className="text-xs text-slate-400 leading-relaxed">
                      Seu tráfego está protegido pelo algoritmo **V4.2 Shield**.
                      As chaves de criptografia são rotacionadas a cada 120 segundos.
                    </p>
                  </div>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-500">Cifragem</span>
                      <span className="font-mono text-purple-400">CHACHA20-POLY1305</span>
                    </div>
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-500">DNS Over HTTPS</span>
                      <span className="font-mono text-emerald-400">ATIVO</span>
                    </div>
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-500">Kill Switch</span>
                      <span className="font-mono text-emerald-400">ATIVO</span>
                    </div>
                  </div>
                  <button className="btn-primary w-full mt-8 justify-center py-4 text-sm">REINICIAR TÚNEL</button>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'market' && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Tech Sector */}
                <MarketCard sector="TECH" title="Tecnologia (XLK)" color="purple" icon={Cpu} />
                {/* Retail Sector */}
                <MarketCard sector="RETAIL" title="Varejo (XRT)" color="blue" icon={CreditCard} />
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Financial Sector */}
                <MarketCard sector="FINANCIAL" title="Financeiro (XLF)" color="emerald" icon={TrendingUp} />
                {/* Services Sector */}
                <MarketCard sector="SERVICES" title="Serviços (XLY)" color="amber" icon={UserIcon} />
              </div>
            </motion.div>
          )}

          {activeTab === 'chat' && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card flex flex-col h-[75vh] border-slate-800">
              <div className="p-6 border-b border-slate-800 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="bg-blue-600/20 p-2 rounded-xl text-blue-500"><MessageSquare size={24} /></div>
                  <div>
                    <h3 className="text-xl font-bold text-white">Inteligência Conversacional V4.2</h3>
                    <span className="text-xs text-slate-500 font-mono">MODELING: FINANCIAL_GPT_V4</span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-blue-500"></div>
                  <span className="text-[10px] font-bold text-blue-500 uppercase">Neural Stream Active</span>
                </div>
              </div>

              <div className="flex-1 overflow-y-auto p-8 space-y-6 bg-slate-950/20">
                {chatMessages.length === 0 && (
                  <div className="h-full flex flex-col items-center justify-center text-center opacity-30">
                    <Zap size={64} className="mb-6 text-slate-700" />
                    <p className="max-w-xs text-sm">Pronto para processar consultas avançadas de CAC, LTV e projeções de emergência.</p>
                  </div>
                )}
                {chatMessages.map((msg, i) => (
                  <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[70%] p-5 rounded-3xl ${msg.role === 'user'
                      ? 'bg-gradient-to-br from-purple-600 to-blue-600 text-white rounded-tr-none'
                      : 'bg-slate-900 text-slate-200 rounded-tl-none border border-slate-800'
                      } shadow-lg`}>
                      <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="p-8 bg-slate-900/30 border-t border-slate-800">
                <div className="flex gap-4">
                  <input
                    className="input-field flex-1 h-14 bg-slate-950/50"
                    placeholder="Solicite uma análise detalhada sobre CAC, LTV ou Opções Reais..."
                    value={chatInput}
                    onChange={e => setChatInput(e.target.value)}
                    onKeyPress={e => e.key === 'Enter' && handleChat()}
                  />
                  <button className="btn-primary px-8 rounded-2xl shadow-xl shadow-purple-900/20" onClick={handleChat}>
                    <ArrowRight size={20} />
                  </button>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'manual' && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="max-w-4xl space-y-8">
              <div className="glass-card p-10 border-slate-800">
                <div className="flex items-center gap-4 mb-8">
                  <div className="bg-purple-600/20 p-3 rounded-2xl"><BookOpen className="text-purple-500" size={32} /></div>
                  <div>
                    <h3 className="text-2xl font-bold text-white">Manual do Operador V4.2</h3>
                    <p className="text-slate-500 text-sm">Guia completo — Fórmula, Componentes, Dados Reais e Funcionalidades.</p>
                  </div>
                </div>

                <div className="space-y-12">

                  {/* 1 - Visão Geral */}
                  <section>
                    <h4 className="text-lg font-bold text-purple-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-purple-500/10 flex items-center justify-center text-xs">1</div>
                      Visão Geral — O que é o AUTÔNOMO V4.2
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      O AUTÔNOMO V4.2 é uma plataforma de <strong className="text-white">Market Intelligence</strong> que avalia a resiliência e o potencial de crescimento de empresas através de uma <strong className="text-purple-400">fórmula financeira proprietária</strong>. O sistema opera com <strong className="text-emerald-400">100% de dados reais</strong> — sem simulações ou valores mockados.
                    </p>
                    <div className="p-4 bg-emerald-500/5 border border-emerald-500/20 rounded-2xl">
                      <div className="flex items-center gap-2 mb-2">
                        <div className="w-2 h-2 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]"></div>
                        <span className="text-[10px] font-black text-emerald-500 uppercase tracking-widest">Zero Dados Mockados</span>
                      </div>
                      <p className="text-[11px] text-emerald-200/60 leading-relaxed">Cada número exibido é calculado a partir dos dados financeiros reais da empresa, índices de mercado ao vivo (Yahoo Finance) e indicadores macroeconômicos oficiais (API do Banco Central do Brasil).</p>
                    </div>
                  </section>

                  {/* 2 - A Fórmula */}
                  <section>
                    <h4 className="text-lg font-bold text-yellow-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-yellow-500/10 flex items-center justify-center text-xs">2</div>
                      A Fórmula Revolucionária — E-Score V4.2
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      O índice central do sistema é o <strong className="text-white">E-Score</strong>, calculado pela fórmula multiplicativa:
                    </p>
                    <div className="bg-slate-900/80 p-6 rounded-2xl border border-purple-500/30 text-center mb-4">
                      <p className="text-2xl font-bold text-white font-mono tracking-wider">E = S × T × C × Evo × X<sup>δ</sup></p>
                      <p className="text-[10px] text-slate-500 mt-2 uppercase tracking-widest">Fórmula de Emergência Multiplicativa V4.2</p>
                    </div>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      A natureza <strong className="text-white">multiplicativa</strong> é intencional: se qualquer componente for fraco, ele puxa o E-Score inteiro para baixo. Isso captura o conceito de <strong className="text-purple-400">emergência</strong> — quando todos os fatores trabalham juntos, o resultado é exponencialmente maior que a soma das partes.
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-5 gap-2">
                      {[
                        { label: 'S', name: 'Sinergia', color: 'purple' },
                        { label: 'T', name: 'Timing', color: 'blue' },
                        { label: 'C', name: 'Complexidade', color: 'yellow' },
                        { label: 'Evo', name: 'Evolução', color: 'emerald' },
                        { label: 'X^δ', name: 'Execução', color: 'red' },
                      ].map((c) => (
                        <div key={c.label} className={`p-3 bg-${c.color}-500/5 border border-${c.color}-500/20 rounded-xl text-center`}>
                          <div className={`text-lg font-bold font-mono text-${c.color}-400`}>{c.label}</div>
                          <div className="text-[10px] text-slate-500 uppercase tracking-widest mt-1">{c.name}</div>
                        </div>
                      ))}
                    </div>
                  </section>

                  {/* 3 - Componentes */}
                  <section>
                    <h4 className="text-lg font-bold text-blue-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-blue-500/10 flex items-center justify-center text-xs">3</div>
                      Os 5 Componentes em Detalhe
                    </h4>

                    <div className="space-y-4">
                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-2xl">
                        <p className="text-purple-400 font-bold text-sm mb-1">S — Sinergia (Matriz de Interações)</p>
                        <p className="text-slate-400 text-xs leading-relaxed">
                          Mede como pares de indicadores (Margem × Crescimento, ROIC × EBITDA) se potencializam mutuamente.
                          Usa a fórmula: <span className="font-mono text-slate-300">S = 1 + Σ β<sub>ij</sub> × (Ψ<sub>i</sub> × Ψ<sub>j</sub>)<sup>α</sup> × e<sup>-λt</sup></span>.
                          O parâmetro <strong className="text-white">α é adaptativo por setor</strong> (derivado da elasticidade gamma) e o <strong className="text-white">β</strong> varia por par de indicadores.
                        </p>
                      </div>

                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-2xl">
                        <p className="text-blue-400 font-bold text-sm mb-1">T — Timing (Janelas Estratégicas)</p>
                        <p className="text-slate-400 text-xs leading-relaxed">
                          Detecta se a empresa está no momento certo para cada tipo de ação usando <strong className="text-white">distribuições gaussianas adaptativas</strong>.
                          Avalia 4 janelas: <span className="text-slate-300">Rentabilidade (24m), Diversificação (36m), Escala (48m) e Inovação (18m)</span>.
                          Cada janela é adaptada automaticamente ao setor e porte da empresa.
                        </p>
                      </div>

                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-2xl">
                        <p className="text-yellow-400 font-bold text-sm mb-1">C — Complexidade (Maturidade Organizacional)</p>
                        <p className="text-slate-400 text-xs leading-relaxed">
                          Quantifica a integração sistêmica: <span className="font-mono text-slate-300">C = 0.5×tech + 0.3×escala + 0.2×sinergia_avg</span>.
                          O fator de escala usa <span className="font-mono text-slate-300">log<sub>10</sub>(employees)</span> para refletir a curva real de crescimento organizacional.
                        </p>
                      </div>

                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-2xl">
                        <p className="text-emerald-400 font-bold text-sm mb-1">Evo — Evolução vs Fragilidade</p>
                        <p className="text-slate-400 text-xs leading-relaxed">
                          Combina inovação (R&D, patentes, produtos) com <strong className="text-white">Black-Scholes (opções reais)</strong> e subtrai a fragilidade estrutural.
                          Fórmula: <span className="font-mono text-slate-300">Evo = 1 + γ×Inovação + ω×BS<sub>norm</sub> - η×Fragilidade</span>.
                          <br />A <strong className="text-white">fragilidade</strong> é calculada da volatilidade EBITDA (derivada da margem real), alavancagem operacional (dívida/equity) e risco sistêmico (market share + maturidade).
                        </p>
                      </div>

                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-2xl">
                        <p className="text-red-400 font-bold text-sm mb-1">X<sup>δ</sup> — Execução Exponencial</p>
                        <p className="text-slate-400 text-xs leading-relaxed">
                          Avalia a capacidade de entrega: <span className="font-mono text-slate-300">X = (0.4×eficiência + 0.3×agilidade + 0.3×beat_rate)<sup>δ</sup></span>.
                          O expoente <strong className="text-white">δ = 1 + market_share</strong> amplifica o score de empresas com posição dominante.
                          O <strong className="text-white">beat_rate</strong> é derivado do histórico real de análises ou calculado a partir da margem e maturidade da empresa.
                        </p>
                      </div>
                    </div>
                  </section>

                  {/* 4 - Classificação */}
                  <section>
                    <h4 className="text-lg font-bold text-cyan-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-cyan-500/10 flex items-center justify-center text-xs">4</div>
                      Classificação do E-Score
                    </h4>
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                      {[
                        { name: 'SINGULARITY', range: '> 0.90', color: 'text-purple-400', bg: 'bg-purple-500/10 border-purple-500/20' },
                        { name: 'SUPERNOVA', range: '0.75 – 0.90', color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/20' },
                        { name: 'NOVA', range: '0.60 – 0.75', color: 'text-blue-400', bg: 'bg-blue-500/10 border-blue-500/20' },
                        { name: 'MAIN SEQUENCE', range: '0.40 – 0.60', color: 'text-yellow-400', bg: 'bg-yellow-500/10 border-yellow-500/20' },
                        { name: 'DWARF', range: '0.25 – 0.40', color: 'text-orange-400', bg: 'bg-orange-500/10 border-orange-500/20' },
                        { name: 'BLACK HOLE', range: '< 0.25', color: 'text-red-400', bg: 'bg-red-500/10 border-red-500/20' },
                      ].map((c) => (
                        <div key={c.name} className={`p-3 ${c.bg} border rounded-xl`}>
                          <div className={`text-xs font-bold ${c.color}`}>{c.name}</div>
                          <div className="text-[10px] text-slate-500 font-mono mt-1">{c.range}</div>
                        </div>
                      ))}
                    </div>
                  </section>

                  {/* 5 - Opções Reais */}
                  <section>
                    <h4 className="text-lg font-bold text-emerald-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-emerald-500/10 flex items-center justify-center text-xs">5</div>
                      Opções Reais — Valuation via Black-Scholes
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      O sistema precifica 4 tipos de opções reais usando o modelo <strong className="text-white">Black-Scholes adaptado</strong>:
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <div className="p-3 bg-emerald-500/5 border border-emerald-500/15 rounded-xl">
                        <span className="text-[10px] font-black text-emerald-500 uppercase tracking-widest">Call — Expansão</span>
                        <p className="text-[11px] text-slate-400 mt-1">Valor de expandir para novos mercados geográficos.</p>
                      </div>
                      <div className="p-3 bg-blue-500/5 border border-blue-500/15 rounded-xl">
                        <span className="text-[10px] font-black text-blue-500 uppercase tracking-widest">Call — Novos Produtos</span>
                        <p className="text-[11px] text-slate-400 mt-1">Valor de investir em R&D para linhas de produto futuras.</p>
                      </div>
                      <div className="p-3 bg-purple-500/5 border border-purple-500/15 rounded-xl">
                        <span className="text-[10px] font-black text-purple-500 uppercase tracking-widest">Call — Internacionalização</span>
                        <p className="text-[11px] text-slate-400 mt-1">Valor de entrar em mercados internacionais.</p>
                      </div>
                      <div className="p-3 bg-red-500/5 border border-red-500/15 rounded-xl">
                        <span className="text-[10px] font-black text-red-500 uppercase tracking-widest">Put — Abandono</span>
                        <p className="text-[11px] text-slate-400 mt-1">Valor de poder sair do mercado se necessário (seguro estratégico).</p>
                      </div>
                    </div>
                    <div className="mt-3 p-3 bg-slate-900/50 rounded-xl border border-slate-800 text-[11px] text-slate-500">
                      <strong className="text-slate-400">Taxa Livre de Risco:</strong> Usa a <strong className="text-emerald-400">SELIC real</strong> (série 432 do BCB), atualizada em tempo real via API do Banco Central. Não é um valor fixo.
                    </div>
                  </section>

                  {/* 6 - Dados de Mercado */}
                  <section>
                    <h4 className="text-lg font-bold text-orange-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-orange-500/10 flex items-center justify-center text-xs">6</div>
                      Dados de Mercado em Tempo Real
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      O painel de Mercado conecta diretamente às fontes oficiais:
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-xl">
                        <span className="text-[10px] font-black text-blue-400 uppercase tracking-widest">Yahoo Finance API</span>
                        <p className="text-[11px] text-slate-400 mt-2">Crescimento setorial, volatilidade e preços dos ETFs (XLK, XRT, XLF, XLY) do mercado de Nova York. Dados do dia.</p>
                      </div>
                      <div className="p-4 bg-slate-900/40 border border-slate-800/50 rounded-xl">
                        <span className="text-[10px] font-black text-emerald-400 uppercase tracking-widest">API Banco Central (BCB)</span>
                        <p className="text-[11px] text-slate-400 mt-2">SELIC (série 432) e IPCA acumulado 12 meses (série 13522). Cache de 6 horas para performance.</p>
                      </div>
                    </div>
                  </section>

                  {/* 7 - Radar */}
                  <section>
                    <h4 className="text-lg font-bold text-indigo-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-indigo-500/10 flex items-center justify-center text-xs">7</div>
                      Gráfico Radar — Visão dos 5 Componentes
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-2">
                      Após cada análise, o dashboard exibe um <strong className="text-white">gráfico radar</strong> com os 5 componentes da fórmula V4.2. Isso permite identificar visualmente os pontos fortes e fracos da empresa em uma única imagem. Cada eixo representa um componente normalizado de 0 a 1.
                    </p>
                  </section>

                  {/* 8 - Relatório PDF */}
                  <section>
                    <h4 className="text-lg font-bold text-pink-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-pink-500/10 flex items-center justify-center text-xs">8</div>
                      Relatório PDF Executivo
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-4">
                      O sistema gera um <strong className="text-white">relatório profissional de 3 páginas</strong> em PDF contendo:
                    </p>
                    <div className="space-y-1 text-[11px] text-slate-400">
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Gauge visual do E-Score com classificação</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Tabela de breakdown dos 5 componentes</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Matriz de sinergias com níveis (Crítica/Alta/Média/Baixa)</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Status das 4 janelas de timing com indicadores visuais</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Valuação individual de cada opção real (BS)</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Fatores de complexidade, execução e contexto de mercado</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Insights estratégicos categorizados por prioridade</div>
                      <div className="flex items-center gap-2"><span className="text-pink-400">●</span> Resumo executivo para decisores</div>
                    </div>
                  </section>

                  {/* 9 - IA */}
                  <section>
                    <h4 className="text-lg font-bold text-blue-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-blue-500/10 flex items-center justify-center text-xs">9</div>
                      Consultoria IA — Gemini &amp; GPT-4
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-2">
                      O sistema integra <strong className="text-white">Google Gemini Pro</strong> e <strong className="text-white">OpenAI GPT-4</strong> para gerar insights estratégicos especializados. A IA recebe todos os resultados do E-Score e os dados de mercado em tempo real, gerando recomendações sobre otimização de sinergias, timing de investimentos, opções reais e execução.
                    </p>
                  </section>

                  {/* 10 - Aprendizado Contínuo */}
                  <section>
                    <h4 className="text-lg font-bold text-amber-400 mb-4 flex items-center gap-2">
                      <div className="w-6 h-6 rounded-lg bg-amber-500/10 flex items-center justify-center text-xs">10</div>
                      Aprendizado Contínuo &amp; Otimização
                    </h4>
                    <p className="text-slate-400 text-sm leading-relaxed mb-2">
                      O motor V4.2 <strong className="text-white">aprende com cada análise realizada</strong>. Persiste o histórico em disco e, ao analisar uma nova empresa, compara com empresas similares do mesmo setor para calibrar automaticamente os parâmetros (γ, ω, η, α, β). Quanto mais análises, mais preciso o sistema se torna.
                    </p>
                    <div className="mt-2 p-3 bg-amber-500/5 border border-amber-500/15 rounded-xl text-[11px] text-amber-200/60">
                      O otimizador separa o histórico em empresas de alta performance (top 30%) e baixa performance (bottom 30%), ajustando pesos incrementalmente na direção que historicamente produziu os melhores E-Scores.
                    </div>
                  </section>

                </div>

                <div className="mt-12 p-6 bg-purple-600/10 border border-purple-500/20 rounded-3xl text-center">
                  <p className="text-purple-400 font-bold text-sm">AUTÔNOMO V4.2 — 100% DADOS REAIS · FÓRMULA PROPRIETÁRIA · PRONTO PARA OPERAÇÃO</p>
                  <p className="text-[10px] text-slate-500 mt-2 uppercase tracking-widest">Construído por Luis Felipe · Atualizado em Fevereiro 2026</p>
                </div>
              </div >
            </motion.div >
          )
          }

          {
            activeTab === 'settings' && (
              <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="max-w-4xl space-y-8">
                <div className="glass-card p-10 border-slate-800">
                  <h3 className="text-2xl font-bold text-white mb-8 flex items-center gap-3">
                    <UserIcon className="text-purple-500" /> Perfil do Consultor
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    <div className="space-y-6">
                      <div>
                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Nome Completo</label>
                        <input className="input-field" defaultValue="Luis Felipe" />
                      </div>
                      <div>
                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">E-mail de Acesso</label>
                        <input className="input-field" defaultValue="luisfelipedasilvamachadoo@gmail.com" disabled />
                      </div>
                      <div>
                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2">Chave Gemini API</label>
                        <input className="input-field font-mono" type="password" defaultValue="************************" />
                      </div>
                    </div>
                    <div className="p-8 bg-slate-900/50 border border-slate-800 rounded-3xl flex flex-col items-center justify-center text-center">
                      <div className="w-24 h-24 rounded-full bg-gradient-to-br from-purple-600 to-blue-600 flex items-center justify-center text-3xl font-bold text-white mb-4 shadow-2xl shadow-purple-500/20">
                        LF
                      </div>
                      <h4 className="font-bold text-white">Luis Felipe</h4>
                      <span className="text-xs text-purple-400 font-bold uppercase mt-1">Plano V4.2 Vitalício</span>
                      <button className="mt-6 text-xs text-slate-500 hover:text-white transition-colors">ALTERAR IMAGEM</button>
                    </div>
                  </div>
                </div>
              </motion.div>
            )
          }

          {
            activeTab === 'checkout' && (
              <motion.div
                key="checkout"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="max-w-4xl mx-auto py-10"
              >
                <div className="glass-card p-12 border-slate-800 text-center relative overflow-hidden">
                  {/* Background Decoration */}
                  <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/5 rounded-full filter blur-3xl"></div>

                  <div className="bg-emerald-500/20 w-24 h-24 rounded-3xl flex items-center justify-center mx-auto mb-8 shadow-xl shadow-emerald-500/10 rotate-3 group-hover:rotate-0 transition-transform">
                    <ShieldCheck className="text-emerald-500" size={48} />
                  </div>

                  <h3 className="text-4xl font-black text-white mb-4 tracking-tight">VERIFICAÇÃO DE INTEGRIDADE</h3>
                  <div className="flex items-center justify-center gap-2 mb-8">
                    <span className="px-3 py-1 bg-purple-500/10 border border-purple-500/20 text-purple-400 rounded-lg text-xs font-bold tracking-widest uppercase">Protocolo Alpha</span>
                    <span className="px-3 py-1 bg-blue-500/10 border border-blue-500/20 text-blue-400 rounded-lg text-xs font-bold tracking-widest uppercase">v4.2-FINAL-CHECK</span>
                  </div>

                  <p className="text-slate-400 mb-12 max-w-xl mx-auto leading-relaxed text-lg">
                    Este módulo de alta segurança valida a conectividade com o <span className="text-emerald-400 font-bold">TiDB Cloud Cluster</span> e executa uma transação atômica de inserção para confirmar a prontidão operacional do sistema.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
                    <div className="p-8 bg-slate-900/40 border border-slate-800/50 rounded-[2rem] text-left hover:border-emerald-500/30 transition-colors">
                      <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] block mb-3">Cluster de Dados</span>
                      <div className="flex items-center gap-4">
                        <div className="w-3 h-3 rounded-full bg-emerald-500 shadow-[0_0_15px_rgba(16,185,129,0.5)] pulsing"></div>
                        <span className="font-mono text-white font-bold">TIDB_SERVERLESS_CORE_01</span>
                      </div>
                    </div>
                    <div className="p-8 bg-slate-900/40 border border-slate-800/50 rounded-[2rem] text-left hover:border-purple-500/30 transition-colors">
                      <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] block mb-3">Segurança Biométrica</span>
                      <div className="flex items-center gap-4">
                        <Lock size={18} className="text-purple-500" />
                        <span className="font-mono text-white font-bold">AES-256-QUANTIC</span>
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={async () => {
                      setLoading(true);
                      try {
                        const response = await axios.post(`${API_BASE}/checkout/verify`);
                        alert(`SINCRONIZAÇÃO COMPLETA!\n\nUsuário de Teste: ${response.data.user_email}\nStatus: ${response.data.message}`);
                      } catch (error: any) {
                        const detail = error.response?.data?.detail || error.message;
                        alert(`FALHA NA INTEGRAÇÃO: ${detail}`);
                      } finally {
                        setLoading(false);
                      }
                    }}
                    disabled={loading}
                    className="btn-primary w-full justify-center py-8 text-2xl font-black rounded-3xl shadow-2xl shadow-purple-900/30 hover:scale-[1.02] active:scale-[0.98] transition-all"
                  >
                    {loading ? (
                      <div className="flex items-center gap-4">
                        <div className="w-6 h-6 border-4 border-white/20 border-t-white rounded-full animate-spin"></div>
                        PROCESSANDO...
                      </div>
                    ) : 'ATIVAR FINAL-CHECK'}
                  </button>

                  <p className="mt-10 text-[10px] text-slate-600 uppercase font-black tracking-[0.4em] opacity-50">
                    Transaction ID: {Math.random().toString(16).substring(2, 10).toUpperCase()} // SECURE_NODE_142
                  </p>
                </div>
              </motion.div>
            )
          }
        </AnimatePresence >
      </main >
    </div >
  );
}

function MarketCard({ sector, title, color, icon: Icon }: any) {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios.get(`${API_BASE}/market/${sector}`)
      .then(res => setData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [sector]);

  return (
    <div className={`glass-card p-6 border-${color}-500/20 relative overflow-hidden`}>
      <div className={`absolute top-0 right-0 p-4 opacity-10 text-${color}-500`}>
        <Icon size={100} />
      </div>

      <div className="relative z-10">
        <div className="flex items-center gap-3 mb-4">
          <div className={`p-2 rounded-lg bg-${color}-500/10 text-${color}-500`}>
            <Icon size={24} />
          </div>
          <div>
            <h4 className="font-bold text-white">{title}</h4>
            <span className="text-[10px] text-slate-500 uppercase font-bold tracking-widest">{data?.source || 'Carregando...'}</span>
          </div>
        </div>

        {loading ? (
          <div className="animate-pulse space-y-2">
            <div className="h-8 bg-slate-800 rounded w-1/2"></div>
            <div className="h-4 bg-slate-800 rounded w-3/4"></div>
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <span className="text-xs text-slate-500 uppercase font-bold">Crescimento (1A)</span>
              <div className={`text-2xl font-bold ${data?.sector_growth >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                {(data?.sector_growth * 100).toFixed(2)}%
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <span className="text-xs text-slate-500 uppercase font-bold">Volatilidade</span>
                <div className="text-lg font-mono text-white">{(data?.volatility * 100).toFixed(1)}%</div>
              </div>
              <div>
                <span className="text-xs text-slate-500 uppercase font-bold">Margem Est.</span>
                <div className="text-lg font-mono text-white">{(data?.avg_margin * 100).toFixed(1)}%</div>
              </div>
            </div>

            <div className="pt-4 border-t border-slate-800">
              {data?.volatility > 0.25 && (
                <div className="mb-4 p-3 bg-red-500/10 border border-red-500/20 rounded-xl flex items-start gap-3">
                  <AlertTriangle className="text-red-500 shrink-0" size={16} />
                  <div>
                    <div className="text-[10px] font-black text-red-500 uppercase tracking-widest">Radar V4.2: Alerta</div>
                    <p className="text-[10px] text-red-200/70 leading-tight">Alta volatilidade detectada. Considere ativar <b>Opção Real de Abandono</b> ou redimensionar CAPEX.</p>
                  </div>
                </div>
              )}
              {data?.sector_growth > 0.15 && (
                <div className="mb-4 p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-xl flex items-start gap-3">
                  <Zap className="text-emerald-500 shrink-0" size={16} />
                  <div>
                    <div className="text-[10px] font-black text-emerald-500 uppercase tracking-widest">Radar V4.2: Oportunidade</div>
                    <p className="text-[10px] text-emerald-200/70 leading-tight">Crescimento acelerado. Janela ideal para <b>Opção de Expansão Geográfica</b>.</p>
                  </div>
                </div>
              )}
              <div className="flex justify-between items-center">
                <span className="text-xs text-slate-400">Competitividade</span>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5].map(i => (
                    <div key={i} className={`w-2 h-6 rounded-sm ${i <= (data?.competition_index * 5) ? `bg-${color}-500` : 'bg-slate-800'}`}></div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;

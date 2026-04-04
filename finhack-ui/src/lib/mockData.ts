// ─── Ticker tape ───────────────────────────────────────────────────────────
export const TICKER_DATA = [
  { ticker: "NVDA", change: "+2.47%", color: "#00FF94" },
  { ticker: "MSFT", change: "+1.12%", color: "#00FF94" },
  { ticker: "GOOGL", change: "-0.38%", color: "#FF4D6D" },
  { ticker: "META", change: "+3.21%", color: "#00FF94" },
  { ticker: "AMZN", change: "+0.87%", color: "#00FF94" },
  { ticker: "AMD", change: "-1.53%", color: "#FF4D6D" },
  { ticker: "TSLA", change: "+4.02%", color: "#00FF94" },
  { ticker: "AAPL", change: "+0.55%", color: "#00FF94" },
  { ticker: "AI Hype Index", change: "77.3 ↑", color: "#00D4FF" },
  { ticker: "SPY", change: "+0.61%", color: "#00FF94" },
  { ticker: "QQQ", change: "+0.94%", color: "#00FF94" },
];

// ─── Sentiment timeline ────────────────────────────────────────────────────
export const SENTIMENT_TIMELINE = [
  { date: "2025-10-01", nvda: 0.71, msft: 0.65, googl: 0.58, meta: 0.61, hypeIndex: 0.67 },
  { date: "2025-10-08", nvda: 0.74, msft: 0.67, googl: 0.59, meta: 0.63, hypeIndex: 0.69 },
  { date: "2025-10-15", nvda: 0.78, msft: 0.70, googl: 0.61, meta: 0.64, hypeIndex: 0.72, earningsEvent: "MSFT" },
  { date: "2025-10-22", nvda: 0.80, msft: 0.72, googl: 0.63, meta: 0.62, hypeIndex: 0.74 },
  { date: "2025-10-29", nvda: 0.77, msft: 0.74, googl: 0.62, meta: 0.65, hypeIndex: 0.73, earningsEvent: "META" },
  { date: "2025-11-05", nvda: 0.82, msft: 0.71, googl: 0.64, meta: 0.68, hypeIndex: 0.76 },
  { date: "2025-11-12", nvda: 0.85, msft: 0.73, googl: 0.66, meta: 0.70, hypeIndex: 0.79 },
  { date: "2025-11-19", nvda: 0.88, msft: 0.76, googl: 0.65, meta: 0.69, hypeIndex: 0.81, earningsEvent: "NVDA" },
  { date: "2025-11-26", nvda: 0.83, msft: 0.74, googl: 0.67, meta: 0.71, hypeIndex: 0.78 },
  { date: "2025-12-03", nvda: 0.79, msft: 0.75, googl: 0.69, meta: 0.72, hypeIndex: 0.76 },
  { date: "2025-12-10", nvda: 0.81, msft: 0.77, googl: 0.71, meta: 0.73, hypeIndex: 0.78 },
  { date: "2025-12-17", nvda: 0.84, msft: 0.78, googl: 0.70, meta: 0.75, hypeIndex: 0.80, earningsEvent: "GOOGL" },
];

// ─── Hype index history (for sparklines) ──────────────────────────────────
export const HYPE_INDEX_HISTORY = [
  { date: "Oct 1", value: 62 }, { date: "Oct 8", value: 64 },
  { date: "Oct 15", value: 67 }, { date: "Oct 22", value: 69 },
  { date: "Oct 29", value: 68 }, { date: "Nov 5", value: 71 },
  { date: "Nov 12", value: 73 }, { date: "Nov 19", value: 75 },
  { date: "Nov 26", value: 72 }, { date: "Dec 3", value: 74 },
  { date: "Dec 10", value: 76 }, { date: "Dec 17", value: 77 },
];

// ─── AI Companies ──────────────────────────────────────────────────────────
export const AI_COMPANIES = [
  { ticker: "NVDA", name: "NVIDIA Corp", sector: "Semiconductors", sentimentScore: 0.87, spilloverStrength: 0.91, prediction: "BULLISH", confidence: 84, postEarningsReturn: 8.4 },
  { ticker: "MSFT", name: "Microsoft Corp", sector: "Cloud AI", sentimentScore: 0.76, spilloverStrength: 0.73, prediction: "BULLISH", confidence: 77, postEarningsReturn: 4.1 },
  { ticker: "GOOGL", name: "Alphabet Inc", sector: "AI Research", sentimentScore: 0.64, spilloverStrength: 0.62, prediction: "NEUTRAL", confidence: 61, postEarningsReturn: -1.8 },
  { ticker: "META", name: "Meta Platforms", sector: "Social AI", sentimentScore: 0.72, spilloverStrength: 0.68, prediction: "BULLISH", confidence: 72, postEarningsReturn: 5.9 },
  { ticker: "AMZN", name: "Amazon Web Services", sector: "Cloud AI", sentimentScore: 0.69, spilloverStrength: 0.70, prediction: "BULLISH", confidence: 68, postEarningsReturn: 3.3 },
  { ticker: "AMD", name: "Advanced Micro Devices", sector: "Semiconductors", sentimentScore: 0.55, spilloverStrength: 0.78, prediction: "NEUTRAL", confidence: 56, postEarningsReturn: -2.1 },
  { ticker: "TSLA", name: "Tesla (Dojo AI)", sector: "AI Hardware", sentimentScore: 0.61, spilloverStrength: 0.54, prediction: "NEUTRAL", confidence: 59, postEarningsReturn: 1.2 },
  { ticker: "AAPL", name: "Apple Intelligence", sector: "Device AI", sentimentScore: 0.70, spilloverStrength: 0.59, prediction: "BULLISH", confidence: 65, postEarningsReturn: 2.7 },
];

// ─── Spillover network ──────────────────────────────────────────────────────
export const SPILLOVER_NODES = [
  { id: "NVDA", name: "NVIDIA", sentiment: 0.87, size: 36, x: 350, y: 170 },
  { id: "MSFT", name: "Microsoft", sentiment: 0.76, size: 28, x: 200, y: 100 },
  { id: "AMD", name: "AMD", sentiment: 0.55, size: 24, x: 500, y: 90 },
  { id: "GOOGL", name: "Alphabet", sentiment: 0.64, size: 26, x: 160, y: 240 },
  { id: "META", name: "Meta", sentiment: 0.72, size: 24, x: 540, y: 220 },
  { id: "AMZN", name: "Amazon", sentiment: 0.69, size: 24, x: 270, y: 300 },
  { id: "TSLA", name: "Tesla", sentiment: 0.61, size: 20, x: 430, y: 290 },
  { id: "AAPL", name: "Apple", sentiment: 0.70, size: 22, x: 110, y: 160 },
];

export const SPILLOVER_LINKS = [
  { source: "NVDA", target: "AMD", strength: 0.88, type: "competitor" },
  { source: "NVDA", target: "MSFT", strength: 0.74, type: "partner" },
  { source: "NVDA", target: "GOOGL", strength: 0.69, type: "customer" },
  { source: "NVDA", target: "META", strength: 0.71, type: "customer" },
  { source: "NVDA", target: "AMZN", strength: 0.76, type: "partner" },
  { source: "NVDA", target: "TSLA", strength: 0.62, type: "customer" },
  { source: "MSFT", target: "GOOGL", strength: 0.55, type: "competitor" },
  { source: "MSFT", target: "AMZN", strength: 0.58, type: "competitor" },
  { source: "MSFT", target: "AAPL", strength: 0.48, type: "competitor" },
  { source: "AMD", target: "TSLA", strength: 0.54, type: "customer" },
  { source: "GOOGL", target: "META", strength: 0.51, type: "competitor" },
  { source: "AMZN", target: "META", strength: 0.44, type: "competitor" },
];

// ─── Model comparison ───────────────────────────────────────────────────────
export const MODEL_COMPARISON = [
  { metric: "Accuracy", baseline: 54.2, enhanced: 71.8 },
  { metric: "Precision", baseline: 52.7, enhanced: 73.4 },
  { metric: "Recall", baseline: 57.1, enhanced: 69.2 },
  { metric: "F1", baseline: 54.8, enhanced: 71.2 },
  { metric: "AUC-ROC", baseline: 0.573, enhanced: 0.762 },
];

// ─── Feature importance ─────────────────────────────────────────────────────
export const FEATURE_IMPORTANCE = [
  { feature: "NVDA Spillover Sentiment", importance: 0.187, type: "spillover" },
  { feature: "Earnings Call Tone (FinBERT)", importance: 0.164, type: "direct" },
  { feature: "7-Day Sentiment Δ", importance: 0.143, type: "direct" },
  { feature: "Reddit AI Buzz Score", importance: 0.118, type: "spillover" },
  { feature: "Sector Hype Index", importance: 0.097, type: "spillover" },
  { feature: "Volume Anomaly", importance: 0.086, type: "market" },
  { feature: "FRED Uncertainty Index", importance: 0.072, type: "market" },
  { feature: "Prior Quarter Return", importance: 0.065, type: "market" },
  { feature: "Twitter Sentiment Score", importance: 0.059, type: "spillover" },
  { feature: "EPS Surprise Estimate", importance: 0.051, type: "direct" },
];

// ─── Scatter plot data ──────────────────────────────────────────────────────
export const RETURNS_SCATTER = [
  { ticker: "NVDA", sentiment: 0.87, returnPct: 8.4, spillover: 0.91 },
  { ticker: "MSFT", sentiment: 0.76, returnPct: 4.1, spillover: 0.73 },
  { ticker: "META", sentiment: 0.72, returnPct: 5.9, spillover: 0.68 },
  { ticker: "AMZN", sentiment: 0.69, returnPct: 3.3, spillover: 0.70 },
  { ticker: "AAPL", sentiment: 0.70, returnPct: 2.7, spillover: 0.59 },
  { ticker: "GOOGL", sentiment: 0.64, returnPct: -1.8, spillover: 0.62 },
  { ticker: "TSLA", sentiment: 0.61, returnPct: 1.2, spillover: 0.54 },
  { ticker: "AMD", sentiment: 0.55, returnPct: -2.1, spillover: 0.78 },
  { ticker: "INTC", sentiment: 0.43, returnPct: -4.7, spillover: 0.39 },
  { ticker: "CRM", sentiment: 0.68, returnPct: 3.8, spillover: 0.52 },
  { ticker: "SNOW", sentiment: 0.59, returnPct: -0.9, spillover: 0.48 },
  { ticker: "PLTR", sentiment: 0.77, returnPct: 6.2, spillover: 0.61 },
];

// ─── Earnings calendar ──────────────────────────────────────────────────────
export const EARNINGS_CALENDAR = [
  { ticker: "MSFT", date: "Oct 23, 2025", prediction: "BULLISH", confidence: 77, actual: "+4.1%", status: "completed" },
  { ticker: "META", date: "Oct 29, 2025", prediction: "BULLISH", confidence: 72, actual: "+5.9%", status: "completed" },
  { ticker: "GOOGL", date: "Oct 29, 2025", prediction: "NEUTRAL", confidence: 61, actual: "-1.8%", status: "completed" },
  { ticker: "AMZN", date: "Oct 30, 2025", prediction: "BULLISH", confidence: 68, actual: "+3.3%", status: "completed" },
  { ticker: "NVDA", date: "Nov 20, 2025", prediction: "BULLISH", confidence: 84, actual: "+8.4%", status: "completed" },
  { ticker: "AMD", date: "Nov 5, 2025", prediction: "NEUTRAL", confidence: 56, actual: "-2.1%", status: "completed" },
  { ticker: "AAPL", date: "Jan 30, 2026", prediction: "BULLISH", confidence: 65, actual: "+2.7%", status: "completed" },
  { ticker: "TSLA", date: "Apr 22, 2026", prediction: "NEUTRAL", confidence: 59, actual: "—", status: "upcoming" },
];

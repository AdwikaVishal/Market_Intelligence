import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' }
});

// Interceptors for errors
api.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// ============================================================================
// ANALYSIS ENDPOINTS
// ============================================================================

/**
 * Analyze a market headline using ML models
 * @param {string} headline - The headline text to analyze
 * @returns {Promise} Analysis results including sentiment, fake news detection, risk score
 */
export const analyzeHeadline = (headline) => 
  api.post('/analysis/', { headline });

// ============================================================================
// MARKET DATA ENDPOINTS
// ============================================================================

/**
 * Get real-time market data for a symbol
 * @param {string} symbol - Stock symbol (e.g., 'NASDAQ:AAPL', 'NSE:RELIANCE')
 * @returns {Promise} Market data including price, change, volume, prediction
 */
export const getCompanyData = (symbol) => 
  api.get(`/market/${symbol}`);

/**
 * Search for companies/stocks by query
 * @param {string} query - Search query
 * @returns {Promise} List of matching companies
 */
export const searchCompanies = (query) => 
  api.get(`/market/search?q=${query}`);

/**
 * Get recent news for a company
 * @param {string} symbol - Stock symbol
 * @returns {Promise} List of news articles
 */
export const getNews = (symbol) => 
  api.get(`/market/${symbol}/news`);

/**
 * Get price prediction for a symbol (same as getCompanyData)
 * @param {string} symbol - Stock symbol
 * @returns {Promise} Market data with prediction
 */
export const getPrediction = (symbol) => 
  api.get(`/market/${symbol}`);

// ============================================================================
// COMPARISON ENDPOINTS
// ============================================================================

/**
 * Get competitors for a company
 * @param {string} companyName - Company name
 * @param {string} category - Optional industry category
 * @returns {Promise} List of competitors with analysis
 */
export const getCompetitors = (companyName, category = null) => {
  const params = category ? `?category=${encodeURIComponent(category)}` : '';
  return api.get(`/comparison/competitors/${encodeURIComponent(companyName)}${params}`);
};

/**
 * Get comprehensive company analysis including competitors
 * @param {string} companyName - Company name (e.g., 'Apple', 'Tesla')
 * @returns {Promise} Company profile, competitors, market position
 */
export const analyzeCompany = (companyName) =>
  api.get(`/comparison/analyze/${encodeURIComponent(companyName)}`);

// ============================================================================
// MARKET INTELLIGENCE ENDPOINTS
// ============================================================================

/**
 * Generate market intelligence report for a company
 * @param {string} companyName - Company name
 * @param {string} category - Industry category
 * @returns {Promise} Intelligence report with overview, competitors, watchouts, outreach
 */
export const generateMarketIntelligence = (companyName, category) =>
  api.post('/market-intelligence', {
    company_name: companyName,
    category: category
  });

/**
 * Check market intelligence service health
 * @returns {Promise} Service health status
 */
export const getMarketIntelligenceHealth = () =>
  api.get('/market-intelligence/health');

// ============================================================================
// WATCHLIST ENDPOINTS (Future implementation)
// ============================================================================

/**
 * Get user's watchlist
 * @returns {Promise} List of watched symbols
 */
export const getWatchlist = () => {
  // TODO: Implement backend endpoint
  return Promise.resolve({ success: true, data: [] });
};

/**
 * Add symbol to watchlist
 * @param {string} symbol - Symbol to add
 * @returns {Promise} Success status
 */
export const addToWatchlist = (symbol) => {
  // TODO: Implement backend endpoint
  return Promise.resolve({ success: true });
};

/**
 * Remove symbol from watchlist
 * @param {string} symbol - Symbol to remove
 * @returns {Promise} Success status
 */
export const removeFromWatchlist = (symbol) => {
  // TODO: Implement backend endpoint
  return Promise.resolve({ success: true });
};

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Check if backend is healthy
 * @returns {Promise} Health status
 */
export const checkHealth = () =>
  api.get('/health', { baseURL: API_BASE.replace('/api/v1', '') });

/**
 * Batch fetch market data for multiple symbols
 * @param {string[]} symbols - Array of symbols
 * @returns {Promise} Array of market data
 */
export const batchGetMarketData = async (symbols) => {
  try {
    const promises = symbols.map(symbol => 
      getCompanyData(symbol)
        .then(response => ({ symbol, data: response.data, success: true }))
        .catch(error => ({ symbol, error: error.message, success: false }))
    );
    return await Promise.all(promises);
  } catch (error) {
    console.error('Batch fetch error:', error);
    throw error;
  }
};

/**
 * Batch fetch news for multiple symbols
 * @param {string[]} symbols - Array of symbols
 * @returns {Promise} Array of news data
 */
export const batchGetNews = async (symbols) => {
  try {
    const promises = symbols.map(symbol => 
      getNews(symbol)
        .then(response => ({ symbol, data: response.data, success: true }))
        .catch(error => ({ symbol, error: error.message, success: false }))
    );
    return await Promise.all(promises);
  } catch (error) {
    console.error('Batch news fetch error:', error);
    throw error;
  }
};

export default api;

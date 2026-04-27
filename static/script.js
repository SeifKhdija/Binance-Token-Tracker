/* Binance Meme Coin Tracker - Frontend Logic */

// DOM Elements
const pairInput = document.getElementById('pairInput');
const pairDropdown = document.getElementById('pairDropdown');
const selectBtn = document.getElementById('selectBtn');
const stopBtn = document.getElementById('stopBtn');
const refreshBtn = document.getElementById('refreshBtn');
const statusMessage = document.getElementById('statusMessage');
const dashboard = document.getElementById('dashboard');
const welcomeScreen = document.getElementById('welcomeScreen');
const connectionText = document.getElementById('connectionText');
const connectionStatus = document.getElementById('connectionStatus');
const liveFeed = document.getElementById('liveFeed');
const lastUpdate = document.getElementById('lastUpdate');

// State
let socket = null;
let availablePairs = [];
let currentSymbol = null;
let filteredPairs = [];
let priceChart = null;
let chartData = [];

// Format numbers for display
function formatNumber(num, decimals = 8) {
    if (num === null || num === undefined) return '-';
    return parseFloat(num).toFixed(decimals);
}

function formatCurrency(num, decimals = 6) {
    if (num === null || num === undefined) return '-';
    return '$' + parseFloat(num).toFixed(decimals);
}

function formatPercent(num, decimals = 2) {
    if (num === null || num === undefined) return '-';
    return parseFloat(num).toFixed(decimals) + '%';
}

// Initialize Socket.IO connection
function initSocket() {
    socket = io();

    socket.on('connect', () => {
        console.log('Connected to server');
        connectionStatus.classList.add('connected');
        connectionText.textContent = 'Connected';
        showMessage('Connected to server', 'success');
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from server');
        connectionStatus.classList.remove('connected');
        connectionText.textContent = 'Disconnected';
        showMessage('Disconnected from server', 'error');
    });

    socket.on('connection_response', (data) => {
        console.log('Connection response:', data);
    });

    socket.on('pair_selected', (data) => {
        console.log('Pair selected:', data);
        currentSymbol = data.symbol;
        showMessage(`Tracking ${data.symbol}...`, 'info');
    });

    socket.on('data_loaded', (data) => {
        console.log('Data received:', data);
        updateDashboard(data);
        showDashboard();
    });

    socket.on('price_update', (data) => {
        console.log('Price update:', data);
        updateLiveFeed(data);
        addChartData(data);
    });

    socket.on('analysis_updated', (data) => {
        console.log('Analysis updated:', data);
        updateAnalysis(data);
    });

    socket.on('error', (data) => {
        console.error('Server error:', data);
        showMessage(data.message || 'An error occurred', 'error');
    });

    socket.on('tracking_stopped', (data) => {
        console.log('Tracking stopped');
        showMessage('Tracking stopped', 'info');
        hideDashboard();
        currentSymbol = null;
    });
}

// Load available pairs
async function loadPairs() {
    try {
        const response = await fetch('/api/pairs');
        const data = await response.json();
        
        if (data.success) {
            availablePairs = data.pairs;
            console.log(`Loaded ${availablePairs.length} pairs`);
        } else {
            showMessage('Failed to load pairs', 'error');
        }
    } catch (error) {
        console.error('Error loading pairs:', error);
        showMessage('Error loading pairs', 'error');
    }
}

// Filter and display pair suggestions
function filterPairs(query) {
    if (!query.trim()) {
        pairDropdown.classList.add('hidden');
        return;
    }

    const searchTerm = query.toUpperCase();
    filteredPairs = availablePairs.filter(pair =>
        pair.symbol.includes(searchTerm) ||
        pair.base.includes(searchTerm)
    ).slice(0, 10);

    if (filteredPairs.length === 0) {
        pairDropdown.innerHTML = '<div class="pair-option">No pairs found</div>';
        pairDropdown.classList.remove('hidden');
        return;
    }

    pairDropdown.innerHTML = filteredPairs
        .map((pair, index) => `
            <div class="pair-option" data-index="${index}">
                <strong>${pair.symbol}</strong> - ${pair.base} / ${pair.quote}
            </div>
        `)
        .join('');

    pairDropdown.classList.remove('hidden');

    // Add click handlers
    document.querySelectorAll('.pair-option').forEach(option => {
        option.addEventListener('click', () => {
            const index = parseInt(option.getAttribute('data-index'));
            selectPair(filteredPairs[index].symbol);
        });
    });
}

// Select a pair
function selectPair(symbol) {
    if (!symbol) return;

    pairInput.value = symbol;
    pairDropdown.classList.add('hidden');
    currentSymbol = symbol;

    // Emit to server
    if (socket) {
        socket.emit('select_pair', { symbol: symbol });
    }
}

// Show/hide dashboard
function showDashboard() {
    dashboard.classList.remove('hidden');
    welcomeScreen.classList.add('hidden');
    stopBtn.classList.remove('hidden');
}

function hideDashboard() {
    dashboard.classList.add('hidden');
    welcomeScreen.classList.remove('hidden');
    stopBtn.classList.add('hidden');
}

// Show status message
function showMessage(message, type = 'info') {
    statusMessage.textContent = message;
    statusMessage.className = `status-message ${type}`;
    statusMessage.classList.remove('hidden');

    setTimeout(() => {
        statusMessage.classList.add('hidden');
    }, 5000);
}

// Update dashboard with data
function updateDashboard(data) {
    const { signal, stats, candles, timestamp } = data;

    // Update price information
    if (stats) {
        document.getElementById('currentPrice').textContent = formatCurrency(stats.current_price);
        document.getElementById('highPrice').textContent = formatCurrency(stats.high_24h);
        document.getElementById('lowPrice').textContent = formatCurrency(stats.low_24h);

        const changeElement = document.getElementById('priceChange');
        const changePercent = stats.price_change_percent;
        changeElement.textContent = formatPercent(changePercent);
        changeElement.className = 'value ' + (changePercent >= 0 ? 'positive' : 'negative');
    }

    // Update analysis
    updateAnalysis({ signal, stats, timestamp });

    // Initialize chart with candles
    if (candles && candles.length > 0) {
        chartData = candles;
        initChart(candles);
    }

    // Update timestamp
    lastUpdate.textContent = new Date(timestamp).toLocaleTimeString();
}

// Update analysis display
function updateAnalysis(data) {
    const { signal } = data;

    if (!signal) return;

    // Update signal badge
    const signalBadge = document.getElementById('signalBadge');
    signalBadge.textContent = signal.signal;
    signalBadge.className = 'signal-badge ' + signal.signal.toLowerCase();

    // Update confidence
    document.getElementById('confidence').textContent =
        signal.signal === 'HOLD' ? 'Mixed signals' : `${(signal.confidence * 100).toFixed(0)}% confidence`;

    // Update indicators
    if (signal.indicators) {
        const ind = signal.indicators;

        // RSI
        if (ind.rsi !== null) {
            document.getElementById('rsiValue').textContent = ind.rsi.toFixed(2);
            updateRSIBar(ind.rsi);
        }

        // EMA
        if (ind.ema_short !== null) {
            document.getElementById('emaShortValue').textContent = formatCurrency(ind.ema_short);
        }
        if (ind.ema_long !== null) {
            document.getElementById('emaLongValue').textContent = formatCurrency(ind.ema_long);
        }

        // MACD
        if (ind.macd_line !== null && ind.signal_line !== null) {
            const macdDiff = (ind.macd_line - ind.signal_line).toFixed(8);
            document.getElementById('macdValue').textContent = macdDiff;
        }

        // Trend
        if (ind.trend) {
            document.getElementById('trendValue').textContent = ind.trend.toUpperCase();
            document.getElementById('trendValue').className = 'indicator-value ' + ind.trend;
        }

        // Volume
        if (ind.volume_spike) {
            document.getElementById('volumeValue').textContent = `🔥 SPIKE (${ind.volume_spike_ratio.toFixed(1)}x)`;
            document.getElementById('volumeValue').style.color = '#ff6b6b';
        } else {
            document.getElementById('volumeValue').textContent = 'Normal';
            document.getElementById('volumeValue').style.color = 'var(--text-secondary)';
        }
    }

    // Update reasoning
    document.getElementById('reasoningText').textContent = signal.reasoning || 'Analyzing...';

    // Update trading levels
    if (signal.trading_levels) {
        displayTradingLevels(signal.trading_levels);
    }

    // Update last update time
    lastUpdate.textContent = new Date().toLocaleTimeString();
}

// Display trading levels with entry/TP/SL
function displayTradingLevels(levels) {
    const container = document.getElementById('tradingLevelsContainer');
    
    if (!levels) {
        container.innerHTML = '<p class="placeholder">No trading levels available</p>';
        return;
    }

    let html = '';

    // LONG Strategy
    if (levels.long) {
        const lng = levels.long;
        html += `
            <div class="trading-strategy long">
                <div class="strategy-title long">Long Entry Strategy</div>
                <div class="levels-grid">
                    <div class="level-item entry">
                        <div class="level-label">Entry</div>
                        <div class="level-value">${formatCurrency(lng.entry)}</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 1</div>
                        <div class="level-value">${formatCurrency(lng.tp1)}</div>
                        <div class="level-label" style="color: var(--accent-light); margin-top: 0.3rem;">RR: ${lng.risk_reward_1}:1</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 2</div>
                        <div class="level-value">${formatCurrency(lng.tp2)}</div>
                        <div class="level-label" style="color: var(--accent-light); margin-top: 0.3rem;">RR: ${lng.risk_reward_2}:1</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 3</div>
                        <div class="level-value">${formatCurrency(lng.tp3)}</div>
                        <div class="level-label" style="color: var(--accent-light); margin-top: 0.3rem;">RR: ${lng.risk_reward_3}:1</div>
                    </div>
                    <div class="level-item sl">
                        <div class="level-label">Stop Loss</div>
                        <div class="level-value">${formatCurrency(lng.sl)}</div>
                    </div>
                </div>
            </div>
        `;
    }

    // SHORT Strategy
    if (levels.short) {
        const shrt = levels.short;
        html += `
            <div class="trading-strategy short">
                <div class="strategy-title short">Short Entry Strategy</div>
                <div class="levels-grid">
                    <div class="level-item entry">
                        <div class="level-label">Entry</div>
                        <div class="level-value">${formatCurrency(shrt.entry)}</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 1</div>
                        <div class="level-value">${formatCurrency(shrt.tp1)}</div>
                        <div class="level-label" style="color: var(--bear-color); margin-top: 0.3rem;">RR: ${shrt.risk_reward_1}:1</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 2</div>
                        <div class="level-value">${formatCurrency(shrt.tp2)}</div>
                        <div class="level-label" style="color: var(--bear-color); margin-top: 0.3rem;">RR: ${shrt.risk_reward_2}:1</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">TP 3</div>
                        <div class="level-value">${formatCurrency(shrt.tp3)}</div>
                        <div class="level-label" style="color: var(--bear-color); margin-top: 0.3rem;">RR: ${shrt.risk_reward_3}:1</div>
                    </div>
                    <div class="level-item sl">
                        <div class="level-label">Stop Loss</div>
                        <div class="level-value">${formatCurrency(shrt.sl)}</div>
                    </div>
                </div>
            </div>
        `;
    }

    // SCALP Buy Strategy
    if (levels.scalp_buy) {
        const scalp = levels.scalp_buy;
        html += `
            <div class="trading-strategy scalp">
                <div class="strategy-title scalp">Scalp Buy (Range Trading)</div>
                <div class="levels-grid">
                    <div class="level-item entry">
                        <div class="level-label">Entry (Support +)</div>
                        <div class="level-value">${formatCurrency(scalp.entry)}</div>
                    </div>
                    <div class="level-item tp">
                        <div class="level-label">Target (Resistance)</div>
                        <div class="level-value">${formatCurrency(scalp.tp)}</div>
                    </div>
                    <div class="level-item sl">
                        <div class="level-label">Stop Loss</div>
                        <div class="level-value">${formatCurrency(scalp.sl)}</div>
                    </div>
                    <div class="level-item rr">
                        <div class="level-label">Profit Potential</div>
                        <div class="level-value">${scalp.profit_potential}%</div>
                    </div>
                </div>
            </div>
        `;
    }

    // Support/Resistance levels
    if (levels.support || levels.resistance) {
        html += `
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; margin-top: 0.5rem;">
                ${levels.support ? `
                    <div class="level-item support">
                        <div class="level-label">Support</div>
                        <div class="level-value">${formatCurrency(levels.support)}</div>
                    </div>
                ` : ''}
                ${levels.resistance ? `
                    <div class="level-item resistance">
                        <div class="level-label">Resistance</div>
                        <div class="level-value">${formatCurrency(levels.resistance)}</div>
                    </div>
                ` : ''}
                ${levels.atr ? `
                    <div class="level-item">
                        <div class="level-label">ATR (Volatility)</div>
                        <div class="level-value">${formatCurrency(levels.atr)}</div>
                    </div>
                ` : ''}
            </div>
        `;
    }

    if (!html) {
        html = '<p class="placeholder">No trading strategies matched current market conditions</p>';
    }

    container.innerHTML = html;
}

// Update RSI bar visualization
function updateRSIBar(rsi) {
    const rsiFill = document.getElementById('rsiFill');
    const width = Math.max(0, Math.min(100, rsi));
    rsiFill.style.width = width + '%';

    // Color based on value
    if (rsi > 70) {
        rsiFill.style.background = 'linear-gradient(90deg, #e74c3c, #c0392b)';
    } else if (rsi < 30) {
        rsiFill.style.background = 'linear-gradient(90deg, #26a65b, #1abc9c)';
    } else {
        rsiFill.style.background = 'linear-gradient(90deg, #f0ad4e, #ffc107)';
    }
}

// Add price to live feed
function updateLiveFeed(data) {
    const { price, high, low, volume, timestamp } = data;

    const time = new Date(timestamp).toLocaleTimeString();
    const feedItem = document.createElement('div');
    feedItem.className = 'live-feed-item';
    feedItem.innerHTML = `
        <div class="time">${time}</div>
        <div class="price">${formatCurrency(price)} | High: ${formatCurrency(high)} | Low: ${formatCurrency(low)}</div>
        <div class="volume">Vol: ${(volume / 1000000).toFixed(2)}M</div>
    `;

    liveFeed.insertBefore(feedItem, liveFeed.firstChild);

    // Keep only last 20 items
    while (liveFeed.children.length > 20) {
        liveFeed.removeChild(liveFeed.lastChild);
    }
}

// Add data point to chart
function addChartData(data) {
    const { price, timestamp } = data;

    const lastCandle = chartData[chartData.length - 1];
    if (!lastCandle) return;

    const newCandle = {
        time: new Date(timestamp).getTime(),
        close: price,
        open: lastCandle.close,
        high: Math.max(lastCandle.high, price),
        low: Math.min(lastCandle.low, price),
        volume: lastCandle.volume
    };

    chartData.push(newCandle);

    // Keep only last 20 candles
    if (chartData.length > 20) {
        chartData.shift();
    }

    updateChart();
}

// Initialize Chart.js
function initChart(candles) {
    const ctx = document.getElementById('priceChart');

    if (priceChart) {
        priceChart.destroy();
    }

    const labels = candles.map(c => {
        const date = new Date(c.time);
        return date.toLocaleTimeString();
    });

    const prices = candles.map(c => c.close);
    const highs = candles.map(c => c.high);
    const lows = candles.map(c => c.low);

    priceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Close Price',
                    data: prices,
                    borderColor: '#f0ad4e',
                    backgroundColor: 'rgba(240, 173, 78, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 3,
                    pointBackgroundColor: '#f0ad4e',
                    pointBorderColor: '#fff'
                },
                {
                    label: '24h High',
                    data: highs,
                    borderColor: '#26a65b',
                    borderWidth: 1,
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0,
                    tension: 0.4
                },
                {
                    label: '24h Low',
                    data: lows,
                    borderColor: '#e74c3c',
                    borderWidth: 1,
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#e0e0e0',
                        font: { size: 12 }
                    }
                },
                filler: {
                    propagate: true
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: '#a0a0a0',
                        maxRotation: 45,
                        minRotation: 0
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: '#a0a0a0'
                    }
                }
            }
        }
    });
}

// Update existing chart
function updateChart() {
    if (!priceChart) return;

    const labels = chartData.map(c => {
        const date = new Date(c.time);
        return date.toLocaleTimeString();
    });

    const prices = chartData.map(c => c.close);
    const highs = chartData.map(c => c.high);
    const lows = chartData.map(c => c.low);

    priceChart.data.labels = labels;
    priceChart.data.datasets[0].data = prices;
    priceChart.data.datasets[1].data = highs;
    priceChart.data.datasets[2].data = lows;
    priceChart.update('none');
}

// Event listeners
pairInput.addEventListener('input', (e) => {
    filterPairs(e.target.value);
});

pairInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        selectPair(pairInput.value.toUpperCase());
    }
});

selectBtn.addEventListener('click', () => {
    selectPair(pairInput.value.toUpperCase());
});

stopBtn.addEventListener('click', () => {
    if (socket && currentSymbol) {
        socket.emit('stop_tracking');
    }
});

refreshBtn.addEventListener('click', () => {
    if (socket) {
        socket.emit('update_analysis');
        showMessage('Refreshing analysis...', 'info');
    }
});

// Close dropdown when clicking outside
document.addEventListener('click', (e) => {
    if (!pairInput.contains(e.target) && !pairDropdown.contains(e.target)) {
        pairDropdown.classList.add('hidden');
    }
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing application...');
    initSocket();
    loadPairs();
});

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl+C or Cmd+C to stop tracking
    if ((e.ctrlKey || e.metaKey) && e.key === 'c') {
        if (stopBtn && !stopBtn.classList.contains('hidden')) {
            stopBtn.click();
        }
    }

    // Ctrl+F or Cmd+F to focus input
    if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
        e.preventDefault();
        pairInput.focus();
    }

    // Ctrl+R or Cmd+R to refresh (prevent browser reload)
    if ((e.ctrlKey || e.metaKey) && e.key === 'r' && refreshBtn && !refreshBtn.classList.contains('hidden')) {
        e.preventDefault();
        refreshBtn.click();
    }
});

console.log('Binance Meme Coin Tracker loaded successfully');

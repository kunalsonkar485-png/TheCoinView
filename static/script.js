// static/script.js

let coinIntervalId = null; 

// Function to fetch live coin data and update ONLY the prices
function loadCoins() {
    fetch('/api/coins')
        .then(res => res.json())
        .then(data => {
            const tbody = document.getElementById('coin-data');
            
            // Agar table khali hai (pehli baar load ho raha hai)
            if (tbody.innerHTML.trim() === "") {
                data.forEach(coin => {
                    const tvSymbol = `BINANCE:${coin.symbol}USDT`;
                    tbody.innerHTML += `
                        <tr id="row-${coin.symbol}">
                            <td>${coin.name}</td>
                            <td><b>${coin.symbol}</b></td>
                            <td class="price-green" id="price-${coin.symbol}">${coin.price}</td>
                            <td>
                                <button class="trade-btn" onclick="showChart('${tvSymbol}', '${coin.name}')">View</button>
                            </td>
                        </tr>`;
                });
            } else {
                // Agar table pehle se hai, toh sirf PRICE update karein (Smooth update)
                data.forEach(coin => {
                    const priceCell = document.getElementById(`price-${coin.symbol}`);
                    if (priceCell) {
                        priceCell.innerText = coin.price;
                    }
                });
            }
        })
        .catch(error => console.error('Error fetching live prices:', error));
}

// Function to display TradingView Chart
function showChart(symbol, coinName) {
    const chartSection = document.getElementById('chart-section');
    const chartTitle = document.getElementById('chart-title');
    const widgetContainer = document.getElementById('tradingview_widget');

    // 1. Section dikhayein
    chartSection.style.display = 'block';
    chartTitle.innerText = `${coinName} Live Chart`;

    // 2. Purana chart saaf karein
    widgetContainer.innerHTML = '';

    // 3. Naya TradingView Widget load karein
    new TradingView.widget({
        "width": "100%",
        "height": 500,
        "symbol": symbol,
        "interval": "D",
        "timezone": "Etc/UTC",
        "theme": "dark",
        "style": "1",
        "locale": "en",
        "toolbar_bg": "#f1f3f6",
        "enable_publishing": false,
        "allow_symbol_change": true,
        "container_id": "tradingview_widget"
    });

    // Smooth scroll to chart
    chartSection.scrollIntoView({ behavior: 'smooth' });
}

// Close Button logic
const closeBtn = document.getElementById('close-chart-btn');
if(closeBtn) {
    closeBtn.addEventListener('click', () => {
        document.getElementById('chart-section').style.display = 'none';
    });
}

// Initial Load
loadCoins();

// Start Live Loop (Every 5 seconds)
if(!coinIntervalId) {
    coinIntervalId = setInterval(loadCoins, 5000);
}
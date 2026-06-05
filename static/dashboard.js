// Analytics Configuration Matrices via Chart.js Architecture hooks
document.addEventListener('DOMContentLoaded', () => {
    const ctxPie = document.getElementById('flamesPieChart');
    const ctxBar = document.getElementById('scoresBarChart');

    if (ctxPie && window.chartLabels) {
        new Chart(ctxPie, {
            type: 'pie',
            data: {
                labels: window.chartLabels,
                datasets: [{
                    data: window.chartCounts,
                    backgroundColor: ['#ff2a7a', '#3f51b5', '#00ffcc', '#ff9f43', '#10ac84', '#5f27cd']
                }]
            },
            options: { responsive: true, plugins: { legend: { labels: { color: '#fff' } } } }
        });
    }

    if (ctxBar && window.chartScores) {
        new Chart(ctxBar, {
            type: 'bar',
            data: {
                labels: window.chartScores.map((_, i) => `Run ${i+1}`),
                datasets: [{
                    label: 'Calculated Structural Compatibility Rating Percentages',
                    data: window.chartScores,
                    backgroundColor: 'rgba(255, 42, 122, 0.75)',
                    borderColor: '#ff2a7a',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true, max: 100, grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#fff' } },
                    x: { grid: { display: false }, ticks: { color: '#fff' } }
                },
                plugins: { legend: { labels: { color: '#fff' } } }
            }
        });
    }
});
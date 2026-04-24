document.addEventListener('DOMContentLoaded', function() {
    // Flash message auto-hide
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // Chart.js implementation for Student Dashboard
    if (typeof attemptsData !== 'undefined' && attemptsData.length > 0) {
        
        // Prepare Data for Charts
        // We want data chronologically (oldest to newest for trends)
        const chronoData = [...attemptsData].reverse();
        const labels = chronoData.map((d, i) => `Attempt ${i+1}`);
        const scores = chronoData.map(d => d.score);
        const times = chronoData.map(d => d.time);

        // 1. Score Trend Chart
        const ctxTrend = document.getElementById('scoreTrendChart');
        if (ctxTrend) {
            new Chart(ctxTrend, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Score (%)',
                        data: scores,
                        borderColor: '#4f46e5',
                        backgroundColor: 'rgba(79, 70, 229, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        pointBackgroundColor: '#ec4899',
                        pointBorderColor: '#fff',
                        pointHoverBackgroundColor: '#fff',
                        pointHoverBorderColor: '#ec4899',
                        pointRadius: 5
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { labels: { color: '#f3f4f6' } },
                        title: { display: true, text: 'Score Progression Trend', color: '#f3f4f6' }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true, max: 100,
                            ticks: { color: '#9ca3af' },
                            grid: { color: 'rgba(255,255,255,0.1)' }
                        },
                        x: {
                            ticks: { color: '#9ca3af' },
                            grid: { color: 'rgba(255,255,255,0.1)' }
                        }
                    }
                }
            });
        }

        // 2. Time vs Score Chart (Scatter)
        const ctxTime = document.getElementById('timeVsScoreChart');
        if (ctxTime) {
            const scatterData = chronoData.map(d => ({ x: d.time, y: d.score }));
            
            new Chart(ctxTime, {
                type: 'scatter',
                data: {
                    datasets: [{
                        label: 'Time vs Score',
                        data: scatterData,
                        backgroundColor: '#ec4899',
                        pointRadius: 6,
                        pointHoverRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { labels: { color: '#f3f4f6' } },
                        title: { display: true, text: 'Time Taken vs Score', color: '#f3f4f6' }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true, max: 100, title: { display: true, text: 'Score (%)', color: '#9ca3af' },
                            ticks: { color: '#9ca3af' },
                            grid: { color: 'rgba(255,255,255,0.1)' }
                        },
                        x: {
                            beginAtZero: true, title: { display: true, text: 'Time Taken (minutes)', color: '#9ca3af' },
                            ticks: { color: '#9ca3af' },
                            grid: { color: 'rgba(255,255,255,0.1)' }
                        }
                    }
                }
            });
        }
    }
});

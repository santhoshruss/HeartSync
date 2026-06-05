document.addEventListener('DOMContentLoaded', () => {
    // Theme Management Engine
    const toggleBtn = document.getElementById('themeToggle');
    const currentTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', currentTheme);

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            let theme = document.documentElement.getAttribute('data-theme');
            let newTheme = theme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }

    // Core Interaction Core Engine
    const form = document.getElementById('syncForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const payload = {
                name1: document.getElementById('name1').value,
                dob1: document.getElementById('dob1').value,
                name2: document.getElementById('name2').value,
                dob2: document.getElementById('dob2').value
            };

            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                const data = await response.json();
                if(!response.ok) throw new Error(data.error || 'Server error');
                
                renderReport(data);
            } catch (err) {
                alert('Analysis Matrix Fault: ' + err.message);
            }
        });
    }
});

function renderReport(data) {
    const reportCard = document.getElementById('reportCard');
    reportCard.style.display = 'block';
    
    // Dynamic calculation variables mapped
    document.getElementById('res_flames').innerText = data.flames;
    document.getElementById('res_zodiac').innerText = `${data.zodiac1} + ${data.zodiac2} (${data.zodiac_match})`;
    document.getElementById('res_num').innerText = `LPN ${data.lp1} & ${data.lp2} - ${data.numerology_match}`;
    document.getElementById('res_summary').innerText = data.summary;
    
    // Animate circular chart representation
    const circle = document.querySelector('.circle');
    const percentText = document.getElementById('res_percent');
    
    // Formula calculation structural translation elements
    const percentage = data.compatibility;
    const strokeDash = `${percentage}, 100`;
    circle.setAttribute('stroke-dasharray', strokeDash);
    percentText.textContent = `${percentage}%`;

    // Handle structural actions assignment
    const downloadBtn = document.getElementById('downloadPdfBtn');
    if(data.id) {
        downloadBtn.onclick = () => window.location.href = `/download/${data.id}`;
        downloadBtn.style.display = 'inline-block';
    } else {
        downloadBtn.style.display = 'none';
    }

    window.currentReportData = data;

    if (percentage >= 75) {
        triggerConfetti();
    }
    
    reportCard.scrollIntoView({ behavior: 'smooth' });
}

function clearForm() {
    document.getElementById('syncForm').reset();
    document.getElementById('reportCard').style.display = 'none';
}

async function shareResult() {
    const d = window.currentReportData;
    if(!d) return;
    const shareText = `HeartSync Analysis Matrix Run: ${d.name1} & ${d.name2} matched with an overall rating compatibility value profile of ${d.compatibility}%! Resulting Path: ${d.flames}.`;

    if (navigator.share) {
        try {
            await navigator.share({
                title: 'HeartSync Report Ecosystem',
                text: shareText,
                url: window.location.origin
            });
        } catch(e) { console.log("Web Share API initialization failed structural paths.", e); }
    } else {
        navigator.clipboard.writeText(shareText);
        alert('Report details cloned cleanly to local clipboard memory array matrix structure.');
    }
}

function copyResult() {
    const d = window.currentReportData;
    if(!d) return;
    const txt = `HeartSync Report Profile Metrics:\nPair: ${d.name1} + ${d.name2}\nScore: ${d.compatibility}%\nFLAMES: ${d.flames}\nZodiac Level: ${d.zodiac_match}`;
    navigator.clipboard.writeText(txt);
    alert('Metrics text array profile cleanly committed to host buffer system architecture.');
}
// Cosmic particles
function createParticle() {
    const p = document.createElement('div');
    p.classList.add('particle');
    p.style.width = p.style.height = Math.random() * 6 + 3 + 'px';
    p.style.left = Math.random() * 100 + 'vw';
    p.style.animationDuration = Math.random() * 20 + 10 + 's';
    p.style.animationDelay = Math.random() * 5 + 's';
    document.body.appendChild(p);
    setTimeout(() => p.remove(), 30000);
}
setInterval(createParticle, 300);

const emotionMap = {
    joy: '🌟😭', happy: '🥹💖', happiness: '🥹💖', love: '🫀❤️', loving: '🫀❤️',
    excitement: '⚡🤩', excited: '⚡🤩', amazing: '✨🤯', awesome: '🔥🏆',
    anger: '😡🔥', angry: '😡🔥', rage: '💢👹', mad: '🤬💢', hate: '⚫🔥',
    sadness: '🥺💔', sad: '🥺💔', depressed: '💔🩹', depression: '💔🩹', lonely: '🌧️😔',
    fear: '😱🌪️', scared: '😱🌪️', anxiety: '😰🌀', anxious: '😰🌀', panic: '😱💨',
    surprise: '😳✨', surprised: '😳✨', shock: '⚡😱', wow: '😲💥',
    disgust: '🤢💚', disgusting: '🤮🗑️',
    neutral: '😐🌙', calm: '😌🕊️', bored: '😑💤', meh: '🫠',
    sarcastic: '🙄💅', chaotic: '🌀🤡', unhinged: '🤪🔪', cursed: '👁️‍🗨️🕸️'
};

function getVibeEmoji(emotion) {
    if (!emotion) return '😐🌙';
    const key = emotion.toLowerCase().trim();
    if (emotionMap[key]) return emotionMap[key];
    if (key.includes('joy') || key.includes('happy') || key.includes('love')) return emotionMap.joy;
    if (key.includes('excite') || key.includes('amaz') || key.includes('wow')) return emotionMap.excitement;
    if (key.includes('anger') || key.includes('mad') || key.includes('hate') || key.includes('rage')) return emotionMap.anger;
    if (key.includes('sad') || key.includes('depress') || key.includes('lonely')) return emotionMap.sadness;
    if (key.includes('fear') || key.includes('anxiety') || key.includes('scare') || key.includes('panic')) return emotionMap.fear;
    if (key.includes('surprise') || key.includes('shock')) return emotionMap.surprise;
    if (key.includes('disgust')) return emotionMap.disgust;
    if (key.includes('calm') || key.includes('peace') || key.includes('chill')) return emotionMap.calm;
    if (key.includes('bor') || key.includes('meh') || key.includes('neutral')) return emotionMap.neutral;
    return '🌀❓';
}

document.getElementById('predictForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const text = document.getElementById('text').value.trim();
    const resultDiv = document.getElementById('result');
    resultDiv.classList.remove('show');
    
    resultDiv.innerHTML = `
        <div style="font-size:20px; color:#aaa;">
            <i class="fas fa-brain fa-spin"></i><br><br>
            Scanning neural frequencies...<br>
            Aligning with cosmic consciousness...
        </div>
    `;

    try {
        const response = await fetch('http://127.0.0.1:5000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        if (!response.ok) throw new Error("API down");

        const data = await response.json();
        const emoji = getVibeEmoji(data.emotion);
        const sentimentClass = 
            data.sentiment?.toLowerCase() === 'positive' ? 'positive' :
            data.sentiment?.toLowerCase() === 'negative' ? 'negative' : 'neutral';

        setTimeout(() => {
            resultDiv.innerHTML = `
                <div class="emotion-display">${emoji}</div>
                <div style="
                    font-size:28px; font-weight:700; margin:20px 0;
                    background: linear-gradient(90deg, #a855f7, #00f2ff);
                    background-clip: text; -webkit-background-clip: text;
                    color: transparent; -webkit-text-fill-color: transparent;
                ">${(data.emotion || "Unknown").toUpperCase()}</div>
                <div class="sentiment-badge ${sentimentClass}">
                    ${data.sentiment?.toUpperCase() || "MYSTERIOUS"} ENERGY
                </div>
                <div style="margin-top:20px; font-size:14px; opacity:0.8;">
                    "Your soul resonates at ${(Math.random()*899+100).toFixed(2)} THz"
                </div>
            `;
            resultDiv.classList.add('show');
        }, 800);

    } catch (err) {
        resultDiv.innerHTML = `
            <div style="color:#ff6b6b; font-size:48px;">🔌</div>
            <div style="color:#ff6b6b;">Backend offline — vibes lost in the void</div>
        `;
        resultDiv.classList.add('show');
    }
});

// scripts.js
document.addEventListener('DOMContentLoaded', () => {

    // --- Highlight past appointments ---
    const now = new Date();
    document.querySelectorAll('#appointments li[data-datetime]').forEach(li => {
        const dt = new Date(li.dataset.datetime);
        if (!isNaN(dt) && dt < now) {
            li.classList.add('past-appointment');
        }
    });

    // --- Accessibility: High Contrast & Font Scaling ---
    let hc = false; // High Contrast toggle
    let fs = 1;     // Font scaling (em)
// hier werden die buttons zum umschalten und so
    const btnC = document.getElementById('contrastToggle');
    const btnInc = document.getElementById('fontInc');
    const btnDec = document.getElementById('fontDec');
    const lbl = document.getElementById('fontScaleLabel');

    function applyFont() {
        document.body.style.fontSize = fs + 'em';

        // Überschriften proportional skalieren
        document.querySelectorAll('h1').forEach(el => el.style.fontSize = (40 * fs) + 'px');
        document.querySelectorAll('h2').forEach(el => el.style.fontSize = (28 * fs) + 'px');
        document.querySelectorAll('h3').forEach(el => el.style.fontSize = (22 * fs) + 'px');

        // Listen & Blockquotes
        document.querySelectorAll('ul').forEach(el => el.style.fontSize = (18 * fs) + 'px');
        document.querySelectorAll('blockquote').forEach(el => el.style.fontSize = (18 * fs) + 'px');

        // Form Inputs und Buttons
        document.querySelectorAll('input, button, textarea, select').forEach(el => {
            el.style.fontSize = (16 * fs) + 'px';
        });

        if (lbl) lbl.textContent = Math.round(fs * 100) + '%';
    }

    // Dark Mode Toggle ---
if (btnC) {
    btnC.onclick = () => {
        hc = !hc; // Toggle
        const body = document.body;

        if (hc) {
            body.classList.add('dark-mode'); // wir nutzen die CSS-Klasse aus deinem Dark Mode CSS
        } else {
            body.classList.remove('dark-mode');
        }

        // Links
        document.querySelectorAll('a').forEach(a => {
            a.style.color = hc ? '#1e90ff' : '';
        });
        // Buttons
       document.querySelectorAll('button').forEach(btn => {
        if (hc) {
            btn.style.backgroundColor = '#00bfff'; // knalliges Hellblau
            btn.style.color = '#ffffff';           // normaler weißer Text
            btn.style.fontSize = '22px';           // größere Schrift

        } else {
            btn.style.backgroundColor = '';
            btn.style.color = '';
            btn.style.boxShadow = '';
            btn.style.fontSize = '';
            btn.style.padding = '';
        }
    });

        // Inputs / Textareas / Selects
        document.querySelectorAll('input, textarea, select').forEach(el => {
            if (hc) {
                el.style.backgroundColor = '#1e1e1e';
                el.style.color = '#f5f5f5';
                el.style.border = '2px solid #555';
            } else {
                el.style.backgroundColor = '';
                el.style.color = '';
                el.style.border = '';
            }
        });
    };
}
    // --- Increase Font ---
    if (btnInc) {
        btnInc.onclick = () => {
            fs = Math.min(2, fs + 0.2);
            applyFont();
        };
    }

    // --- Decrease Font ---
    if (btnDec) {
        btnDec.onclick = () => {
            fs = Math.max(0.8, fs - 0.2);
            applyFont();
        };
    }

});

//Help of AI

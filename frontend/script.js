document.addEventListener("DOMContentLoaded", () => {
    // --- DOM Elements ---
    const form = document.getElementById('analysis-form');
    const textarea = document.getElementById('story-input');
    const charCount = document.getElementById('char-count');
    const submitBtn = document.getElementById('submit-btn');
    const resetBtn = document.getElementById('reset-btn');
    const loadingSpinner = document.getElementById('loading-spinner');
    const btnText = submitBtn.querySelector('.btn-text');

    const errorAlert = document.getElementById('error-alert');
    const errorMessage = document.getElementById('error-message');

    const resultsSection = document.getElementById('results-section');
    const topLabelName = document.getElementById('top-label-name');
    const topLabelProb = document.getElementById('top-label-prob');
    const interpretationText = document.getElementById('interpretation-text');

    const topThreeContainer = document.getElementById('top-three-container');
    const probBarsContainer = document.getElementById('prob-bars-container');

    // --- Configuration ---
    // Mapping model labels to UI-friendly display names and CSS color variables
    const labelMapping = {
        'Depression': { display: 'Depression', colorVar: 'var(--cat-depression)' },
        'Anxiety': { display: 'Anxiety', colorVar: 'var(--cat-anxiety)' },
        'PTSD': { display: 'PTSD', colorVar: 'var(--cat-ptsd)' },
        'BPD': { display: 'Borderline Personality (BPD)', colorVar: 'var(--cat-bpd)' },
        'ADHD': { display: 'ADHD', colorVar: 'var(--cat-adhd)' },
        'Autism': { display: 'Autism Spectrum', colorVar: 'var(--cat-autism)' },
        'CasualConversation': { display: 'Casual / Neutral', colorVar: 'var(--cat-casual)' }
    };

    // --- Event Listeners ---
    textarea.addEventListener('input', () => {
        const count = textarea.value.trim().length;
        charCount.textContent = `${count} character${count === 1 ? '' : 's'}`;

        // Clear subtle errors on input if any exist
        if (!errorAlert.classList.contains('hidden')) {
            hideError();
        }
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const text = textarea.value.trim();
        if (!text) {
            showError("Please enter your story before analyzing.");
            return;
        }

        if (text.length < 20) {
            showError("Please write a bit more to get an accurate analysis.");
            return;
        }

        await analyzeText(text);
    });

    resetBtn.addEventListener('click', resetUI);

    // --- Core Functions ---
    async function analyzeText(text) {
        setLoadingState(true);
        hideError();

        try {
            const response = await fetch('https://ayushchhajer-roberta-disorder.hf.space/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text })
            });

            if (!response.ok) {
                throw new Error(`Server returned ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();

            if (data.success && data.predictions) {
                renderResults(data);
            } else {
                throw new Error("Invalid response format from server.");
            }
        } catch (error) {
            console.error("Analysis failed:", error);
            showError("Analysis could not be completed. Please ensure the backend is running and try again.");
        } finally {
            setLoadingState(false);
        }
    }

    function renderResults(data) {
        const preds = [...data.predictions];

        // 1. Sort descending by probability
        preds.sort((a, b) => b.probability - a.probability);

        // 2. Identify top result
        const topPred = preds[0];
        const isCasualTop = topPred.label === 'CasualConversation';

        // 3. Render Top Result Card
        const topMapping = labelMapping[topPred.label] || { display: topPred.label, colorVar: 'var(--color-primary)' };
        topLabelName.textContent = topMapping.display;
        topLabelName.style.color = topMapping.colorVar;
        topLabelProb.textContent = `${(topPred.probability * 100).toFixed(1)}%`;

        // 4. Determine & Render Interpretation
        let interpretation = "";
        if (topPred.probability < 0.25) {
            interpretation = "The analysis shows a <strong>low certainty or mixed signal</strong>. The patterns detected were weak and scattered across multiple categories. This means the text doesn't strongly resemble typical patterns for these conditions.";
        } else if (isCasualTop) {
            interpretation = "Your text mostly resembles a <strong>neutral or casual conversation</strong>. The model did not detect strong linguistic patterns typically associated with the disorder-focused categories.";
        } else {
            interpretation = `The strongest pattern similarity was found with <strong>${topMapping.display}</strong>. Remember, this relies purely on word usage and is <em>not clinical advice</em>.`;
        }
        interpretationText.innerHTML = interpretation;

        // 5. Render Top 3 Summaries
        topThreeContainer.innerHTML = '';
        for (let i = 0; i < 3 && i < preds.length; i++) {
            const p = preds[i];
            const mapping = labelMapping[p.label] || { display: p.label };
            const card = document.createElement('div');
            card.className = 'top-three-item';
            card.innerHTML = `
                <span class="item-rank">#${i + 1}</span>
                <span class="item-name">${mapping.display}</span>
                <span class="item-score">${(p.probability * 100).toFixed(1)}%</span>
            `;
            topThreeContainer.appendChild(card);
        }

        // 6. Render Full Probability Bars
        probBarsContainer.innerHTML = '';
        preds.forEach(p => {
            const mapping = labelMapping[p.label] || { display: p.label, colorVar: 'var(--color-text-light)' };
            const pct = (p.probability * 100).toFixed(1);

            const row = document.createElement('div');
            row.className = 'bar-row';

            row.innerHTML = `
                <div class="bar-label">${mapping.display}</div>
                <div class="bar-track">
                    <div class="bar-fill" style="width: 0%; background-color: ${mapping.colorVar};" data-target-width="${pct}%"></div>
                </div>
                <div class="bar-value">${pct}%</div>
            `;
            probBarsContainer.appendChild(row);
        });

        // 7. Transition UI state
        // Hide standard submit button, show reset
        submitBtn.classList.add('hidden');
        resetBtn.classList.remove('hidden');
        textarea.disabled = true;

        // Make results visible
        resultsSection.classList.remove('hidden');

        // Trigger animations for bars shortly after they are attached
        setTimeout(() => {
            const fills = probBarsContainer.querySelectorAll('.bar-fill');
            fills.forEach(fill => {
                fill.style.width = fill.getAttribute('data-target-width');
            });
        }, 50);

        // Smooth scroll to results
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    // --- UI Helpers ---
    function setLoadingState(isLoading) {
        if (isLoading) {
            submitBtn.disabled = true;
            btnText.textContent = "Analyzing...";
            loadingSpinner.classList.remove('hidden');
        } else {
            submitBtn.disabled = false;
            btnText.textContent = "Analyze story";
            loadingSpinner.classList.add('hidden');
        }
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        errorAlert.classList.remove('hidden');
    }

    function hideError() {
        errorAlert.classList.add('hidden');
    }

    function resetUI() {
        textarea.disabled = false;
        textarea.value = '';
        charCount.textContent = '0 characters';

        resultsSection.classList.add('hidden');
        hideError();

        submitBtn.classList.remove('hidden');
        resetBtn.classList.add('hidden');

        window.scrollTo({ top: 0, behavior: 'smooth' });
        setTimeout(() => textarea.focus(), 300);
    }
});

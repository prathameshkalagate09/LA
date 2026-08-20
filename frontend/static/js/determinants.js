document.addEventListener('DOMContentLoaded', () => {
    // ════════════════════════════════════════════
    //  CRAMER'S RULE
    // ════════════════════════════════════════════
    const crSizeSel = document.getElementById('cr-size');
    const crGridA = document.getElementById('cr-grid-A');
    const crGridB = document.getElementById('cr-grid-b');
    const btnCrRandom = document.getElementById('btn-cr-random');
    const btnCrCalc = document.getElementById('btn-cr-calculate');
    const btnCrPrint = document.getElementById('btn-cr-print');

    const crPlaceholder = document.getElementById('cr-placeholder');
    const crStepsWrap = document.getElementById('cr-steps-wrap');
    const crStepsList = document.getElementById('cr-steps-list');
    const crFinalAnswer = document.getElementById('cr-final-answer');
    const crErrorAlert = document.getElementById('cr-error-alert');
    const crErrorMsg = document.getElementById('cr-error-msg');

    buildCrGrids();
    randomizeCrGrids();
    crSizeSel.addEventListener('change', () => { buildCrGrids(); randomizeCrGrids(); });
    btnCrRandom.addEventListener('click', randomizeCrGrids);
    if (btnCrPrint) btnCrPrint.addEventListener('click', () => window.print());
    btnCrCalc.addEventListener('click', submitCrCalc);

    function buildCrGrids() {
        const n = parseInt(crSizeSel.value);
        crGridA.innerHTML = ''; crGridA.style.gridTemplateColumns = `repeat(${n}, 1fr)`;
        crGridB.innerHTML = '';
        for (let r = 0; r < n; r++) {
            for (let c = 0; c < n; c++) {
                const inp = document.createElement('input');
                inp.type = 'text'; inp.className = 'matrix-cell'; inp.id = `cr-A-${r}-${c}`; inp.value = '0';
                crGridA.appendChild(inp);
            }
            const bInp = document.createElement('input');
            bInp.type = 'text'; bInp.className = 'matrix-cell'; bInp.id = `cr-b-${r}`; bInp.value = '0';
            crGridB.appendChild(bInp);
        }
    }

    function randomizeCrGrids() {
        const n = parseInt(crSizeSel.value);
        for (let r = 0; r < n; r++) {
            for (let c = 0; c < n; c++) {
                const el = document.getElementById(`cr-A-${r}-${c}`);
                if (el) el.value = Math.floor(Math.random() * 13) - 6;
            }
            const bEl = document.getElementById(`cr-b-${r}`);
            if (bEl) bEl.value = Math.floor(Math.random() * 13) - 6;
        }
    }

    function submitCrCalc() {
        crErrorAlert.classList.add('d-none');
        btnCrCalc.disabled = true;
        btnCrCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Solving...';

        const n = parseInt(crSizeSel.value);
        const matA = Array.from({ length: n }, (_, r) =>
            Array.from({ length: n }, (__, c) => document.getElementById(`cr-A-${r}-${c}`)?.value.trim() || '0')
        );
        const vecB = Array.from({ length: n }, (_, r) => document.getElementById(`cr-b-${r}`)?.value.trim() || '0');

        fetch('/determinants/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ operation: 'cramers_rule', matrixA: matA, vectorB: vecB })
        })
        .then(res => res.json().then(d => ({ ok: res.ok, data: d })))
        .then(({ ok, data }) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            crPlaceholder.classList.add('d-none');
            crStepsWrap.classList.remove('d-none');
            if (btnCrPrint) btnCrPrint.classList.remove('d-none');

            crStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(crStepsList, s));
            crFinalAnswer.innerHTML = `\\[x = ${data.result}\\]`;
            mathJaxUpdate([crStepsList, crFinalAnswer]);
        })
        .catch(err => {
            crErrorMsg.innerText = err.message;
            crErrorAlert.classList.remove('d-none');
        })
        .finally(() => {
            btnCrCalc.disabled = false;
            btnCrCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Apply Cramer\'s Rule';
        });
    }

    // ════════════════════════════════════════════
    //  UTILITIES
    // ════════════════════════════════════════════
    function appendStep(container, step) {
        const div = document.createElement('div');
        div.className = 'step-item';
        div.innerHTML = `
            <p class="fw-bold mb-1 text-primary">${step.label}</p>
            ${step.explanation ? `<p class="text-muted small mb-2">${step.explanation}</p>` : ''}
            <div class="mathjax-output text-center rounded border shadow-sm p-2">\\[${step.latex}\\]</div>
        `;
        container.appendChild(div);
    }

    function mathJaxUpdate(elements) {
        if (window.MathJax && window.MathJax.typesetPromise) {
            window.MathJax.typesetPromise(elements).catch(console.error);
        }
    }
});

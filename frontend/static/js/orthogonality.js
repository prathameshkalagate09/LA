document.addEventListener('DOMContentLoaded', () => {
    // ════════════════════════════════════════════
    //  TAB SWITCHING
    // ════════════════════════════════════════════
    document.querySelectorAll('#ortho-tabs .nav-link').forEach(link => {
        link.addEventListener('click', e => {
            e.preventDefault();
            document.querySelectorAll('#ortho-tabs .nav-link').forEach(l => l.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(t => t.classList.add('d-none'));
            link.classList.add('active');
            const tab = link.getAttribute('data-tab');
            document.getElementById(`tab-${tab}`).classList.remove('d-none');
        });
    });

    // ════════════════════════════════════════════
    //  TAB 1 — INNER PRODUCTS & PROJECTIONS
    // ════════════════════════════════════════════
    const ipOpSel = document.getElementById('ip-operation');
    const ipDimSel = document.getElementById('ip-dim');
    const ipGridU = document.getElementById('ip-grid-u');
    const ipGridV = document.getElementById('ip-grid-v');
    const btnIpRandom = document.getElementById('btn-ip-random');
    const btnIpCalc = document.getElementById('btn-ip-calculate');
    const btnIpPrint = document.getElementById('btn-ip-print');

    const ipPlaceholder = document.getElementById('ip-placeholder');
    const ipStepsWrap = document.getElementById('ip-steps-wrap');
    const ipStepsList = document.getElementById('ip-steps-list');
    const ipFinalAnswer = document.getElementById('ip-final-answer');
    const ipErrorAlert = document.getElementById('ip-error-alert');
    const ipErrorMsg = document.getElementById('ip-error-msg');

    buildIpGrids();
    randomizeIpGrids();

    ipDimSel.addEventListener('change', () => { buildIpGrids(); randomizeIpGrids(); });
    btnIpRandom.addEventListener('click', randomizeIpGrids);
    if (btnIpPrint) btnIpPrint.addEventListener('click', () => window.print());
    btnIpCalc.addEventListener('click', submitIpCalc);

    function buildIpGrids() {
        const dim = parseInt(ipDimSel.value);
        buildVectorInputs(ipGridU, dim, 'ipu');
        buildVectorInputs(ipGridV, dim, 'ipv');
    }

    function randomizeIpGrids() {
        const dim = parseInt(ipDimSel.value);
        randomizeVectorInputs('ipu', dim);
        randomizeVectorInputs('ipv', dim);
    }

    function getIpVector(prefix, dim) {
        return Array.from({ length: dim }, (_, i) => document.getElementById(`${prefix}-${i}`)?.value.trim() || '0');
    }

    function submitIpCalc() {
        ipErrorAlert.classList.add('d-none');
        btnIpCalc.disabled = true;
        btnIpCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Computing...';

        const op = ipOpSel.value;
        const dim = parseInt(ipDimSel.value);
        const payload = {
            operation: op,
            vectorU: getIpVector('ipu', dim),
            vectorV: getIpVector('ipv', dim)
        };

        fetch('/orthogonality/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json().then(d => ({ ok: res.ok, data: d })))
        .then(({ ok, data }) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            ipPlaceholder.classList.add('d-none');
            ipStepsWrap.classList.remove('d-none');
            if (btnIpPrint) btnIpPrint.classList.remove('d-none');

            ipStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(ipStepsList, s));
            ipFinalAnswer.innerHTML = `\\[${data.result}\\]`;

            mathJaxUpdate([ipStepsList, ipFinalAnswer]);
        })
        .catch(err => {
            ipErrorMsg.innerText = err.message;
            ipErrorAlert.classList.remove('d-none');
        })
        .finally(() => {
            btnIpCalc.disabled = false;
            btnIpCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Compute Step-by-Step';
        });
    }

    // ════════════════════════════════════════════
    //  TAB 2 — GRAM-SCHMIDT PROCESS
    // ════════════════════════════════════════════
    const gsNumSel = document.getElementById('gs-num-vecs');
    const gsDimSel = document.getElementById('gs-dim');
    const gsContainer = document.getElementById('gs-vectors-container');
    const btnGsRandom = document.getElementById('btn-gs-random');
    const btnGsCalc = document.getElementById('btn-gs-calculate');
    const btnGsPrint = document.getElementById('btn-gs-print');

    const gsPlaceholder = document.getElementById('gs-placeholder');
    const gsStepsWrap = document.getElementById('gs-steps-wrap');
    const gsStepsList = document.getElementById('gs-steps-list');
    const gsFinalAnswer = document.getElementById('gs-final-answer');
    const gsPlotlyChart = document.getElementById('gs-plotly-chart');
    const gsErrorAlert = document.getElementById('gs-error-alert');
    const gsErrorMsg = document.getElementById('gs-error-msg');

    buildGsInputs();
    randomizeGsInputs();

    gsNumSel.addEventListener('change', () => { buildGsInputs(); randomizeGsInputs(); });
    gsDimSel.addEventListener('change', () => { buildGsInputs(); randomizeGsInputs(); });
    btnGsRandom.addEventListener('click', randomizeGsInputs);
    if (btnGsPrint) btnGsPrint.addEventListener('click', () => window.print());
    btnGsCalc.addEventListener('click', submitGsCalc);

    function buildGsInputs() {
        const k = parseInt(gsNumSel.value);
        const dim = parseInt(gsDimSel.value);
        gsContainer.innerHTML = '';
        for (let i = 0; i < k; i++) {
            const card = document.createElement('div');
            card.className = 'p-3 bg-light bg-opacity-25 rounded-3 border';
            card.innerHTML = `<h6 class="fw-bold text-primary mb-2">Vector v<sub>${i+1}</sub></h6>`;
            const row = document.createElement('div');
            row.className = 'd-flex gap-2';
            for (let d = 0; d < dim; d++) {
                const inp = document.createElement('input');
                inp.type = 'text'; inp.className = 'form-control form-control-sm text-center border-2';
                inp.id = `gs-v-${i}-${d}`; inp.value = '0';
                row.appendChild(inp);
            }
            card.appendChild(row);
            gsContainer.appendChild(card);
        }
    }

    function randomizeGsInputs() {
        const k = parseInt(gsNumSel.value);
        const dim = parseInt(gsDimSel.value);
        for (let i = 0; i < k; i++) {
            for (let d = 0; d < dim; d++) {
                const inp = document.getElementById(`gs-v-${i}-${d}`);
                if (inp) inp.value = Math.floor(Math.random() * 9) - 4;
            }
        }
    }

    function getGsVectors() {
        const k = parseInt(gsNumSel.value);
        const dim = parseInt(gsDimSel.value);
        const vecs = [];
        for (let i = 0; i < k; i++) {
            const v = [];
            for (let d = 0; d < dim; d++) {
                v.push(document.getElementById(`gs-v-${i}-${d}`)?.value.trim() || '0');
            }
            vecs.push(v);
        }
        return vecs;
    }

    function submitGsCalc() {
        gsErrorAlert.classList.add('d-none');
        btnGsCalc.disabled = true;
        btnGsCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Orthogonalizing...';

        fetch('/orthogonality/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ operation: 'gram_schmidt', vectors: getGsVectors() })
        })
        .then(res => res.json().then(d => ({ ok: res.ok, data: d })))
        .then(({ ok, data }) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            gsPlaceholder.classList.add('d-none');
            gsStepsWrap.classList.remove('d-none');
            if (btnGsPrint) btnGsPrint.classList.remove('d-none');

            gsStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(gsStepsList, s));
            gsFinalAnswer.innerHTML = `\\[${data.result}\\]`;

            if (data.plot_data) renderGsPlot(data.plot_data);
            mathJaxUpdate([gsStepsList, gsFinalAnswer]);
        })
        .catch(err => {
            gsErrorMsg.innerText = err.message;
            gsErrorAlert.classList.remove('d-none');
        })
        .finally(() => {
            btnGsCalc.disabled = false;
            btnGsCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Orthogonalize';
        });
    }

    function renderGsPlot(pd) {
        if (!window.Plotly) return;
        const is3D = pd.original[0].length >= 3;
        const isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
        const colors = ['#6366f1', '#22d3ee', '#ec4899', '#f59e0b', '#10b981'];
        const traces = [];

        const addVec = (vec, color, name, dash) => {
            const o = vec.map(() => 0);
            if (is3D) {
                traces.push({ type: 'scatter3d', mode: 'lines', x: [o[0], vec[0]], y: [o[1], vec[1]], z: [o[2] || 0, vec[2] || 0], line: { color, width: 5, dash: dash || 'solid' }, name });
            } else {
                traces.push({ type: 'scatter', mode: 'lines+markers', x: [o[0], vec[0]], y: [o[1], vec[1]], line: { color, width: 3 }, marker: { size: 8, color }, name });
            }
        };

        pd.original.forEach((v, i) => addVec(v, colors[i % colors.length], `v_${i+1} (original)`, 'dash'));
        pd.orthonormal.forEach((e, i) => addVec(e, colors[(i + pd.original.length) % colors.length], `e_${i+1} (orthonormal)`));

        const layout = {
            paper_bgcolor: isDark ? '#1e293b' : '#fff',
            plot_bgcolor: isDark ? '#1e293b' : '#f9fafb',
            font: { color: isDark ? '#f3f4f6' : '#1f2937', family: 'Inter, sans-serif' },
            margin: { l: 20, r: 20, t: 30, b: 30 },
            legend: { orientation: 'h', y: -0.2 }
        };

        Plotly.newPlot(gsPlotlyChart, traces, layout, { responsive: true, displayModeBar: false });
    }

    // ════════════════════════════════════════════
    //  UTILITIES
    // ════════════════════════════════════════════
    function buildVectorInputs(container, dim, prefix) {
        container.innerHTML = '';
        for (let i = 0; i < dim; i++) {
            const inp = document.createElement('input');
            inp.type = 'text'; inp.className = 'form-control form-control-sm text-center border-2';
            inp.id = `${prefix}-${i}`; inp.value = '0';
            container.appendChild(inp);
        }
    }

    function randomizeVectorInputs(prefix, dim) {
        for (let i = 0; i < dim; i++) {
            const inp = document.getElementById(`${prefix}-${i}`);
            if (inp) inp.value = Math.floor(Math.random() * 9) - 4;
        }
    }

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

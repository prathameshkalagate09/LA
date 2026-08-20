document.addEventListener('DOMContentLoaded', () => {
    const transRowsSel = document.getElementById('trans-rows');
    const transColsSel = document.getElementById('trans-cols');
    const transGridM1 = document.getElementById('trans-grid-M1');
    const transUInputs = document.getElementById('trans-u-inputs');
    const transVInputs = document.getElementById('trans-v-inputs');
    const transScalar = document.getElementById('trans-scalar');

    const btnTransRandom = document.getElementById('btn-trans-random');
    const btnTransCalc = document.getElementById('btn-trans-calculate');
    const btnTransPrint = document.getElementById('btn-trans-print');

    const transPlaceholder = document.getElementById('trans-placeholder');
    const transStepsWrap = document.getElementById('trans-steps-wrap');
    const transStepsList = document.getElementById('trans-steps-list');
    const transFinalAnswer = document.getElementById('trans-final-answer');
    const transErrorAlert = document.getElementById('trans-error-alert');
    const transErrorMsg = document.getElementById('trans-error-msg');

    const transDomainPlot = document.getElementById('trans-domain-plot');
    const transCodomainPlot = document.getElementById('trans-codomain-plot');
    const transPlotWrap = document.getElementById('trans-plot-wrap');

    buildInputs();
    randomizeInputs();

    transRowsSel.addEventListener('change', () => {
        buildInputs();
        randomizeInputs();
    });

    transColsSel.addEventListener('change', () => {
        buildInputs();
        randomizeInputs();
    });

    if (btnTransPrint) {
        btnTransPrint.addEventListener('click', () => window.print());
    }

    btnTransRandom.addEventListener('click', randomizeInputs);
    btnTransCalc.addEventListener('click', submitTransCalc);

    function getRows() {
        return parseInt(transRowsSel.value, 10);
    }

    function getCols() {
        return parseInt(transColsSel.value, 10);
    }

    function buildInputs() {
        const rows = getRows();
        const cols = getCols();

        buildMatrixGrid(transGridM1, rows, cols, 'tm1');
        buildVectorInputs(transUInputs, cols, 'tu');
        buildVectorInputs(transVInputs, cols, 'tv');
    }

    function randomizeInputs() {
        const rows = getRows();
        const cols = getCols();

        randomizeGrid('tm1', rows, cols);
        randomizeVector('tu', cols);
        randomizeVector('tv', cols);

        if (transScalar) {
            transScalar.value = Math.floor(Math.random() * 7) - 3;
            if (transScalar.value === '0') {
                transScalar.value = '2';
            }
        }
    }

    function buildMatrixGrid(container, rows, cols, prefix) {
        container.innerHTML = '';
        container.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const inp = document.createElement('input');
                inp.type = 'text';
                inp.className = 'matrix-cell';
                inp.id = `${prefix}-${r}-${c}`;
                inp.value = '0';
                container.appendChild(inp);
            }
        }
    }

    function buildVectorInputs(container, dim, prefix) {
        container.innerHTML = '';
        for (let i = 0; i < dim; i++) {
            const inp = document.createElement('input');
            inp.type = 'text';
            inp.className = 'matrix-cell';
            inp.id = `${prefix}-${i}`;
            inp.value = '0';
            inp.style.width = '70px';
            container.appendChild(inp);
        }
    }

    function randomizeGrid(prefix, rows, cols) {
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const el = document.getElementById(`${prefix}-${r}-${c}`);
                if (el) {
                    el.value = Math.floor(Math.random() * 9) - 4;
                }
            }
        }
    }

    function randomizeVector(prefix, dim) {
        for (let i = 0; i < dim; i++) {
            const el = document.getElementById(`${prefix}-${i}`);
            if (el) {
                el.value = Math.floor(Math.random() * 9) - 4;
            }
        }
    }

    function getMatrix(prefix, rows, cols) {
        const out = [];
        for (let r = 0; r < rows; r++) {
            out.push(
                Array.from({ length: cols }, (_, c) => {
                    const el = document.getElementById(`${prefix}-${r}-${c}`);
                    return el ? el.value.trim() || '0' : '0';
                })
            );
        }
        return out;
    }

    function getVector(prefix, dim) {
        return Array.from({ length: dim }, (_, i) => {
            const el = document.getElementById(`${prefix}-${i}`);
            return el ? el.value.trim() || '0' : '0';
        });
    }

    function submitTransCalc() {
        transErrorAlert.classList.add('d-none');
        btnTransCalc.disabled = true;
        btnTransCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Verifying...';

        const rows = getRows();
        const cols = getCols();

        const payload = {
            operation: 'linearity',
            matrixM: getMatrix('tm1', rows, cols),
            vectorU: getVector('tu', cols),
            vectorV: getVector('tv', cols),
            scalar: transScalar ? transScalar.value.trim() || '1' : '1'
        };

        fetch('/transformations/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
            .then(res => res.json().then(d => ({ ok: res.ok, data: d })))
            .then(({ ok, data }) => {
                if (!ok) {
                    throw new Error(data.error || 'Server error.');
                }

                transPlaceholder.classList.add('d-none');
                transStepsWrap.classList.remove('d-none');
                if (btnTransPrint) {
                    btnTransPrint.classList.remove('d-none');
                }

                transStepsList.innerHTML = '';
                data.steps.forEach(step => appendStep(transStepsList, step));
                transFinalAnswer.innerHTML = `\\[${data.result}\\]`;

                renderPlots(data.plot_data);

                if (window.MathJax && window.MathJax.typesetPromise) {
                    window.MathJax.typesetPromise([transStepsList, transFinalAnswer]).catch(console.error);
                }
            })
            .catch(err => {
                transErrorMsg.innerText = err.message;
                transErrorAlert.classList.remove('d-none');
            })
            .finally(() => {
                btnTransCalc.disabled = false;
                btnTransCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Verify Linearity';
            });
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

    function renderPlots(plotData) {
        if (!window.Plotly || !plotData || !plotData.domain || !plotData.codomain) {
            if (transPlotWrap) {
                transPlotWrap.classList.add('d-none');
            }
            return;
        }

        if (transPlotWrap) {
            transPlotWrap.classList.remove('d-none');
        }

        renderSinglePlot(transDomainPlot, plotData.domain, [
            ['u', '#6366f1'],
            ['v', '#22d3ee'],
            ['u_plus_v', '#10b981'],
            ['cu', '#f59e0b']
        ], 'Domain');

        renderSinglePlot(transCodomainPlot, plotData.codomain, [
            ['Tu', '#6366f1'],
            ['Tv', '#22d3ee'],
            ['T_u_plus_v', '#10b981'],
            ['Tu_plus_Tv', '#ec4899'],
            ['T_cu', '#f59e0b'],
            ['cTu', '#0ea5e9']
        ], 'Codomain');
    }

    function renderSinglePlot(container, payload, keysAndColors, titlePrefix) {
        const dim = payload.dimension;
        const is3D = dim === 3;
        const traces = [];

        keysAndColors.forEach(([key, color]) => {
            const vec = payload[key];
            if (!Array.isArray(vec)) {
                return;
            }
            const origin = vec.map(() => 0);

            if (is3D) {
                traces.push({
                    type: 'scatter3d',
                    mode: 'lines+markers',
                    x: [origin[0], vec[0]],
                    y: [origin[1], vec[1]],
                    z: [origin[2], vec[2]],
                    line: { color, width: 5 },
                    marker: { size: 4, color },
                    name: key
                });
            } else {
                traces.push({
                    type: 'scatter',
                    mode: 'lines+markers',
                    x: [origin[0], vec[0]],
                    y: [origin[1], vec[1]],
                    line: { color, width: 3 },
                    marker: { size: 8, color },
                    name: key
                });
            }
        });

        const isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
        const layout = {
            title: `${titlePrefix} (${dim}D)`,
            paper_bgcolor: isDark ? '#1e293b' : '#ffffff',
            plot_bgcolor: isDark ? '#1e293b' : '#f9fafb',
            font: { color: isDark ? '#f3f4f6' : '#1f2937', family: 'Outfit, sans-serif' },
            margin: { l: 24, r: 16, t: 36, b: 28 },
            legend: { orientation: 'h', y: -0.2 }
        };

        if (!is3D) {
            layout.xaxis = { zeroline: true, zerolinecolor: isDark ? '#475569' : '#d1d5db' };
            layout.yaxis = { zeroline: true, zerolinecolor: isDark ? '#475569' : '#d1d5db', scaleanchor: 'x' };
        }

        Plotly.newPlot(container, traces, layout, { responsive: true, displayModeBar: false });
    }
});

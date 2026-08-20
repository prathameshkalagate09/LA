// ═══════════════════════════════════════════════════
//  VECTORS & TRANSFORMATIONS — Main Controller
// ═══════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {

    // ── Tab Switcher ──────────────────────────────
    const tabs = document.querySelectorAll('#vec-tabs .nav-link');
    tabs.forEach(tab => {
        tab.addEventListener('click', e => {
            e.preventDefault();
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const target = tab.dataset.tab;
            document.querySelectorAll('.tab-content').forEach(tc => tc.classList.add('d-none'));
            document.getElementById(`tab-${target}`).classList.remove('d-none');
        });
    });

    // ════════════════════════════════════════════
    //  TAB 1 — BASIC VECTOR OPERATIONS
    // ════════════════════════════════════════════
    const vecDimSel = document.getElementById('vec-dim');
    const vecOpSel = document.getElementById('vec-operation');
    const scalarRow = document.getElementById('scalar-row');
    const vecVSection = document.getElementById('vec-v-section');
    const vecUInputs = document.getElementById('vec-u-inputs');
    const vecVInputs = document.getElementById('vec-v-inputs');
    const btnVecCalc = document.getElementById('btn-vec-calculate');
    const btnVecRandom = document.getElementById('btn-vec-random');
    const btnVecPrint = document.getElementById('btn-vec-print');
    const vecPlaceholder = document.getElementById('vec-placeholder');
    const vecStepsWrap = document.getElementById('vec-steps-wrap');
    const vecStepsList = document.getElementById('vec-steps-list');
    const vecFinalAnswer = document.getElementById('vec-final-answer');
    const vecErrorAlert = document.getElementById('vec-error-alert');
    const vecErrorMsg = document.getElementById('vec-error-msg');
    const vecPlotlyChart = document.getElementById('vec-plotly-chart');

    buildVecInputs();
    randomizeVecs();

    vecDimSel.addEventListener('change', () => { buildVecInputs(); randomizeVecs(); });

    vecOpSel.addEventListener('change', () => {
        const op = vecOpSel.value;
        const needsV = !['magnitude', 'scalar_mult'].includes(op);
        vecVSection.style.display = needsV ? '' : 'none';
        scalarRow.style.display = op === 'scalar_mult' ? '' : 'none';
        scalarRow.style.setProperty('display', op === 'scalar_mult' ? '' : 'none', 'important');
    });

    btnVecRandom.addEventListener('click', randomizeVecs);
    btnVecPrint.addEventListener('click', () => window.print());
    btnVecCalc.addEventListener('click', () => submitVecCalc());

    function getDim() { return parseInt(vecDimSel.value); }

    function buildVecInputs() {
        const dim = getDim();
        ['u', 'v'].forEach(type => {
            const container = type === 'u' ? vecUInputs : vecVInputs;
            container.innerHTML = '';
            for (let i = 0; i < dim; i++) {
                const inp = document.createElement('input');
                inp.type = 'text'; inp.className = 'matrix-cell'; inp.id = `vec-${type}-${i}`; inp.value = '0';
                inp.style.width = '70px'; inp.style.margin = '0 auto';
                container.appendChild(inp);
            }
        });
    }

    function randomizeVecs() {
        const dim = getDim();
        ['u', 'v'].forEach(type => {
            for (let i = 0; i < dim; i++) {
                const el = document.getElementById(`vec-${type}-${i}`);
                if (el) el.value = Math.floor(Math.random() * 13) - 6;
            }
        });
    }

    function getVec(type) {
        const dim = getDim();
        return Array.from({length: dim}, (_, i) => {
            const el = document.getElementById(`vec-${type}-${i}`);
            return el ? el.value.trim() : '0';
        });
    }

    function submitVecCalc() {
        vecErrorAlert.classList.add('d-none');
        btnVecCalc.disabled = true;
        btnVecCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Calculating...';

        const op = vecOpSel.value;
        const payload = { operation: op, vectorU: getVec('u') };
        if (!['magnitude', 'scalar_mult'].includes(op)) payload.vectorV = getVec('v');
        if (op === 'scalar_mult') payload.scalar = document.getElementById('vec-scalar').value;

        fetch('/vectors/calculate', {
            method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)
        })
        .then(r => r.json().then(d => ({ok: r.ok, data: d})))
        .then(({ok, data}) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            renderVecOutput(data);
        })
        .catch(err => {
            vecErrorMsg.innerText = err.message;
            vecErrorAlert.classList.remove('d-none');
        })
        .finally(() => {
            btnVecCalc.disabled = false;
            btnVecCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Calculate';
        });
    }

    function renderVecOutput(data) {
        vecStepsList.innerHTML = '';
        vecPlaceholder.classList.add('d-none');
        vecStepsWrap.classList.remove('d-none');
        btnVecPrint.classList.remove('d-none');

        data.steps.forEach(s => appendStep(vecStepsList, s));
        vecFinalAnswer.innerHTML = `\\[${data.result}\\]`;

        // Plotly Visualization
        if (data.plot_data) {
            renderVecPlot(data.plot_data, vecOpSel.value);
        } else {
            vecPlotlyChart.style.display = 'none';
        }

        mathJaxUpdate([vecStepsList, vecFinalAnswer]);
    }

    function renderVecPlot(pd, op) {
        vecPlotlyChart.style.display = '';
        const is3D = pd.u.length >= 3;

        const isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
        const paperBg = isDark ? '#1e293b' : '#ffffff';
        const plotBg = isDark ? '#1e293b' : '#f9fafb';
        const fontColor = isDark ? '#f3f4f6' : '#1f2937';

        const arrows = [];

        const addArrow = (vec, color, name, origin) => {
            if (!origin) origin = vec.map(() => 0);
            if (is3D) {
                arrows.push({
                    type: 'scatter3d', mode: 'lines+markers',
                    x: [origin[0], vec[0]], y: [origin[1], vec[1]], z: [origin[2] || 0, vec[2] || 0],
                    line: {color, width: 5}, marker: {size: 4, color},
                    name
                });
            } else {
                arrows.push({
                    type: 'scatter', mode: 'lines+markers',
                    x: [origin[0], vec[0]], y: [origin[1], vec[1]],
                    line: {color, width: 3}, marker: {size: 8, color, symbol: 'arrow', angleref: 'previous'},
                    name
                });
            }
        };

        if (op === 'projection' && pd.proj) {
            addArrow(pd.u, '#6366f1', 'u');
            addArrow(pd.v, '#22d3ee', 'v');
            addArrow(pd.proj, '#10b981', 'proj_v(u)');
            // Perpendicular error line from proj to u tip
            const origin = pd.proj;
            const tip = pd.u;
            if (is3D) {
                arrows.push({ type:'scatter3d', mode:'lines', x:[origin[0],tip[0]], y:[origin[1],tip[1]], z:[origin[2]||0,tip[2]||0], line:{color:'#f59e0b',dash:'dash',width:3}, name:'u - proj' });
            } else {
                arrows.push({ type:'scatter', mode:'lines', x:[origin[0],tip[0]], y:[origin[1],tip[1]], line:{color:'#f59e0b',dash:'dash',width:2}, name:'u - proj' });
            }
        } else if ((op === 'addition' || op === 'subtraction' || op === 'cross_product') && pd.result) {
            addArrow(pd.u, '#6366f1', 'u');
            addArrow(pd.v, '#22d3ee', 'v');
            addArrow(pd.result, '#10b981', `u ${pd.op || '×'} v`);
        } else {
            if (pd.u) addArrow(pd.u, '#6366f1', 'u');
            if (pd.v) addArrow(pd.v, '#22d3ee', 'v');
        }

        const layout = {
            paper_bgcolor: paperBg, plot_bgcolor: plotBg,
            font: {color: fontColor, family: 'Outfit, sans-serif'},
            margin: {l:30, r:30, t:30, b:30},
            legend: {orientation:'h', y:-0.1}
        };
        if (!is3D) {
            layout.xaxis = {zeroline:true, zerolinecolor:isDark?'#475569':'#d1d5db'};
            layout.yaxis = {zeroline:true, zerolinecolor:isDark?'#475569':'#d1d5db', scaleanchor:'x'};
        }

        Plotly.newPlot(vecPlotlyChart, arrows, layout, {responsive:true, displayModeBar:false});
    }

    // ════════════════════════════════════════════
    //  TAB 2 — VECTOR SPACES
    // ════════════════════════════════════════════
    const spaceRowsSel = document.getElementById('space-rows');
    const spaceColsSel = document.getElementById('space-cols');
    const spaceOpSel = document.getElementById('space-operation');
    const spaceGrid = document.getElementById('space-grid');
    const btnSpaceRandom = document.getElementById('btn-space-random');
    const btnSpaceCalc = document.getElementById('btn-space-calculate');
    const spacePlaceholder = document.getElementById('space-placeholder');
    const spaceStepsWrap = document.getElementById('space-steps-wrap');
    const spaceStepsList = document.getElementById('space-steps-list');
    const spaceFinalAnswer = document.getElementById('space-final-answer');
    const spaceErrorAlert = document.getElementById('space-error-alert');
    const spaceErrorMsg = document.getElementById('space-error-msg');

    const targetVecContainer = document.getElementById('target-vector-container');
    const spaceTargetVec = document.getElementById('space-target-vector');

    buildSpaceGrid(); randomizeSpaceGrid();
    spaceRowsSel.addEventListener('change', () => { buildSpaceGrid(); randomizeSpaceGrid(); });
    spaceColsSel.addEventListener('change', () => { buildSpaceGrid(); randomizeSpaceGrid(); });

    spaceOpSel.addEventListener('change', () => {
        const op = spaceOpSel.value;
        const needsTarget = (op === 'linear_combination' || op === 'span');
        if (targetVecContainer) {
            targetVecContainer.classList.toggle('d-none', !needsTarget);
        }
    });

    btnSpaceRandom.addEventListener('click', randomizeSpaceGrid);
    btnSpaceCalc.addEventListener('click', submitSpaceCalc);

    function buildSpaceGrid() {
        const rows = parseInt(spaceRowsSel.value), cols = parseInt(spaceColsSel.value);
        spaceGrid.innerHTML = ''; spaceGrid.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
            const inp = document.createElement('input');
            inp.type = 'text'; inp.className = 'matrix-cell'; inp.id = `sp-${r}-${c}`; inp.value = '0';
            spaceGrid.appendChild(inp);
        }
        // Build target vector cells (length = rows)
        if (spaceTargetVec) {
            spaceTargetVec.innerHTML = '';
            for (let r = 0; r < rows; r++) {
                const inp = document.createElement('input');
                inp.type = 'text'; inp.className = 'matrix-cell'; inp.id = `sp-target-${r}`; inp.value = '0';
                spaceTargetVec.appendChild(inp);
            }
        }
    }

    function randomizeSpaceGrid() {
        const rows = parseInt(spaceRowsSel.value), cols = parseInt(spaceColsSel.value);
        for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
            const el = document.getElementById(`sp-${r}-${c}`);
            if (el) el.value = Math.floor(Math.random() * 9) - 4;
        }
        for (let r = 0; r < rows; r++) {
            const el = document.getElementById(`sp-target-${r}`);
            if (el) el.value = Math.floor(Math.random() * 9) - 4;
        }
    }

    function getSpaceMatrix() {
        const rows = parseInt(spaceRowsSel.value), cols = parseInt(spaceColsSel.value);
        const mat = [];
        for (let r = 0; r < rows; r++) {
            mat.push(Array.from({length: cols}, (_, c) => document.getElementById(`sp-${r}-${c}`)?.value.trim() || '0'));
        }
        return mat;
    }

    function getSpaceTargetVector() {
        const rows = parseInt(spaceRowsSel.value);
        return Array.from({length: rows}, (_, r) => document.getElementById(`sp-target-${r}`)?.value.trim() || '0');
    }

    function submitSpaceCalc() {
        spaceErrorAlert.classList.add('d-none');
        btnSpaceCalc.disabled = true; btnSpaceCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Analyzing...';
        const op = spaceOpSel.value;
        const mat = getSpaceMatrix();
        let payload = {};

        if (op === 'row_column_space') {
            payload = { operation: op, matrixA: mat };
        } else {
            // Vectors: convert columns of grid into list of column vectors
            const cols = parseInt(spaceColsSel.value);
            const rows = parseInt(spaceRowsSel.value);
            const vecs = [];
            for (let c = 0; c < cols; c++) {
                const colVec = [];
                for (let r = 0; r < rows; r++) {
                    colVec.push(mat[r][c]);
                }
                vecs.push(colVec);
            }
            payload = { operation: op, vectors: vecs };
            if (op === 'linear_combination' || op === 'span') {
                payload.targetVector = getSpaceTargetVector();
            }
        }

        fetch('/vectors/calculate', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) })
        .then(r => r.json().then(d => ({ok:r.ok, data:d})))
        .then(({ok, data}) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            spacePlaceholder.classList.add('d-none');
            spaceStepsWrap.classList.remove('d-none');
            spaceStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(spaceStepsList, s));
            spaceFinalAnswer.innerHTML = `\\[${data.result}\\]`;
            mathJaxUpdate([spaceStepsList, spaceFinalAnswer]);
        })
        .catch(err => { spaceErrorMsg.innerText = err.message; spaceErrorAlert.classList.remove('d-none'); })
        .finally(() => { btnSpaceCalc.disabled = false; btnSpaceCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Analyze'; });
    }



    // ════════════════════════════════════════════
    //  TAB 4 — GRAM-SCHMIDT
    // ════════════════════════════════════════════
    const gsNumVecsSel = document.getElementById('gs-num-vecs');
    const gsDimSel = document.getElementById('gs-dim');
    const gsVecsContainer = document.getElementById('gs-vectors-container');
    const btnGsRandom = document.getElementById('btn-gs-random');
    const btnGsExample = document.getElementById('btn-gs-example');
    const btnGsCalc = document.getElementById('btn-gs-calculate');
    const gsPlaceholder = document.getElementById('gs-placeholder');
    const gsStepsWrap = document.getElementById('gs-steps-wrap');
    const gsStepsList = document.getElementById('gs-steps-list');
    const gsFinalAnswer = document.getElementById('gs-final-answer');
    const gsErrorAlert = document.getElementById('gs-error-alert');
    const gsErrorMsg = document.getElementById('gs-error-msg');
    const gsPlotlyChart = document.getElementById('gs-plotly-chart');

    buildGsInputs(); randomizeGsInputs();
    gsNumVecsSel.addEventListener('change', () => { buildGsInputs(); randomizeGsInputs(); });
    gsDimSel.addEventListener('change', () => { buildGsInputs(); randomizeGsInputs(); });
    btnGsRandom.addEventListener('click', randomizeGsInputs);
    btnGsExample.addEventListener('click', loadGsExample);
    btnGsCalc.addEventListener('click', submitGsCalc);

    function buildGsInputs() {
        const k = parseInt(gsNumVecsSel.value), dim = parseInt(gsDimSel.value);
        gsVecsContainer.innerHTML = '';
        for (let i = 0; i < k; i++) {
            const group = document.createElement('div');
            group.innerHTML = `<label class="form-label small fw-semibold text-muted mb-1">v${i+1}</label><div class="d-flex gap-1 flex-wrap">` +
                Array.from({length: dim}, (_, d) => `<input type="text" class="matrix-cell" id="gs-v${i}-d${d}" value="0" style="width:55px;">`).join('') + '</div>';
            gsVecsContainer.appendChild(group);
        }
    }
    function randomizeGsInputs() {
        const k = parseInt(gsNumVecsSel.value), dim = parseInt(gsDimSel.value);
        for (let i = 0; i < k; i++) for (let d = 0; d < dim; d++) {
            const el = document.getElementById(`gs-v${i}-d${d}`);
            if (el) el.value = Math.floor(Math.random() * 7) - 3;
        }
    }
    function loadGsExample() {
        gsNumVecsSel.value = 3; gsDimSel.value = 3; buildGsInputs();
        const ex = [['1','1','0'],['1','0','1'],['0','1','1']];
        ex.forEach((vec, i) => vec.forEach((val, d) => {
            const el = document.getElementById(`gs-v${i}-d${d}`);
            if (el) el.value = val;
        }));
    }
    function getGsVectors() {
        const k = parseInt(gsNumVecsSel.value), dim = parseInt(gsDimSel.value);
        return Array.from({length:k}, (_, i) => Array.from({length:dim}, (__, d) => document.getElementById(`gs-v${i}-d${d}`)?.value.trim() || '0'));
    }
    function submitGsCalc() {
        gsErrorAlert.classList.add('d-none');
        btnGsCalc.disabled = true; btnGsCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Orthogonalizing...';
        fetch('/vectors/calculate', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({operation:'gram_schmidt', vectors:getGsVectors()}) })
        .then(r => r.json().then(d => ({ok:r.ok, data:d})))
        .then(({ok, data}) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            gsPlaceholder.classList.add('d-none'); gsStepsWrap.classList.remove('d-none');
            gsStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(gsStepsList, s));
            gsFinalAnswer.innerHTML = `\\[${data.result}\\]`;
            if (data.plot_data) renderGsPlot(data.plot_data);
            mathJaxUpdate([gsStepsList, gsFinalAnswer]);
        })
        .catch(err => { gsErrorMsg.innerText = err.message; gsErrorAlert.classList.remove('d-none'); })
        .finally(() => { btnGsCalc.disabled = false; btnGsCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Orthogonalize'; });
    }

    function renderGsPlot(pd) {
        const is3D = pd.original[0].length >= 3;
        const isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
        const colors = ['#6366f1', '#22d3ee', '#ec4899', '#f59e0b', '#10b981'];
        const traces = [];
        const addVec = (vec, color, name, dash) => {
            const o = vec.map(() => 0);
            if (is3D) {
                traces.push({ type:'scatter3d', mode:'lines', x:[o[0],vec[0]], y:[o[1],vec[1]], z:[o[2]||0,vec[2]||0], line:{color, width:5, dash:dash||'solid'}, name });
            } else {
                traces.push({ type:'scatter', mode:'lines+markers', x:[o[0],vec[0]], y:[o[1],vec[1]], line:{color, width:3}, marker:{size:8,color}, name });
            }
        };
        pd.original.forEach((v,i) => addVec(v, colors[i % colors.length], `v${i+1} (original)`, 'dash'));
        pd.orthonormal.forEach((e,i) => addVec(e, colors[(i+pd.original.length) % colors.length], `e${i+1} (orthonormal)`));
        const layout = {
            paper_bgcolor: isDark ? '#1e293b' : '#fff', plot_bgcolor: isDark ? '#1e293b' : '#f9fafb',
            font: {color: isDark ? '#f3f4f6' : '#1f2937', family:'Outfit,sans-serif'},
            margin:{l:20,r:20,t:30,b:30}, legend:{orientation:'h',y:-0.2}
        };
        Plotly.newPlot(gsPlotlyChart, traces, layout, {responsive:true, displayModeBar:false});
    }

    // ════════════════════════════════════════════
    //  TAB 5 — CRAMER'S RULE
    // ════════════════════════════════════════════
    const crSizeSel = document.getElementById('cr-size');
    const crGridA = document.getElementById('cr-grid-A');
    const crGridB = document.getElementById('cr-grid-b');
    const btnCrRandom = document.getElementById('btn-cr-random');
    const btnCrCalc = document.getElementById('btn-cr-calculate');
    const crPlaceholder = document.getElementById('cr-placeholder');
    const crStepsWrap = document.getElementById('cr-steps-wrap');
    const crStepsList = document.getElementById('cr-steps-list');
    const crFinalAnswer = document.getElementById('cr-final-answer');
    const crErrorAlert = document.getElementById('cr-error-alert');
    const crErrorMsg = document.getElementById('cr-error-msg');

    buildCrGrids(); randomizeCrGrids();
    crSizeSel.addEventListener('change', () => { buildCrGrids(); randomizeCrGrids(); });
    btnCrRandom.addEventListener('click', randomizeCrGrids);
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
        btnCrCalc.disabled = true; btnCrCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Solving...';
        const n = parseInt(crSizeSel.value);
        const matA = Array.from({length:n}, (_, r) => Array.from({length:n}, (__, c) => document.getElementById(`cr-A-${r}-${c}`)?.value.trim() || '0'));
        const vecB = Array.from({length:n}, (_, r) => document.getElementById(`cr-b-${r}`)?.value.trim() || '0');

        fetch('/vectors/calculate', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({operation:'cramers_rule', matrixA:matA, vectorB:vecB}) })
        .then(r => r.json().then(d => ({ok:r.ok, data:d})))
        .then(({ok, data}) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            crPlaceholder.classList.add('d-none'); crStepsWrap.classList.remove('d-none');
            crStepsList.innerHTML = '';
            data.steps.forEach(s => appendStep(crStepsList, s));
            crFinalAnswer.innerHTML = `\\[${data.result}\\]`;
            mathJaxUpdate([crStepsList, crFinalAnswer]);
        })
        .catch(err => { crErrorMsg.innerText = err.message; crErrorAlert.classList.remove('d-none'); })
        .finally(() => { btnCrCalc.disabled = false; btnCrCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Apply Cramer\'s Rule'; });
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

    function buildGenericGrid(container, rows, cols, prefix) {
        container.innerHTML = ''; container.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
            const inp = document.createElement('input');
            inp.type = 'text'; inp.className = 'matrix-cell'; inp.id = `${prefix}-${r}-${c}`; inp.value = '0';
            container.appendChild(inp);
        }
    }
    function randomizeGenericGrid(prefix, rows, cols) {
        for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
            const el = document.getElementById(`${prefix}-${r}-${c}`);
            if (el) el.value = Math.floor(Math.random() * 9) - 4;
        }
    }
});

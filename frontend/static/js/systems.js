document.addEventListener('DOMContentLoaded', () => {
    const rowsSel = document.getElementById('sys-rows');
    const colsSel = document.getElementById('sys-cols');
    const opSel = document.getElementById('sys-operation');
    const gridA = document.getElementById('sys-grid-A');
    const gridB = document.getElementById('sys-grid-b');
    const btnCalc = document.getElementById('btn-sys-calculate');
    const btnRandom = document.getElementById('btn-sys-random');
    const btnInfinite = document.getElementById('btn-sys-infinite');
    const btnInconsistent = document.getElementById('btn-sys-inconsistent');
    const btnPrint = document.getElementById('btn-sys-print');

    const errorAlert = document.getElementById('sys-error-alert');
    const errorMsg = document.getElementById('sys-error-msg');
    const placeholder = document.getElementById('sys-placeholder');
    const stepsContainer = document.getElementById('sys-steps-container');
    const stepsList = document.getElementById('sys-steps-list');
    const finalAnswer = document.getElementById('sys-final-answer');
    const solutionBadge = document.getElementById('sys-solution-badge');

    // Initialize grids
    buildGrids();
    randomizeInputs();

    rowsSel.addEventListener('change', () => { buildGrids(); randomizeInputs(); });
    colsSel.addEventListener('change', () => { buildGrids(); randomizeInputs(); });

    btnRandom.addEventListener('click', randomizeInputs);
    btnPrint.addEventListener('click', () => window.print());

    btnInfinite.addEventListener('click', () => {
        // Load a 3x3 system with infinite solutions
        rowsSel.value = 3; colsSel.value = 3; buildGrids();
        const Avals = [['1','1','1'],['2','2','2'],['3','3','3']];
        const bvals = ['1','2','3'];
        loadValues(Avals, bvals);
    });

    btnInconsistent.addEventListener('click', () => {
        rowsSel.value = 2; colsSel.value = 2; buildGrids();
        const Avals = [['1','2'],['2','4']];
        const bvals = ['1','5'];
        loadValues(Avals, bvals);
    });

    btnCalc.addEventListener('click', submitCalculation);

    function getRows() { return parseInt(rowsSel.value); }
    function getCols() { return parseInt(colsSel.value); }

    function buildGrids() {
        const rows = getRows(), cols = getCols();
        // Matrix A grid
        gridA.innerHTML = '';
        gridA.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const inp = document.createElement('input');
                inp.type = 'text';
                inp.className = 'matrix-cell';
                inp.id = `sys-A-${r}-${c}`;
                inp.value = '0';
                gridA.appendChild(inp);
            }
        }
        // Vector b column
        gridB.innerHTML = '';
        for (let r = 0; r < rows; r++) {
            const inp = document.createElement('input');
            inp.type = 'text';
            inp.className = 'matrix-cell';
            inp.id = `sys-b-${r}`;
            inp.value = '0';
            gridB.appendChild(inp);
        }
    }

    function randomizeInputs() {
        const rows = getRows(), cols = getCols();
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const el = document.getElementById(`sys-A-${r}-${c}`);
                if (el) el.value = Math.floor(Math.random() * 13) - 6;
            }
            const bEl = document.getElementById(`sys-b-${r}`);
            if (bEl) bEl.value = Math.floor(Math.random() * 13) - 6;
        }
    }

    function loadValues(Avals, bvals) {
        const rows = getRows(), cols = getCols();
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const el = document.getElementById(`sys-A-${r}-${c}`);
                if (el && Avals[r] && Avals[r][c] !== undefined) el.value = Avals[r][c];
            }
            const bEl = document.getElementById(`sys-b-${r}`);
            if (bEl && bvals[r] !== undefined) bEl.value = bvals[r];
        }
    }

    function getMatrixA() {
        const rows = getRows(), cols = getCols();
        const mat = [];
        for (let r = 0; r < rows; r++) {
            const row = [];
            for (let c = 0; c < cols; c++) {
                const el = document.getElementById(`sys-A-${r}-${c}`);
                row.push(el ? el.value.trim() : '0');
            }
            mat.push(row);
        }
        return mat;
    }

    function getVectorB() {
        const rows = getRows();
        const vec = [];
        for (let r = 0; r < rows; r++) {
            const el = document.getElementById(`sys-b-${r}`);
            vec.push(el ? el.value.trim() : '0');
        }
        return vec;
    }

    function submitCalculation() {
        errorAlert.classList.add('d-none');
        btnCalc.disabled = true;
        btnCalc.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Solving...';

        const payload = {
            operation: opSel.value,
            matrixA: getMatrixA(),
            vectorB: getVectorB()
        };

        fetch('/systems/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(r => r.json().then(d => ({ ok: r.ok, data: d })))
        .then(({ ok, data }) => {
            if (!ok) throw new Error(data.error || 'Server error.');
            renderOutput(data);
        })
        .catch(err => {
            errorMsg.innerText = err.message;
            errorAlert.classList.remove('d-none');
            placeholder.classList.remove('d-none');
            stepsContainer.classList.add('d-none');
        })
        .finally(() => {
            btnCalc.disabled = false;
            btnCalc.innerHTML = '<i class="bi bi-cpu me-1"></i> Solve Step-by-Step';
        });
    }

    function renderOutput(data) {
        stepsList.innerHTML = '';
        solutionBadge.innerHTML = '';
        placeholder.classList.add('d-none');
        stepsContainer.classList.remove('d-none');
        btnPrint.classList.remove('d-none');

        // Badge for solution type
        if (data.solution_type) {
            const badges = {
                unique: ['bg-success', 'bi-check-circle-fill', 'Unique Solution'],
                infinite: ['bg-warning text-dark', 'bi-infinity', 'Infinitely Many Solutions'],
                inconsistent: ['bg-danger', 'bi-x-circle-fill', 'No Solution (Inconsistent)']
            };
            const b = badges[data.solution_type] || ['bg-secondary', 'bi-info-circle', 'Unknown'];
            solutionBadge.innerHTML = `<span class="badge ${b[0]} fs-6 px-3 py-2"><i class="bi ${b[1]} me-2"></i>${b[2]}</span>`;
        }

        data.steps.forEach(step => {
            const div = document.createElement('div');
            div.className = 'step-item';
            div.innerHTML = `
                <p class="fw-bold mb-1 text-primary">${step.label}</p>
                ${step.explanation ? `<p class="text-muted small mb-2">${step.explanation}</p>` : ''}
                <div class="mathjax-output text-center rounded border shadow-sm p-2">\\[ ${step.latex} \\]</div>
            `;
            stepsList.appendChild(div);
        });

        finalAnswer.innerHTML = `\\[ ${data.result} \\]`;

        if (window.MathJax && window.MathJax.typesetPromise) {
            window.MathJax.typesetPromise([stepsList, finalAnswer, solutionBadge]).catch(console.error);
        }
    }
});

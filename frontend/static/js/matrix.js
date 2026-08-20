document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const opSelect = document.getElementById('operation-select');
    const scalarContainer = document.getElementById('scalar-input-container');
    const scalarInput = document.getElementById('scalar-input');
    
    const matrixBSection = document.getElementById('matrixB-section');
    
    const rowsA = document.getElementById('matrixA-rows');
    const colsA = document.getElementById('matrixA-cols');
    const gridA = document.getElementById('matrixA-grid');
    const btnRandomA = document.getElementById('btn-random-A');
    
    const rowsB = document.getElementById('matrixB-rows');
    const colsB = document.getElementById('matrixB-cols');
    const gridB = document.getElementById('matrixB-grid');
    const btnRandomB = document.getElementById('btn-random-B');
    
    const btnCalculate = document.getElementById('btn-calculate');
    const btnPrintPDF = document.getElementById('btn-print-pdf');
    
    const placeholder = document.getElementById('output-placeholder');
    const stepsContainer = document.getElementById('output-steps-container');
    const stepsList = document.getElementById('steps-list');
    const finalAnswer = document.getElementById('final-answer-latex');
    
    const errorAlert = document.getElementById('calc-error-alert');
    const errorMsg = document.getElementById('calc-error-msg');

    // Initialize grids
    buildGrid('A', parseInt(rowsA.value), parseInt(colsA.value));
    buildGrid('B', parseInt(rowsB.value), parseInt(colsB.value));
    randomizeMatrix('A');
    randomizeMatrix('B');
    
    // Listeners for size changes
    rowsA.addEventListener('change', () => {
        const r = parseInt(rowsA.value);
        const c = parseInt(colsA.value);
        buildGrid('A', r, c);
        randomizeMatrix('A');
        syncMultiplicationDimensions();
    });
    
    colsA.addEventListener('change', () => {
        const r = parseInt(rowsA.value);
        const c = parseInt(colsA.value);
        buildGrid('A', r, c);
        randomizeMatrix('A');
        syncMultiplicationDimensions();
    });
    
    rowsB.addEventListener('change', () => {
        const r = parseInt(rowsB.value);
        const c = parseInt(colsB.value);
        buildGrid('B', r, c);
        randomizeMatrix('B');
    });
    
    colsB.addEventListener('change', () => {
        const r = parseInt(rowsB.value);
        const c = parseInt(colsB.value);
        buildGrid('B', r, c);
        randomizeMatrix('B');
    });
    
    // Toggle operation inputs
    opSelect.addEventListener('change', () => {
        const op = opSelect.value;
        
        // Hide/Show Matrix B Section
        if (op === 'addition' || op === 'subtraction' || op === 'multiplication') {
            matrixBSection.classList.remove('d-none');
        } else {
            matrixBSection.classList.add('d-none');
        }
        
        // Hide/Show Scalar Input
        if (op === 'scalar_mult') {
            scalarContainer.classList.remove('d-none');
        } else {
            scalarContainer.classList.add('d-none');
        }
        
        syncMultiplicationDimensions();
    });

    // Randomize Buttons
    btnRandomA.addEventListener('click', () => randomizeMatrix('A'));
    btnRandomB.addEventListener('click', () => randomizeMatrix('B'));
    
    // Print PDF
    btnPrintPDF.addEventListener('click', () => {
        window.print();
    });

    // Helper functions
    function buildGrid(type, rows, cols) {
        const grid = type === 'A' ? gridA : gridB;
        grid.innerHTML = '';
        grid.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const cell = document.createElement('input');
                cell.type = 'text';
                cell.className = 'matrix-cell';
                cell.id = `matrix-${type}-${r}-${c}`;
                cell.value = '0';
                grid.appendChild(cell);
            }
        }
    }
    
    function randomizeMatrix(type) {
        const rows = parseInt(type === 'A' ? rowsA.value : rowsB.value);
        const cols = parseInt(type === 'A' ? colsA.value : colsB.value);
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const input = document.getElementById(`matrix-${type}-${r}-${c}`);
                if (input) {
                    // Random values between -9 and 9
                    input.value = Math.floor(Math.random() * 19) - 9;
                }
            }
        }
    }
    
    function syncMultiplicationDimensions() {
        const op = opSelect.value;
        if (op === 'multiplication') {
            // Matrix B rows must equal Matrix A cols
            const colsVal = colsA.value;
            rowsB.value = colsVal;
            buildGrid('B', parseInt(rowsB.value), parseInt(colsB.value));
            randomizeMatrix('B');
            // Disable manual row adjustment for B during multiplication to avoid mismatch
            rowsB.disabled = true;
        } else {
            rowsB.disabled = false;
        }
    }
    
    function getMatrixValues(type) {
        const rows = parseInt(type === 'A' ? rowsA.value : rowsB.value);
        const cols = parseInt(type === 'A' ? colsA.value : colsB.value);
        const matrix = [];
        
        for (let r = 0; r < rows; r++) {
            const rowVal = [];
            for (let c = 0; c < cols; c++) {
                const cell = document.getElementById(`matrix-${type}-${r}-${c}`);
                rowVal.push(cell.value.trim());
            }
            matrix.push(rowVal);
        }
        return matrix;
    }
    
    // Submit Calculation
    btnCalculate.addEventListener('click', () => {
        errorAlert.classList.add('d-none');
        btnCalculate.disabled = true;
        btnCalculate.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span> Calculating...';
        
        const payload = {
            operation: opSelect.value,
            matrixA: getMatrixValues('A')
        };
        
        if (opSelect.value === 'addition' || opSelect.value === 'subtraction' || opSelect.value === 'multiplication') {
            payload.matrixB = getMatrixValues('B');
        } else if (opSelect.value === 'scalar_mult') {
            payload.scalar = scalarInput.value;
        }
        
        fetch('/matrix/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        })
        .then(response => {
            return response.json().then(data => {
                if (!response.ok) {
                    throw new Error(data.error || 'Server error occurred.');
                }
                return data;
            });
        })
        .then(data => {
            renderOutputSteps(data);
        })
        .catch(error => {
            errorMsg.innerText = error.message;
            errorAlert.classList.remove('d-none');
            placeholder.classList.remove('d-none');
            stepsContainer.classList.add('d-none');
        })
        .finally(() => {
            btnCalculate.disabled = false;
            btnCalculate.innerHTML = '<i class="bi bi-cpu me-1"></i> Calculate Step-by-Step';
        });
    });
    
    function renderOutputSteps(data) {
        stepsList.innerHTML = '';
        placeholder.classList.add('d-none');
        stepsContainer.classList.remove('d-none');
        btnPrintPDF.classList.remove('d-none');
        
        data.steps.forEach(step => {
            const stepDiv = document.createElement('div');
            stepDiv.className = 'step-item';
            
            const stepTitle = document.createElement('p');
            stepTitle.className = 'fw-bold mb-1 text-primary';
            stepTitle.innerText = step.label;
            stepDiv.appendChild(stepTitle);
            
            if (step.explanation) {
                const stepDesc = document.createElement('p');
                stepDesc.className = 'text-muted small mb-2';
                stepDesc.innerText = step.explanation;
                stepDiv.appendChild(stepDesc);
            }
            
            const stepMath = document.createElement('div');
            stepMath.className = 'mathjax-output text-center rounded border shadow-sm';
            stepMath.innerText = `\\[ ${step.latex} \\]`;
            stepDiv.appendChild(stepMath);
            
            stepsList.appendChild(stepDiv);
        });
        
        // Render Final Answer
        finalAnswer.innerText = `\\[ ${data.result} \\]`;
        
        // Trigger MathJax re-render
        if (window.MathJax && window.MathJax.typesetPromise) {
            window.MathJax.typesetPromise([stepsList, finalAnswer])
            .catch(err => console.error('MathJax formatting error:', err));
        }
    }
});

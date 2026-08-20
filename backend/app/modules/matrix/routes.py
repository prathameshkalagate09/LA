from flask import Blueprint, render_template, request, jsonify
from app.modules.matrix.services import (
    step_matrix_addition,
    step_scalar_multiplication,
    step_matrix_multiplication,
    step_matrix_transpose,
    step_matrix_trace,
    step_matrix_determinant,
    step_matrix_cofactor,
    step_matrix_adjoint,
    step_matrix_inverse
)

matrix_bp = Blueprint('matrix', __name__)

@matrix_bp.route('/')
def index():
    return render_template('matrix/index.html')

@matrix_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    
    operation = data.get('operation')
    matrix_a = data.get('matrixA')
    matrix_b = data.get('matrixB')
    scalar = data.get('scalar')
    
    if not operation or not matrix_a:
        return jsonify({'error': 'Missing required operation or matrix A input.'}), 400
        
    try:
        if operation == 'addition':
            if not matrix_b:
                return jsonify({'error': 'Matrix B is required for addition.'}), 400
            res = step_matrix_addition(matrix_a, matrix_b, subtract=False)
            
        elif operation == 'subtraction':
            if not matrix_b:
                return jsonify({'error': 'Matrix B is required for subtraction.'}), 400
            res = step_matrix_addition(matrix_a, matrix_b, subtract=True)
            
        elif operation == 'scalar_mult':
            if scalar is None or str(scalar).strip() == '':
                return jsonify({'error': 'Scalar value is required.'}), 400
            res = step_scalar_multiplication(matrix_a, str(scalar))
            
        elif operation == 'multiplication':
            if not matrix_b:
                return jsonify({'error': 'Matrix B is required for multiplication.'}), 400
            res = step_matrix_multiplication(matrix_a, matrix_b)
            
        elif operation == 'transpose':
            res = step_matrix_transpose(matrix_a)
            
        elif operation == 'trace':
            res = step_matrix_trace(matrix_a)
            
        elif operation == 'determinant':
            res = step_matrix_determinant(matrix_a)
            
        elif operation == 'cofactor':
            res = step_matrix_cofactor(matrix_a)
            
        elif operation == 'adjoint':
            res = step_matrix_adjoint(matrix_a)
            
        elif operation == 'inverse':
            res = step_matrix_inverse(matrix_a)
            
        else:
            return jsonify({'error': f'Unsupported matrix operation: {operation}'}), 400
            
    except ValueError as val_err:
        return jsonify({'error': str(val_err)}), 400
    except Exception as exc:
        return jsonify({'error': f'Calculation Error: {str(exc)}'}), 500

    return jsonify(res)

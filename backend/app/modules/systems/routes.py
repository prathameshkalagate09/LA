from flask import Blueprint, render_template, request, jsonify
from app.modules.systems.services import (
    solve_system_gauss_jordan
)

systems_bp = Blueprint('systems', __name__)


@systems_bp.route('/')
def index():
    return render_template('systems/index.html')


@systems_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    operation = data.get('operation', 'solve')
    matrix_a = data.get('matrixA')
    vector_b = data.get('vectorB')

    if not matrix_a or not vector_b:
        return jsonify({'error': 'Both coefficient matrix A and constant vector b are required.'}), 400

    try:
        if operation == 'solve' or operation == 'gauss_jordan':
            res = solve_system_gauss_jordan(matrix_a, vector_b)
        else:
            return jsonify({'error': f'Unknown operation: {operation}'}), 400

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Calculation error: {str(e)}'}), 500

    return jsonify(res)

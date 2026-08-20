from flask import Blueprint, render_template, request, jsonify
from app.modules.transformations.services import (
    step_linearity_verification
)

transformations_bp = Blueprint('transformations', __name__)


@transformations_bp.route('/')
def index():
    return render_template('transformations/index.html')


@transformations_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    operation = data.get('operation', 'linearity')

    try:
        if operation == 'linearity':
            matrix_m = data.get('matrixM')
            vector_u = data.get('vectorU')
            vector_v = data.get('vectorV')

            if not matrix_m or not vector_u or not vector_v:
                return jsonify({'error': 'Provide matrixM, vectorU, and vectorV for linearity verification.'}), 400

            res = step_linearity_verification(matrix_m, vector_u, vector_v, data.get('scalar', '1'))
        else:
            return jsonify({'error': f'Unsupported operation: {operation}'}), 400

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Calculation error: {str(e)}'}), 500

    return jsonify(res)

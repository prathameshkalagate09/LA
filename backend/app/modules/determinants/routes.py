from flask import Blueprint, render_template, request, jsonify
from app.modules.determinants.services import step_cramers_rule

determinants_bp = Blueprint('determinants', __name__)


@determinants_bp.route('/')
def index():
    return render_template('determinants/index.html')


@determinants_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    operation = data.get('operation')

    if not operation:
        return jsonify({'error': 'Operation is required.'}), 400

    try:
        if operation == 'cramers_rule':
            matrix_a = data.get('matrixA')
            vector_b = data.get('vectorB')
            if not matrix_a or not vector_b:
                return jsonify({'error': 'Provide "matrixA" and "vectorB".'}), 400
            res = step_cramers_rule(matrix_a, vector_b)

        else:
            return jsonify({'error': f'Unsupported operation: {operation}'}), 400

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Calculation error: {str(e)}'}), 500

    return jsonify(res)

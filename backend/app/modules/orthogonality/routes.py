from flask import Blueprint, render_template, request, jsonify
from app.modules.orthogonality.services import (
    step_inner_product,
    step_orthogonal_projection,
    step_gram_schmidt
)

orthogonality_bp = Blueprint('orthogonality', __name__)


@orthogonality_bp.route('/')
def index():
    return render_template('orthogonality/index.html')


@orthogonality_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    operation = data.get('operation')

    if not operation:
        return jsonify({'error': 'Operation is required.'}), 400

    try:
        if operation == 'inner_product':
            if not data.get('vectorU') or not data.get('vectorV'):
                return jsonify({'error': 'Provide vectors vectorU and vectorV.'}), 400
            res = step_inner_product(data['vectorU'], data['vectorV'], data.get('matrixW'))

        elif operation == 'projection':
            if not data.get('vectorU') or not data.get('vectorV'):
                return jsonify({'error': 'Provide vectors vectorU and vectorV.'}), 400
            res = step_orthogonal_projection(data['vectorU'], data['vectorV'])

        elif operation == 'gram_schmidt':
            if not data.get('vectors'):
                return jsonify({'error': 'Provide a list of vectors under "vectors".'}), 400
            res = step_gram_schmidt(data['vectors'])

        else:
            return jsonify({'error': f'Unsupported operation: {operation}'}), 400

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Calculation error: {str(e)}'}), 500

    return jsonify(res)

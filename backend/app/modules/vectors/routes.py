from flask import Blueprint, render_template, request, jsonify
from app.modules.vectors.services import (
    step_vector_addition,
    step_scalar_mult,
    step_dot_product,
    step_cross_product,
    step_magnitude,
    step_angle_between,
    step_projection,
    step_linear_transformation_analysis,
    step_transformation_composition
)

vectors_bp = Blueprint('vectors', __name__)


@vectors_bp.route('/')
def index():
    return render_template('vectors/index.html')


@vectors_bp.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    operation = data.get('operation')

    if not operation:
        return jsonify({'error': 'Operation is required.'}), 400

    try:
        if operation == 'addition':
            res = step_vector_addition(data['vectorU'], data['vectorV'], subtract=False)
        elif operation == 'subtraction':
            res = step_vector_addition(data['vectorU'], data['vectorV'], subtract=True)
        elif operation == 'scalar_mult':
            res = step_scalar_mult(data['vectorU'], str(data.get('scalar', '1')))
        elif operation == 'dot_product':
            res = step_dot_product(data['vectorU'], data['vectorV'])
        elif operation == 'cross_product':
            res = step_cross_product(data['vectorU'], data['vectorV'])
        elif operation == 'magnitude':
            res = step_magnitude(data['vectorU'])
        elif operation == 'angle':
            res = step_angle_between(data['vectorU'], data['vectorV'])
        elif operation == 'projection':
            res = step_projection(data['vectorU'], data['vectorV'])
        elif operation == 'transformation':
            if not data.get('matrixM'):
                return jsonify({'error': 'Provide transformation matrix M under "matrixM".'}), 400
            res = step_linear_transformation_analysis(data['matrixM'])
        elif operation == 'composition':
            if not data.get('matrixM1') or not data.get('matrixM2'):
                return jsonify({'error': 'Provide both M1 and M2 for composition.'}), 400
            res = step_transformation_composition(data['matrixM1'], data['matrixM2'])
        else:
            return jsonify({'error': f'Unsupported operation: {operation}'}), 400

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Calculation error: {str(e)}'}), 500

    return jsonify(res)

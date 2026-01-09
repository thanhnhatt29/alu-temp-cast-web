from flask import Blueprint, render_template, jsonify, request
from app.services import get_filtered_data, prepare_chart_data

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/api/data')
def get_data():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    filtered_df = get_filtered_data(start_date, end_date)
    response_data = prepare_chart_data(filtered_df)
    
    return jsonify(response_data)

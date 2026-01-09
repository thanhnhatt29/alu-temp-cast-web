from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np

app = Flask(__name__)

# Route hiển thị trang web
@app.route('/')
def index():
    return render_template('index.html')

# API trả về dữ liệu (Đây là Restful API đơn giản)
@app.route('/api/casting-data')
def get_casting_data():
    try:
        # 1. Đọc file CSV
        df = pd.read_csv('01-data/TSC_clean.csv', low_memory=False)

        # 2. Xử lý dữ liệu (Data Cleaning)
        # Javascript của bạn đang dùng biến item.timestamp, nhưng CSV là CUT_DATE
        # Ta đổi tên cột CUT_DATE thành timestamp
        df = df.rename(columns={'CUT_DATE': 'timestamp'})

        # 3. Xử lý giá trị rỗng (NaN)
        # Trong JSON chuẩn, không có NaN, chỉ có null. Pandas NaN cần đổi thành None
        df = df.replace({np.nan: None})

        # 4. Chuyển DataFrame thành List of Dictionaries (Mảng các Object)
        # orient='records' sẽ tạo ra cấu trúc: [{col1: val1, col2: val2}, {...}]
        data = df.to_dict(orient='records')

        # 5. Trả về JSON
        return jsonify(data)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
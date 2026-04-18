"""
输血申请血型互斥CSP实时拦截器 - Flask Web服务

提供图形界面进行输血申请检测：
- /: 首页
- /check: 单条申请检测
- /batch: 批量上传
- /ledger: Ledger台账展示
"""

import os
import sys
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from werkzeug.utils import secure_filename
import json
import uuid
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from src.csp_solver import TransfusionCSPSolver
from src.models import Patient, TransfusionRequest

# Flask应用配置
app = Flask(__name__,
            template_folder='templates',
            static_folder='static')

app.config['SECRET_KEY'] = 'transfusion-csp-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'data/uploads'
app.config['LEDGER_FILE'] = 'data/ledger.json'

# 确保必要目录存在
os.makedirs('data', exist_ok=True)
os.makedirs('data/uploads', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

# 初始化CSP求解器
solver = TransfusionCSPSolver()


def load_ledger():
    """加载Ledger数据"""
    ledger_file = app.config['LEDGER_FILE']
    if os.path.exists(ledger_file):
        try:
            with open(ledger_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_ledger(ledger_data):
    """保存Ledger数据"""
    ledger_file = app.config['LEDGER_FILE']
    with open(ledger_file, 'w', encoding='utf-8') as f:
        json.dump(ledger_data, f, ensure_ascii=False, indent=2)


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/check')
def check_page():
    """单条申请检测页面"""
    return render_template('check.html')


@app.route('/batch')
def batch_page():
    """批量上传页面"""
    return render_template('batch.html')


@app.route('/ledger')
def ledger_page():
    """Ledger台账页面"""
    return render_template('ledger.html')


@app.route('/api/check', methods=['POST'])
def api_check():
    """单条申请检测API"""
    try:
        data = request.get_json()

        # 构建患者信息
        patient = Patient(
            patient_id=data.get('patient_id', str(uuid.uuid4())[:8]),
            name=data.get('name', ''),
            sex=data.get('sex', '男'),
            age=int(data.get('age', 0)),
            blood_type=data.get('blood_type', 'O'),
            rh_factor=data.get('rh_factor', 'positive'),
            antibody_screen=data.get('antibody_screen', '阴性'),
            pregnancy_status=data.get('pregnancy_status', '未妊娠')
        )

        # 构建输血申请
        request_data = TransfusionRequest(
            request_id=data.get('request_id', str(uuid.uuid4())[:8]),
            patient_id=patient.patient_id,
            blood_component=data.get('blood_component', '红细胞'),
            volume=float(data.get('volume', 0.0)),
            urgency=data.get('urgency', '常规'),
            donor_blood_type=data.get('donor_blood_type', 'O'),
            donor_rh=data.get('donor_rh', 'positive'),
            major_crossmatch=data.get('major_crossmatch', '阴性'),
            minor_crossmatch=data.get('minor_crossmatch', '阴性'),
            clinical_diagnosis=data.get('clinical_diagnosis', '')
        )

        # 验证
        report = solver.get_conflict_report(patient, request_data)

        # 保存到Ledger（如果存在违规）
        if report['total_violations'] > 0:
            ledger = load_ledger()
            ledger.append({
                'id': str(uuid.uuid4()),
                'generated_at': report['generated_at'],
                'patient': patient.to_dict(),
                'transfusion_request': request_data.to_dict(),
                'violations': report['violations'],
                'summary': report['summary'],
                'status': '待整改'
            })
            save_ledger(ledger)

        return jsonify({
            'success': True,
            'data': report
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/batch-upload', methods=['POST'])
def api_batch_upload():
    """批量上传API"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '未找到上传文件'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': '文件名为空'}), 400

        # 保存文件
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 读取文件
        import pandas as pd
        if filepath.endswith('.xlsx') or filepath.endswith('.xls'):
            df = pd.read_excel(filepath)
        else:
            df = pd.read_csv(filepath)

        # 批量处理
        results = []
        for idx, row in df.iterrows():
            try:
                patient = Patient(
                    patient_id=str(row.get('patient_id', f'P{idx}')),
                    name=str(row.get('name', '')),
                    sex=str(row.get('sex', '男')),
                    age=int(row.get('age', 0)),
                    blood_type=str(row.get('blood_type', 'O')),
                    rh_factor=str(row.get('rh_factor', 'positive')),
                    antibody_screen=str(row.get('antibody_screen', '阴性')),
                    pregnancy_status=str(row.get('pregnancy_status', '未妊娠'))
                )

                request_data = TransfusionRequest(
                    request_id=str(row.get('request_id', f'R{idx}')),
                    patient_id=patient.patient_id,
                    blood_component=str(row.get('blood_component', '红细胞')),
                    volume=float(row.get('volume', 0.0)),
                    urgency=str(row.get('urgency', '常规')),
                    donor_blood_type=str(row.get('donor_blood_type', 'O')),
                    donor_rh=str(row.get('donor_rh', 'positive')),
                    major_crossmatch=str(row.get('major_crossmatch', '阴性')),
                    minor_crossmatch=str(row.get('minor_crossmatch', '阴性'))
                )

                report = solver.get_conflict_report(patient, request_data)
                results.append(report)

            except Exception as e:
                results.append({
                    'success': False,
                    'error': f'Row {idx}: {str(e)}',
                    'patient_id': str(row.get('patient_id', f'P{idx}'))
                })

        # 保存到Ledger
        ledger = load_ledger()
        for r in results:
            if r.get('total_violations', 0) > 0:
                ledger.append({
                    'id': str(uuid.uuid4()),
                    'generated_at': r.get('generated_at', datetime.now().isoformat()),
                    'patient': r.get('patient', {}),
                    'transfusion_request': r.get('transfusion_request', {}),
                    'violations': r.get('violations', []),
                    'summary': r.get('summary', {}),
                    'status': '待整改'
                })
        save_ledger(ledger)

        return jsonify({
            'success': True,
            'total': len(df),
            'results': results
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/ledger', methods=['GET'])
def api_ledger():
    """Ledger台账API（分页、筛选）"""
    try:
        ledger = load_ledger()

        # 筛选参数
        vtype = request.args.get('type')
        severity = request.args.get('severity')
        status = request.args.get('status')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))

        # 应用筛选
        filtered = ledger
        if vtype:
            filtered = [e for e in filtered if any(v.get('violation_type') == vtype for v in e.get('violations', []))]
        if severity:
            filtered = [e for e in filtered if any(v.get('severity') == severity for v in e.get('violations', []))]
        if status:
            filtered = [e for e in filtered if e.get('status') == status]

        # 分页
        total = len(filtered)
        start = (page - 1) * page_size
        end = start + page_size
        paginated = filtered[start:end]

        return jsonify({
            'success': True,
            'data': paginated,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/ledger/<entry_id>', methods=['PUT'])
def api_ledger_update(entry_id):
    """更新Ledger条目状态"""
    try:
        data = request.get_json()
        ledger = load_ledger()

        for entry in ledger:
            if entry.get('id') == entry_id:
                entry['status'] = data.get('status', entry.get('status', '待整改'))
                entry['resolved_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S') if data.get('status') == '已整改' else ''
                break

        save_ledger(ledger)

        return jsonify({'success': True})

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/export', methods=['GET'])
def api_export():
    """导出API"""
    try:
        ledger = load_ledger()

        # 生成CSV
        import pandas as pd
        all_entries = []
        for entry in ledger:
            for v in entry.get('violations', []):
                all_entries.append({
                    '患者ID': entry.get('patient', {}).get('patient_id', ''),
                    '申请单号': entry.get('transfusion_request', {}).get('request_id', ''),
                    '违规类型': v.get('violation_type', ''),
                    '严重程度': v.get('severity', ''),
                    '违规描述': v.get('description', ''),
                    '整改建议': v.get('recommendation', ''),
                    '状态': entry.get('status', '待整改'),
                    '发现时间': entry.get('generated_at', '')
                })

        if not all_entries:
            return jsonify({'success': False, 'error': '没有数据可导出'}), 400

        df = pd.DataFrame(all_entries)
        output = df.to_csv(index=False, encoding='utf-8-sig')

        return jsonify({
            'success': True,
            'data': output,
            'count': len(all_entries)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
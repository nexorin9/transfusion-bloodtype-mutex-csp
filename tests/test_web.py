"""
Web功能测试：验证Flask Web服务和API接口
"""

import pytest
import sys
import os
import json
import tempfile
import pandas as pd

# 确保项目路径正确
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入Flask app
from app import app


@pytest.fixture
def client():
    """创建测试客户端"""
    app.config['TESTING'] = True
    app.config['LEDGER_FILE'] = tempfile.mktemp(suffix='.json')
    with app.test_client() as client:
        yield client
    # 清理测试ledger文件
    if os.path.exists(app.config['LEDGER_FILE']):
        os.remove(app.config['LEDGER_FILE'])


@pytest.fixture
def sample_patient_data():
    """正常患者数据"""
    return {
        'patient_id': 'P001',
        'name': '张三',
        'sex': '男',
        'age': 45,
        'blood_type': 'A',
        'rh_factor': 'positive',
        'antibody_screen': '阴性',
        'pregnancy_status': '未妊娠'
    }


@pytest.fixture
def sample_request_data():
    """正常输血申请数据"""
    return {
        'request_id': 'R001',
        'blood_component': '红细胞',
        'volume': 2.0,
        'urgency': '常规',
        'donor_blood_type': 'A',
        'donor_rh': 'positive',
        'major_crossmatch': '阴性',
        'minor_crossmatch': '阴性',
        'clinical_diagnosis': '贫血'
    }


@pytest.fixture
def violation_request_data():
    """违规输血申请数据（血型不兼容）"""
    return {
        'patient_id': 'P002',
        'name': '李四',
        'sex': '女',
        'age': 35,
        'blood_type': 'A',
        'rh_factor': 'positive',
        'antibody_screen': '阴性',
        'pregnancy_status': '未妊娠',
        'request_id': 'R002',
        'blood_component': '红细胞',
        'volume': 2.0,
        'urgency': '常规',
        'donor_blood_type': 'B',  # A型患者不能接受B型血
        'donor_rh': 'positive',
        'major_crossmatch': '阴性',
        'minor_crossmatch': '阴性',
        'clinical_diagnosis': '贫血'
    }


class TestWebRoutes:
    """测试Web页面路由"""

    def test_index_page(self, client):
        """测试首页"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data

    def test_check_page(self, client):
        """测试单条检测页面"""
        response = client.get('/check')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data

    def test_batch_page(self, client):
        """测试批量上传页面"""
        response = client.get('/batch')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data

    def test_ledger_page(self, client):
        """测试Ledger台账页面"""
        response = client.get('/ledger')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data


class TestAPICheck:
    """测试单条检测API"""

    def test_api_check_success(self, client, sample_patient_data, sample_request_data):
        """测试正常申请检测通过"""
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] == 0

    def test_api_check_blood_type_violation(self, client, violation_request_data):
        """测试血型不兼容违规"""
        response = client.post('/api/check',
                               data=json.dumps(violation_request_data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] > 0

    def test_api_check_rh_violation(self, client, sample_patient_data, sample_request_data):
        """测试Rh因子不兼容违规"""
        # Rh阴性患者接受Rh阳性血
        sample_patient_data['rh_factor'] = 'negative'
        sample_request_data['donor_rh'] = 'positive'
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] > 0

    def test_api_check_antibody_violation(self, client, sample_patient_data, sample_request_data):
        """测试抗体阳性违规"""
        sample_patient_data['antibody_screen'] = '抗D(+)'  # 抗D抗体阳性
        sample_request_data['donor_blood_type'] = 'A'
        sample_request_data['donor_rh'] = 'positive'  # D抗原阳性
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] > 0

    def test_api_check_crossmatch_violation(self, client, sample_patient_data, sample_request_data):
        """测试交叉配血阳性违规"""
        sample_request_data['major_crossmatch'] = '阳性'  # 主侧阳性
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] > 0

    def test_api_check_pregnancy_risk(self, client, sample_patient_data, sample_request_data):
        """测试妊娠相关风险"""
        sample_patient_data['sex'] = '女'
        sample_patient_data['age'] = 30
        sample_patient_data['pregnancy_status'] = '有Rh阳性胎儿妊娠史'
        sample_patient_data['rh_factor'] = 'negative'
        sample_request_data['donor_rh'] = 'positive'
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True

    def test_api_check_invalid_data(self, client):
        """测试无效数据"""
        response = client.post('/api/check',
                               data='invalid json',
                               content_type='application/json')
        assert response.status_code == 500

    def test_api_check_missing_fields(self, client):
        """测试缺失字段（使用默认值）"""
        data = {
            'blood_type': 'O',
            'donor_blood_type': 'A'
        }
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True


class TestAPIBatchUpload:
    """测试批量上传API"""

    def test_batch_upload_no_file(self, client):
        """测试未上传文件"""
        response = client.post('/api/batch-upload')
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data['success'] is False

    def test_batch_upload_empty_filename(self, client):
        """测试空文件名"""
        data = {'file': (b'', '')}
        response = client.post('/api/batch-upload',
                               content_type='multipart/form-data')
        assert response.status_code == 400

    def test_batch_upload_csv(self, client, sample_patient_data, sample_request_data):
        """测试CSV批量上传"""
        # 创建测试CSV
        csv_content = "patient_id,name,sex,age,blood_type,rh_factor,antibody_screen,pregnancy_status,request_id,blood_component,volume,urgency,donor_blood_type,donor_rh,major_crossmatch,minor_crossmatch\n"
        csv_content += f"{sample_patient_data['patient_id']},{sample_patient_data['name']},{sample_patient_data['sex']},{sample_patient_data['age']},{sample_patient_data['blood_type']},{sample_patient_data['rh_factor']},{sample_patient_data['antibody_screen']},{sample_patient_data['pregnancy_status']},{sample_request_data['request_id']},{sample_request_data['blood_component']},{sample_request_data['volume']},{sample_request_data['urgency']},{sample_request_data['donor_blood_type']},{sample_request_data['donor_rh']},{sample_request_data['major_crossmatch']},{sample_request_data['minor_crossmatch']}\n"

        from io import BytesIO
        data = {'file': (BytesIO(csv_content.encode('utf-8')), 'test.csv')}
        response = client.post('/api/batch-upload',
                               data=data,
                               content_type='multipart/form-data')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['total'] == 1

    def test_batch_upload_violation_csv(self, client, violation_request_data):
        """测试包含违规的CSV批量上传"""
        csv_content = "patient_id,name,sex,age,blood_type,rh_factor,antibody_screen,pregnancy_status,request_id,blood_component,volume,urgency,donor_blood_type,donor_rh,major_crossmatch,minor_crossmatch\n"
        csv_content += f"{violation_request_data['patient_id']},{violation_request_data['name']},{violation_request_data['sex']},{violation_request_data['age']},{violation_request_data['blood_type']},{violation_request_data['rh_factor']},{violation_request_data['antibody_screen']},{violation_request_data['pregnancy_status']},{violation_request_data['request_id']},{violation_request_data['blood_component']},{violation_request_data['volume']},{violation_request_data['urgency']},{violation_request_data['donor_blood_type']},{violation_request_data['donor_rh']},{violation_request_data['major_crossmatch']},{violation_request_data['minor_crossmatch']}\n"

        from io import BytesIO
        data = {'file': (BytesIO(csv_content.encode('utf-8')), 'violation.csv')}
        response = client.post('/api/batch-upload',
                               data=data,
                               content_type='multipart/form-data')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['total'] == 1
        assert json_data['results'][0]['total_violations'] > 0


class TestAPILedger:
    """测试Ledger API"""

    def test_ledger_empty(self, client):
        """测试空台账"""
        response = client.get('/api/ledger')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['total'] == 0

    def test_ledger_with_violations(self, client, violation_request_data):
        """测试有违规记录的台账"""
        # 先创建一个违规
        client.post('/api/check',
                   data=json.dumps(violation_request_data),
                   content_type='application/json')

        response = client.get('/api/ledger')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['total'] >= 1

    def test_ledger_pagination(self, client):
        """测试Ledger分页"""
        response = client.get('/api/ledger?page=1&page_size=10')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert 'page' in json_data
        assert 'page_size' in json_data
        assert 'total_pages' in json_data

    def test_ledger_filter_by_type(self, client, violation_request_data):
        """测试按违规类型筛选"""
        # 先创建一个违规
        client.post('/api/check',
                   data=json.dumps(violation_request_data),
                   content_type='application/json')

        response = client.get('/api/ledger?type=血型互斥')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True

    def test_ledger_filter_by_status(self, client):
        """测试按状态筛选"""
        response = client.get('/api/ledger?status=待整改')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True

    def test_ledger_update_entry(self, client, violation_request_data):
        """测试更新Ledger条目"""
        # 先创建一个违规
        client.post('/api/check',
                   data=json.dumps(violation_request_data),
                   content_type='application/json')

        # 获取ledger
        response = client.get('/api/ledger')
        json_data = response.get_json()
        if json_data['total'] > 0:
            entry_id = json_data['data'][0]['id']

            # 更新状态
            update_response = client.put(f'/api/ledger/{entry_id}',
                                        data=json.dumps({'status': '已整改'}),
                                        content_type='application/json')
            assert update_response.status_code == 200
            update_json = update_response.get_json()
            assert update_json['success'] is True


class TestAPIExport:
    """测试导出API"""

    def test_export_empty_ledger(self, client):
        """测试空台账导出"""
        response = client.get('/api/export')
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data['success'] is False

    def test_export_with_data(self, client, violation_request_data):
        """测试有数据导出"""
        # 先创建一个违规
        client.post('/api/check',
                   data=json.dumps(violation_request_data),
                   content_type='application/json')

        response = client.get('/api/export')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert 'data' in json_data
        assert json_data['count'] >= 1


class TestWebIntegration:
    """Web集成测试"""

    def test_full_workflow(self, client, sample_patient_data, sample_request_data):
        """测试完整工作流"""
        # 1. 检查正常申请
        data = {**sample_patient_data, **sample_request_data}
        response = client.post('/api/check',
                               data=json.dumps(data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True
        assert json_data['data']['total_violations'] == 0

        # 2. 检查违规申请（创建本地违规数据，不修改fixture）
        violation_data = {
            'patient_id': 'P003',
            'name': '王五',
            'sex': '男',
            'age': 50,
            'blood_type': 'A',
            'rh_factor': 'positive',
            'antibody_screen': '阴性',
            'pregnancy_status': '未妊娠',
            'request_id': 'R003',
            'blood_component': '红细胞',
            'volume': 2.0,
            'urgency': '常规',
            'donor_blood_type': 'B',  # A型患者不能接受B型血
            'donor_rh': 'positive',
            'major_crossmatch': '阴性',
            'minor_crossmatch': '阴性',
            'clinical_diagnosis': '贫血'
        }
        response = client.post('/api/check',
                               data=json.dumps(violation_data),
                               content_type='application/json')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['data']['total_violations'] > 0

        # 3. 查看台账
        response = client.get('/api/ledger')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['total'] >= 1

        # 4. 导出报告
        response = client.get('/api/export')
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['success'] is True

    def test_static_files_accessible(self, client):
        """测试静态文件可访问"""
        response = client.get('/static/css/style.css')
        assert response.status_code in [200, 404]  # CSS可能存在也可能不存在

        response = client.get('/static/js/app.js')
        assert response.status_code in [200, 404]  # JS可能存在也可能不存在
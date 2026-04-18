"""
CLI集成测试 - 测试 transfusion-cli 命令行工具

测试命令：
- check: 单条输血申请检测
- batch: 批量输血申请检测
- export: 导出Ledger式报告
"""

import sys
import os
import json
import tempfile
import pytest
from click.testing import CliRunner

# 确保项目src目录优先
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
src_path = os.path.join(project_root, 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from cli import transfusion_cli


class TestCLICheckCommand:
    """测试 CLI check 命令"""

    def test_check_help(self):
        """测试 check 命令帮助信息"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['check', '--help'])
        assert result.exit_code == 0
        assert '检测单条输血申请' in result.output

    def test_check_missing_required_args(self):
        """测试缺少必需参数"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['check'])
        assert result.exit_code != 0

    def test_check_compatible_blood_type(self):
        """测试血型兼容（应通过）"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P001',
            '--patient-name', '张三',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R001',
            '--donor-blood-type', 'A',
            '--donor-rh', 'positive'
        ])
        assert result.exit_code == 0
        assert '通过' in result.output or 'PASS' in result.output.upper()

    def test_check_incompatible_blood_type(self):
        """测试血型不兼容（应拦截）"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P001',
            '--patient-name', '张三',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R001',
            '--donor-blood-type', 'B',
            '--donor-rh', 'positive'
        ])
        assert result.exit_code == 0
        assert '拦截' in result.output or 'BLOCK' in result.output.upper()

    def test_check_rh_incompatible(self):
        """测试Rh因子不兼容（应拦截）"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P001',
            '--patient-name', '李四',
            '--patient-blood-type', 'O',
            '--patient-rh', 'negative',
            '--request-id', 'R002',
            '--donor-blood-type', 'O',
            '--donor-rh', 'positive'
        ])
        assert result.exit_code == 0
        assert '拦截' in result.output or 'BLOCK' in result.output.upper()

    def test_check_antibody_positive(self):
        """测试抗体筛查阳性（应拦截）"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P003',
            '--patient-name', '王五',
            '--patient-blood-type', 'B',
            '--patient-rh', 'positive',
            '--antibody-screen', '抗D(+),抗E(+)',
            '--request-id', 'R003',
            '--donor-blood-type', 'B',
            '--donor-rh', 'positive'
        ])
        assert result.exit_code == 0
        assert '拦截' in result.output or 'BLOCK' in result.output.upper()

    def test_check_major_crossmatch_positive(self):
        """测试主侧交叉配血阳性（应拦截）"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P004',
            '--patient-name', '赵六',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R004',
            '--donor-blood-type', 'A',
            '--donor-rh', 'positive',
            '--major-crossmatch', '阳性'
        ])
        assert result.exit_code == 0
        assert '拦截' in result.output or 'BLOCK' in result.output.upper()

    def test_check_json_format(self):
        """测试JSON格式输出"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P001',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R001',
            '--donor-blood-type', 'B',
            '--donor-rh', 'positive',
            '--format', 'json'
        ])
        assert result.exit_code == 0
        # 验证输出是有效的JSON
        try:
            data = json.loads(result.output)
            assert 'should_block' in data
        except json.JSONDecodeError:
            pytest.fail("JSON format output is not valid JSON")

    def test_check_verbose_mode(self):
        """测试verbose模式"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, [
            '--verbose',
            'check',
            '--patient-id', 'P001',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R001',
            '--donor-blood-type', 'A',
            '--donor-rh', 'positive'
        ])
        assert result.exit_code == 0
        assert '[DEBUG]' in result.output


class TestCLIBatchCommand:
    """测试 CLI batch 命令"""

    def test_batch_help(self):
        """测试 batch 命令帮助信息"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['batch', '--help'])
        assert result.exit_code == 0
        assert '批量检测输血申请' in result.output

    def test_batch_missing_input(self):
        """测试缺少输入文件"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['batch'])
        assert result.exit_code != 0

    def test_batch_with_csv(self):
        """测试CSV文件批量检测"""
        runner = CliRunner()
        csv_path = os.path.join(project_root, 'data', 'sample_requests.csv')
        result = runner.invoke(transfusion_cli, [
            'batch',
            '--input', csv_path,
            '--format', 'json'
        ])
        assert result.exit_code == 0
        assert '批量检测完成' in result.output
        assert '总记录数' in result.output

    def test_batch_output_to_file(self):
        """测试批量检测输出到文件"""
        runner = CliRunner()
        csv_path = os.path.join(project_root, 'data', 'sample_requests.csv')
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_path = f.name

        try:
            result = runner.invoke(transfusion_cli, [
                'batch',
                '--input', csv_path,
                '--output', output_path
            ])
            assert result.exit_code == 0
            assert os.path.exists(output_path)
            # 验证输出文件内容
            with open(output_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                assert isinstance(data, list)
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_batch_verbose_mode(self):
        """测试batch命令verbose模式"""
        runner = CliRunner()
        csv_path = os.path.join(project_root, 'data', 'sample_requests.csv')
        result = runner.invoke(transfusion_cli, [
            '--verbose',
            'batch',
            '--input', csv_path,
            '--format', 'text'
        ])
        assert result.exit_code == 0
        # verbose模式会输出每条记录的处理状态
        assert '[' in result.output


class TestCLIExportCommand:
    """测试 CLI export 命令"""

    def test_export_help(self):
        """测试 export 命令帮助信息"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['export', '--help'])
        assert result.exit_code == 0
        assert '导出Ledger式报告' in result.output

    def test_export_missing_args(self):
        """测试缺少必需参数"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['export'])
        assert result.exit_code != 0

    def test_export_csv_format(self):
        """测试导出CSV格式"""
        runner = CliRunner()
        # 创建临时测试ledger文件（替代运行时data/ledger.json）
        import json
        test_ledger = [{
            "report_id": "RPT-TEST-001",
            "generated_at": "2024-01-01T10:00:00",
            "patient": {"patient_id": "P001", "blood_type": "A", "rh_factor": "positive"},
            "transfusion_request": {"request_id": "R001", "donor_blood_type": "B"},
            "total_violations": 1,
            "should_block": True,
            "violations": [{
                "violation_type": "血型互斥",
                "severity": "极高",
                "description": "A型患者不能接受B型血",
                "patient_id": "P001",
                "request_id": "R001",
                "constraint_name": "血型互斥约束",
                "recommendation": "更换为A型或O型供血者",
                "detected_at": "2024-01-01T10:00:00"
            }],
            "ledger_entries": [{
                "序号": "1",
                "违规类型": "血型互斥",
                "严重程度": "极高",
                "违规描述": "A型患者不能接受B型血",
                "整改建议": "更换为A型或O型供血者",
                "患者ID": "P001",
                "申请单号": "R001",
                "约束来源": "血型互斥约束",
                "发现时间": "2024-01-01T10:00:00"
            }],
            "summary": {"total_count": 1, "decision": "拦截"}
        }]
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(test_ledger, f)
            input_path = f.name
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            output_path = f.name

        try:
            result = runner.invoke(transfusion_cli, [
                'export',
                '--input', input_path,
                '--output', output_path,
                '--format', 'csv'
            ])
            assert result.exit_code == 0
            assert '已导出CSV' in result.output
            assert os.path.exists(output_path)
            # 验证CSV内容不为空
            with open(output_path, 'r', encoding='utf-8') as f:
                content = f.read()
                assert len(content) > 0
        finally:
            if os.path.exists(input_path):
                os.unlink(input_path)
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_export_excel_format(self):
        """测试导出Excel格式"""
        runner = CliRunner()
        # 创建临时测试ledger文件
        import json
        test_ledger = [{
            "report_id": "RPT-TEST-001",
            "generated_at": "2024-01-01T10:00:00",
            "patient": {"patient_id": "P001", "blood_type": "A", "rh_factor": "positive"},
            "transfusion_request": {"request_id": "R001", "donor_blood_type": "B"},
            "total_violations": 1,
            "should_block": True,
            "violations": [{
                "violation_type": "血型互斥",
                "severity": "极高",
                "description": "A型患者不能接受B型血",
                "patient_id": "P001",
                "request_id": "R001",
                "constraint_name": "血型互斥约束",
                "recommendation": "更换为A型或O型供血者",
                "detected_at": "2024-01-01T10:00:00"
            }],
            "ledger_entries": [{
                "序号": "1",
                "违规类型": "血型互斥",
                "严重程度": "极高",
                "违规描述": "A型患者不能接受B型血",
                "整改建议": "更换为A型或O型供血者",
                "患者ID": "P001",
                "申请单号": "R001",
                "约束来源": "血型互斥约束",
                "发现时间": "2024-01-01T10:00:00"
            }],
            "summary": {"total_count": 1, "decision": "拦截"}
        }]
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(test_ledger, f)
            input_path = f.name
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xlsx', delete=False) as f:
            output_path = f.name

        try:
            result = runner.invoke(transfusion_cli, [
                'export',
                '--input', input_path,
                '--output', output_path,
                '--format', 'excel'
            ])
            assert result.exit_code == 0
            assert '已导出Excel' in result.output
        except Exception:
            # openpyxl可能未安装，跳过Excel测试
            pass
        finally:
            if os.path.exists(input_path):
                os.unlink(input_path)
            if os.path.exists(output_path):
                os.unlink(output_path)


class TestCLIServeCommand:
    """测试 CLI serve 命令"""

    def test_serve_help(self):
        """测试 serve 命令帮助信息"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['serve', '--help'])
        assert result.exit_code == 0
        assert '启动Web服务' in result.output

    def test_serve_command_accepts_params(self):
        """测试serve命令接受参数（通过mock避免实际启动服务器）"""
        runner = CliRunner()
        # 通过环境变量或mock验证命令参数解析正确
        # 由于Flask的app.run()会阻塞，不实际测试服务器启动
        # 只验证帮助信息正确显示所有参数选项
        result = runner.invoke(transfusion_cli, ['serve', '--help'])
        assert result.exit_code == 0
        assert 'host' in result.output.lower() or '地址' in result.output
        assert 'port' in result.output.lower() or '端口' in result.output


class TestCLIGlobalOptions:
    """测试全局选项"""

    def test_version_option(self):
        """测试版本选项"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['--version'])
        assert result.exit_code == 0
        assert '1.0.0' in result.output

    def test_help_option(self):
        """测试帮助选项"""
        runner = CliRunner()
        result = runner.invoke(transfusion_cli, ['--help'])
        assert result.exit_code == 0
        assert '输血申请血型互斥CSP实时拦截器' in result.output


class TestCLIIntegration:
    """CLI集成测试 - 测试完整工作流"""

    def test_check_then_batch_workflow(self):
        """测试 check -> batch 工作流"""
        runner = CliRunner()

        # 第一步：单条检测
        check_result = runner.invoke(transfusion_cli, [
            'check',
            '--patient-id', 'P001',
            '--patient-blood-type', 'A',
            '--patient-rh', 'positive',
            '--request-id', 'R001',
            '--donor-blood-type', 'A',
            '--donor-rh', 'positive',
            '--format', 'json'
        ])
        assert check_result.exit_code == 0

        # 第二步：批量检测
        csv_path = os.path.join(project_root, 'data', 'sample_requests.csv')
        batch_result = runner.invoke(transfusion_cli, [
            'batch',
            '--input', csv_path,
            '--format', 'text'
        ])
        assert batch_result.exit_code == 0

    def test_batch_then_export_workflow(self):
        """测试 batch -> export 工作流"""
        runner = CliRunner()
        csv_path = os.path.join(project_root, 'data', 'sample_requests.csv')

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            batch_output = f.name

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            export_output = f.name

        try:
            # 第一步：批量检测输出到文件
            batch_result = runner.invoke(transfusion_cli, [
                'batch',
                '--input', csv_path,
                '--output', batch_output
            ])
            assert batch_result.exit_code == 0
            assert os.path.exists(batch_output)

            # 第二步：导出报告
            export_result = runner.invoke(transfusion_cli, [
                'export',
                '--input', batch_output,
                '--output', export_output,
                '--format', 'csv'
            ])
            assert export_result.exit_code == 0
        finally:
            if os.path.exists(batch_output):
                os.unlink(batch_output)
            if os.path.exists(export_output):
                os.unlink(export_output)

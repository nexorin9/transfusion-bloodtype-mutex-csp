"""
输血申请血型互斥CSP实时拦截器 - CLI命令行工具

使用Click实现的命令行工具，支持：
- check: 单条输血申请检测
- batch: 批量输血申请检测
- export: 导出Ledger式报告
- serve: 启动Web服务
"""

import sys
import os
import json
import click
from pathlib import Path
from typing import Optional

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from src.csp_solver import TransfusionCSPSolver
from src.models import Patient, TransfusionRequest


class ColorOutput:
    """彩色输出工具"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

    @staticmethod
    def green(text: str) -> str:
        return f"{ColorOutput.GREEN}{text}{ColorOutput.ENDC}"

    @staticmethod
    def red(text: str) -> str:
        return f"{ColorOutput.RED}{text}{ColorOutput.ENDC}"

    @staticmethod
    def yellow(text: str) -> str:
        return f"{ColorOutput.YELLOW}{text}{ColorOutput.ENDC}"

    @staticmethod
    def blue(text: str) -> str:
        return f"{ColorOutput.BLUE}{text}{ColorOutput.ENDC}"

    @staticmethod
    def bold(text: str) -> str:
        return f"{ColorOutput.BOLD}{text}{ColorOutput.ENDC}"

    @staticmethod
    def header(text: str) -> str:
        return f"{ColorOutput.HEADER}{text}{ColorOutput.ENDC}"


@click.group()
@click.version_option(version="1.0.0")
@click.option('--verbose', '-v', is_flag=True, help='输出详细调试信息')
@click.option('--output', '-o', type=click.Path(), help='输出文件路径')
@click.pass_context
def transfusion_cli(ctx, verbose, output):
    """输血申请血型互斥CSP实时拦截器

    用CSP约束建模输血申请血型互斥规则，在开立时实时拦截血型/Rh/抗体互斥的申请，
    输出Ledger式拦截清单供输血科主任整改。
    """
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['output'] = output
    ctx.obj['solver'] = TransfusionCSPSolver()


@transfusion_cli.command('check')
@click.option('--patient-id', '-p', required=True, help='患者ID')
@click.option('--patient-name', '-n', default='', help='患者姓名')
@click.option('--patient-sex', '-s', default='男', type=click.Choice(['男', '女']), help='患者性别')
@click.option('--patient-age', '-a', type=int, default=0, help='患者年龄')
@click.option('--patient-blood-type', '-bt', required=True, type=click.Choice(['A', 'B', 'AB', 'O']), help='患者ABO血型')
@click.option('--patient-rh', '-rh', required=True, type=click.Choice(['positive', 'negative', 'rh+', 'rh-', '+', '-']), help='患者Rh因子')
@click.option('--antibody-screen', '-as', default='阴性', help='抗体筛查结果')
@click.option('--pregnancy-status', '-ps', default='未妊娠', help='妊娠状态（仅对女性）')
@click.option('--request-id', '-r', required=True, help='申请单号')
@click.option('--blood-component', '-bc', default='红细胞', help='血液成分')
@click.option('--volume', '-vol', type=float, default=0.0, help='申请血量(ml)')
@click.option('--urgency', '-u', default='常规', type=click.Choice(['常规', '紧急', '急诊']), help='急迫程度')
@click.option('--donor-blood-type', '-dbt', required=True, type=click.Choice(['A', 'B', 'AB', 'O']), help='供血者ABO血型')
@click.option('--donor-rh', '-drh', required=True, type=click.Choice(['positive', 'negative', 'rh+', 'rh-', '+', '-']), help='供血者Rh因子')
@click.option('--major-crossmatch', '-mc', default='阴性', help='主侧交叉配血结果')
@click.option('--minor-crossmatch', '-mnc', default='阴性', help='次侧交叉配血结果')
@click.option('--clinical-diagnosis', '-cd', default='', help='临床诊断')
@click.option('--format', '-f', type=click.Choice(['text', 'json']), default='text', help='输出格式')
@click.pass_context
def check(ctx, patient_id, patient_name, patient_sex, patient_age, patient_blood_type,
         patient_rh, antibody_screen, pregnancy_status, request_id, blood_component,
         volume, urgency, donor_blood_type, donor_rh, major_crossmatch, minor_crossmatch,
         clinical_diagnosis, format):
    """检测单条输血申请

    输入患者信息和输血申请，实时检测并输出拦截原因。
    """
    verbose = ctx.obj.get('verbose', False)
    solver = ctx.obj.get('solver')

    if verbose:
        click.echo(ColorOutput.blue(f"[DEBUG] 患者ID: {patient_id}"))
        click.echo(ColorOutput.blue(f"[DEBUG] 患者血型: {patient_blood_type} {patient_rh}"))
        click.echo(ColorOutput.blue(f"[DEBUG] 供血者血型: {donor_blood_type} {donor_rh}"))

    # 创建患者信息
    patient = Patient(
        patient_id=patient_id,
        name=patient_name,
        sex=patient_sex,
        age=patient_age,
        blood_type=patient_blood_type,
        rh_factor=patient_rh,
        antibody_screen=antibody_screen,
        pregnancy_status=pregnancy_status
    )

    # 创建输血申请
    request = TransfusionRequest(
        request_id=request_id,
        patient_id=patient_id,
        blood_component=blood_component,
        volume=volume,
        urgency=urgency,
        donor_blood_type=donor_blood_type,
        donor_rh=donor_rh,
        major_crossmatch=major_crossmatch,
        minor_crossmatch=minor_crossmatch,
        clinical_diagnosis=clinical_diagnosis
    )

    # 调用CSP求解器
    report = solver.get_conflict_report(patient, request)

    if format == 'json':
        click.echo(json.dumps(report, ensure_ascii=False, indent=2))
        return

    # 文本输出
    click.echo(ColorOutput.bold("\n=== 输血申请检测结果 ===\n"))

    if not report['should_block']:
        click.echo(ColorOutput.green("✓ 检测通过：该输血申请符合规则"))
    else:
        click.echo(ColorOutput.red(f"✗ 拦截！发现 {report['total_violations']} 项违规：\n"))

        for i, entry in enumerate(report['ledger_entries'], 1):
            severity = entry['严重程度']
            severity_color = (ColorOutput.red if severity in ['高', '极高'] else
                            ColorOutput.yellow if severity in ['中高', '中'] else
                            ColorOutput.green)

            click.echo(ColorOutput.bold(f"【{i}】{entry['违规类型']}"))
            click.echo(f"    严重程度: {severity_color(severity)}")
            click.echo(f"    违规描述: {entry['违规描述']}")
            click.echo(f"    整改建议: {entry['整改建议']}")
            click.echo(f"    患者ID: {entry['患者ID']}")
            click.echo(f"    申请单号: {entry['申请单号']}")
            click.echo(f"    发现时间: {entry['发现时间']}\n")

    # 输出汇总
    summary = report['summary']
    click.echo(ColorOutput.bold("--- 汇总 ---"))
    click.echo(f"决策: {ColorOutput.red(summary['decision']) if summary['decision'] == '拦截' else ColorOutput.green(summary['decision'])}")
    click.echo(f"违规总数: {summary['total_count']}")

    if summary['by_severity']:
        click.echo("按严重程度:")
        for sev, count in summary['by_severity'].items():
            click.echo(f"  - {sev}: {count}")


@transfusion_cli.command('batch')
@click.option('--input', '-i', 'input_file', required=True, type=click.Path(exists=True), help='输入CSV/Excel文件路径')
@click.option('--output', '-o', type=click.Path(), help='输出JSON文件路径（可选）')
@click.option('--format', '-f', type=click.Choice(['text', 'json', 'csv']), default='text', help='输出格式')
@click.pass_context
def batch(ctx, input_file, output, format):
    """批量检测输血申请

    从CSV/Excel文件批量读取输血申请，输出所有违规记录。
    """
    import pandas as pd

    verbose = ctx.obj.get('verbose', False)
    solver = ctx.obj.get('solver')

    click.echo(ColorOutput.blue(f"正在读取文件: {input_file}"))

    # 读取文件
    if input_file.endswith('.xlsx') or input_file.endswith('.xls'):
        df = pd.read_excel(input_file)
    else:
        df = pd.read_csv(input_file)

    click.echo(f"共读取 {len(df)} 条记录\n")

    # 批量处理
    results = []
    total_violations = 0

    for idx, row in df.iterrows():
        try:
            # 创建患者信息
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

            # 创建输血申请
            request = TransfusionRequest(
                request_id=str(row.get('request_id', f'R{idx}')),
                patient_id=str(row.get('patient_id', f'P{idx}')),
                blood_component=str(row.get('blood_component', '红细胞')),
                volume=float(row.get('volume', 0.0)),
                urgency=str(row.get('urgency', '常规')),
                donor_blood_type=str(row.get('donor_blood_type', 'O')),
                donor_rh=str(row.get('donor_rh', 'positive')),
                major_crossmatch=str(row.get('major_crossmatch', '阴性')),
                minor_crossmatch=str(row.get('minor_crossmatch', '阴性'))
            )

            # 验证
            report = solver.get_conflict_report(patient, request)
            results.append(report)

            if report['total_violations'] > 0:
                total_violations += report['total_violations']

            if verbose:
                status = "违规" if report['total_violations'] > 0 else "通过"
                click.echo(f"[{idx+1}/{len(df)}] {patient.patient_id}: {status}")

        except Exception as e:
            click.echo(ColorOutput.yellow(f"[警告] 第{idx+1}行处理失败: {str(e)}"))

    # 输出结果
    click.echo(ColorOutput.bold(f"\n=== 批量检测完成 ==="))
    click.echo(f"总记录数: {len(df)}")
    click.echo(f"发现违规: {total_violations} 项")

    # 统计
    violation_counts = {}
    for r in results:
        for entry in r.get('ledger_entries', []):
            vtype = entry['违规类型']
            violation_counts[vtype] = violation_counts.get(vtype, 0) + 1

    if violation_counts:
        click.echo("\n违规类型分布:")
        for vtype, count in sorted(violation_counts.items(), key=lambda x: -x[1]):
            click.echo(f"  - {vtype}: {count}")

    # 输出/保存结果
    if output:
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        click.echo(f"\n结果已保存到: {output}")
    elif format == 'json':
        click.echo(json.dumps(results, ensure_ascii=False, indent=2))


@transfusion_cli.command('export')
@click.option('--input', '-i', 'input_file', required=True, type=click.Path(exists=True), help='输入JSON文件路径（batch命令的输出）')
@click.option('--output', '-o', 'output_file', required=True, type=click.Path(), help='输出文件路径')
@click.option('--format', '-f', type=click.Choice(['csv', 'excel']), default='csv', help='导出格式')
@click.pass_context
def export(ctx, input_file, output_file, format):
    """导出Ledger式报告

    将批量检测结果导出为Ledger式CSV/Excel报告。
    """
    import pandas as pd

    solver = ctx.obj.get('solver')

    click.echo(ColorOutput.blue(f"正在读取: {input_file}"))

    with open(input_file, 'r', encoding='utf-8') as f:
        reports = json.load(f)

    # 生成Ledger CSV
    if format == 'csv':
        csv_content = solver.export_ledger_csv(reports)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        click.echo(ColorOutput.green(f"已导出CSV到: {output_file}"))
    else:
        # Excel格式
        all_entries = []
        for report in reports:
            all_entries.extend(report.get('ledger_entries', []))

        if all_entries:
            df = pd.DataFrame(all_entries)
            df.to_excel(output_file, index=False, engine='openpyxl')
            click.echo(ColorOutput.green(f"已导出Excel到: {output_file}"))
        else:
            click.echo(ColorOutput.yellow("没有数据可导出"))


@transfusion_cli.command('serve')
@click.option('--host', '-h', default='127.0.0.1', help='服务地址')
@click.option('--port', '-p', type=int, default=5000, help='服务端口')
@click.option('--debug', '-d', is_flag=True, help='启用调试模式')
@click.pass_context
def serve(ctx, host, port, debug):
    """启动Web服务

    启动Flask Web服务，提供图形界面进行输血申请检测。
    """
    try:
        from app import app
        click.echo(ColorOutput.green(f"正在启动Web服务..."))
        click.echo(ColorOutput.blue(f"访问地址: http://{host}:{port}"))
        app.run(host=host, port=port, debug=debug)
    except ImportError as e:
        click.echo(ColorOutput.red(f"无法导入Web应用: {e}"))
        click.echo("请确保已完成Web相关任务（任务12-19）")
        sys.exit(1)


if __name__ == '__main__':
    transfusion_cli(obj={})
"""
CSP约束求解器核心 (CSP Constraint Solver Core)

基于python-constraint库实现的输血申请约束求解器。
整合血型互斥、抗体互斥、交叉配血、妊娠状态等多种约束规则，
对输血申请进行全面验证，输出Ledger式违规清单。

技术实现：
- 使用python-constraint库的ConstraintSystem进行多约束求解
- 各规则独立检查，最后汇总违规情况
- Ledger式报告便于输血科主任整改追踪
"""

from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from src.rules import (
    BloodTypeMutexConstraint,
    AntibodyMutexConstraint,
    CrossmatchMutexConstraint,
    PregnancyRelatedConstraint,
    CrossmatchResult,
    UrgencyLevel,
)
from src.models import (
    Patient,
    TransfusionRequest,
    TransfusionViolation,
    ViolationType,
)


class TransfusionCSPSolver:
    """输血申请CSP约束求解器

    整合多种约束规则，对输血申请进行全面验证。
    支持Ledger式报告生成，便于管理和整改追踪。
    """

    def __init__(self):
        """初始化求解器，注册所有约束规则"""
        self.constraints = []
        self._register_default_constraints()

    def _register_default_constraints(self):
        """注册默认的约束规则"""
        # 血型互斥约束
        self.add_constraint(BloodTypeMutexConstraint())

        # 抗体互斥约束
        self.add_constraint(AntibodyMutexConstraint())

        # 交叉配血互斥约束
        self.add_constraint(CrossmatchMutexConstraint())

        # 妊娠相关约束
        self.add_constraint(PregnancyRelatedConstraint())

    def add_constraint(self, constraint):
        """注册新的约束规则

        Args:
            constraint: 约束规则对象，需实现check_constraint和get_conflict_description方法
        """
        self.constraints.append(constraint)

    def validate_transfusion_request(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """验证输血申请是否合规

        Args:
            patient: 患者信息
            transfusion_request: 输血申请信息

        Returns:
            违规列表，若无违规则返回空列表
        """
        violations = []

        # 1. 检查血型互斥约束
        blood_violations = self._check_blood_type_constraint(patient, transfusion_request)
        violations.extend(blood_violations)

        # 2. 检查抗体互斥约束
        antibody_violations = self._check_antibody_constraint(patient, transfusion_request)
        violations.extend(antibody_violations)

        # 3. 检查交叉配血约束
        crossmatch_violations = self._check_crossmatch_constraint(patient, transfusion_request)
        violations.extend(crossmatch_violations)

        # 4. 检查妊娠相关约束
        pregnancy_violations = self._check_pregnancy_constraint(patient, transfusion_request)
        violations.extend(pregnancy_violations)

        return violations

    def _check_blood_type_constraint(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """检查血型互斥约束"""
        violations = []
        blood_constraint = BloodTypeMutexConstraint()

        donor_blood_type = transfusion_request.donor_blood_type
        donor_rh = transfusion_request.donor_rh

        is_conflict = blood_constraint.check_constraint(
            patient.blood_type,
            patient.rh_factor,
            donor_blood_type,
            donor_rh
        )

        if is_conflict:
            conflict_desc = blood_constraint.get_conflict_description(
                patient.blood_type,
                patient.rh_factor,
                donor_blood_type,
                donor_rh
            )
            violations.append(TransfusionViolation(
                violation_type=ViolationType.BLOOD_TYPE_MUTEX,
                severity="极高",
                description=conflict_desc or "血型不兼容",
                patient_id=patient.patient_id,
                request_id=transfusion_request.request_id,
                constraint_name="血型互斥约束",
                recommendation="请更换与患者血型兼容的血液"
            ))

        return violations

    def _check_antibody_constraint(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """检查抗体互斥约束"""
        violations = []
        antibody_constraint = AntibodyMutexConstraint()

        # 解析供血者红细胞抗原（从血型/Rh推断）
        donor_antigens = self._infer_donor_antigens(
            transfusion_request.donor_blood_type,
            transfusion_request.donor_rh
        )

        is_conflict = antibody_constraint.check_constraint(
            patient.antibody_screen,
            donor_antigens
        )

        if is_conflict:
            conflict_desc = antibody_constraint.get_conflict_description(
                patient.antibody_screen,
                donor_antigens
            )
            violations.append(TransfusionViolation(
                violation_type=ViolationType.ANTIBODY_MUTEX,
                severity="高",
                description=conflict_desc or "抗体筛查阳性，供血者抗原不兼容",
                patient_id=patient.patient_id,
                request_id=transfusion_request.request_id,
                constraint_name="抗体互斥约束",
                recommendation="请选择抗原阴性的供血者血液"
            ))

        return violations

    def _infer_donor_antigens(self, blood_type: str, rh: str) -> List[str]:
        """从血型/Rh推断供血者红细胞抗原

        Args:
            blood_type: 血型 (A/B/AB/O)
            rh: Rh因子 (positive/negative)

        Returns:
            抗原列表
        """
        antigens = []

        # ABO血型对应的抗原
        if blood_type.upper() == 'A':
            antigens.append('A')
        elif blood_type.upper() == 'B':
            antigens.append('B')
        elif blood_type.upper() == 'AB':
            antigens.extend(['A', 'B'])
        # O型无A、B抗原

        # Rh抗原（D抗原）
        rh_normalized = rh.lower().strip()
        if rh_normalized in ['positive', 'rh+', '+']:
            antigens.append('D')
        # Rh阴性无D抗原

        return antigens

    def _check_crossmatch_constraint(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """检查交叉配血约束"""
        violations = []
        crossmatch_constraint = CrossmatchMutexConstraint()

        major_result = transfusion_request.major_crossmatch
        minor_result = transfusion_request.minor_crossmatch
        urgency = transfusion_request.urgency

        is_conflict = crossmatch_constraint.check_constraint(
            major_result,
            minor_result,
            urgency
        )

        if is_conflict:
            conflict_desc = crossmatch_constraint.get_conflict_description(
                major_result,
                minor_result,
                urgency
            )
            risk_level = crossmatch_constraint.get_risk_level(
                major_result,
                minor_result,
                urgency
            )
            violations.append(TransfusionViolation(
                violation_type=ViolationType.CROSSMATCH_MUTEX,
                severity=risk_level,
                description=conflict_desc or "交叉配血不兼容",
                patient_id=patient.patient_id,
                request_id=transfusion_request.request_id,
                constraint_name="交叉配血互斥约束",
                recommendation="请重新配型或寻找其他供血者"
            ))

        return violations

    def _check_pregnancy_constraint(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """检查妊娠相关约束"""
        violations = []
        pregnancy_constraint = PregnancyRelatedConstraint()

        is_conflict = pregnancy_constraint.check_constraint(
            patient.rh_factor,
            patient.sex,
            patient.age,
            patient.antibody_screen,
            patient.pregnancy_status,
            transfusion_request.donor_rh,
            transfusion_request.urgency
        )

        if is_conflict:
            conflict_desc = pregnancy_constraint.get_conflict_description(
                patient.rh_factor,
                patient.sex,
                patient.age,
                patient.antibody_screen,
                patient.pregnancy_status,
                transfusion_request.donor_rh,
                transfusion_request.urgency
            )
            risk_level = pregnancy_constraint.get_risk_level(
                patient.rh_factor,
                patient.sex,
                patient.age,
                patient.antibody_screen,
                patient.pregnancy_status,
                transfusion_request.donor_rh,
                transfusion_request.urgency
            )
            violations.append(TransfusionViolation(
                violation_type=ViolationType.PREGNANCY_RELATED,
                severity=risk_level,
                description=conflict_desc or "妊娠相关输血风险",
                patient_id=patient.patient_id,
                request_id=transfusion_request.request_id,
                constraint_name="妊娠/生育状态互斥约束",
                recommendation="建议使用Rh阴性血液"
            ))

        return violations

    def get_violations(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[TransfusionViolation]:
        """获取违规详情列表（validate_transfusion_request的别名）"""
        return self.validate_transfusion_request(patient, transfusion_request)

    def get_conflict_report(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest,
        include_passed: bool = False
    ) -> Dict[str, Any]:
        """生成Ledger式冲突报告

        Args:
            patient: 患者信息
            transfusion_request: 输血申请信息
            include_passed: 是否包含通过检查的项目

        Returns:
            Ledger式报告字典
        """
        violations = self.validate_transfusion_request(patient, transfusion_request)

        report = {
            "report_id": f"RPT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "patient": patient.to_dict(),
            "transfusion_request": transfusion_request.to_dict(),
            "total_violations": len(violations),
            "should_block": len(violations) > 0,
            "violations": [v.to_dict() for v in violations],
            "ledger_entries": self._generate_ledger_entries(violations),
            "summary": self._generate_summary(violations)
        }

        if include_passed:
            report["passed_checks"] = self._get_passed_checks(patient, transfusion_request)

        return report

    def _generate_ledger_entries(
        self,
        violations: List[TransfusionViolation]
    ) -> List[Dict[str, str]]:
        """生成Ledger条目列表（用于台账展示）

        Returns:
            Ledger格式的违规条目列表
        """
        entries = []
        for i, v in enumerate(violations, 1):
            entry = {
                "序号": str(i),
                "违规类型": v.violation_type.value if hasattr(v.violation_type, 'value') else str(v.violation_type),
                "严重程度": v.severity,
                "违规描述": v.description,
                "整改建议": v.recommendation,
                "患者ID": v.patient_id or "-",
                "申请单号": v.request_id or "-",
                "约束来源": v.constraint_name,
                "发现时间": v.detected_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            entries.append(entry)
        return entries

    def _generate_summary(self, violations: List[TransfusionViolation]) -> Dict[str, Any]:
        """生成违规汇总统计

        Returns:
            汇总统计字典
        """
        if not violations:
            return {
                "total_count": 0,
                "by_severity": {},
                "by_type": {},
                "decision": "通过",
                "decision_code": "PASS"
            }

        by_severity = {}
        by_type = {}

        for v in violations:
            # 按严重程度统计
            severity = v.severity
            by_severity[severity] = by_severity.get(severity, 0) + 1

            # 按类型统计
            vtype = str(v.violation_type)
            by_type[vtype] = by_type.get(vtype, 0) + 1

        # 决策判定
        severity_order = ["无", "低", "中", "中高", "高", "极高"]
        max_severity_idx = 0
        for sev in violations:
            try:
                idx = severity_order.index(sev.severity)
                if idx > max_severity_idx:
                    max_severity_idx = idx
            except ValueError:
                pass

        decision = "拦截" if max_severity_idx >= 4 else "建议审查"
        decision_code = "BLOCK" if max_severity_idx >= 4 else "REVIEW"

        return {
            "total_count": len(violations),
            "by_severity": by_severity,
            "by_type": by_type,
            "decision": decision,
            "decision_code": decision_code
        }

    def _get_passed_checks(
        self,
        patient: Patient,
        transfusion_request: TransfusionRequest
    ) -> List[Dict[str, str]]:
        """获取通过检查的项目列表"""
        passed = []

        # 血型检查
        blood_constraint = BloodTypeMutexConstraint()
        if not blood_constraint.check_constraint(
            patient.blood_type, patient.rh_factor,
            transfusion_request.donor_blood_type, transfusion_request.donor_rh
        ):
            passed.append({"检查项": "血型兼容性", "状态": "通过"})

        # 抗体检查
        antibody_constraint = AntibodyMutexConstraint()
        donor_antigens = self._infer_donor_antigens(
            transfusion_request.donor_blood_type,
            transfusion_request.donor_rh
        )
        if not antibody_constraint.check_constraint(patient.antibody_screen, donor_antigens):
            passed.append({"检查项": "抗体筛查兼容性", "状态": "通过"})

        # 交叉配血检查
        crossmatch_constraint = CrossmatchMutexConstraint()
        if not crossmatch_constraint.check_constraint(
            transfusion_request.major_crossmatch,
            transfusion_request.minor_crossmatch,
            transfusion_request.urgency
        ):
            passed.append({"检查项": "交叉配血兼容性", "状态": "通过"})

        return passed

    def batch_validate(
        self,
        data: List[Tuple[Patient, TransfusionRequest]]
    ) -> List[Dict[str, Any]]:
        """批量验证输血申请

        Args:
            data: (Patient, TransfusionRequest)元组列表

        Returns:
            每个申请的验证报告列表
        """
        reports = []
        for patient, request in data:
            report = self.get_conflict_report(patient, request)
            reports.append(report)
        return reports

    def export_ledger_csv(self, reports: List[Dict[str, Any]]) -> str:
        """导出Ledger CSV格式

        Args:
            reports: 验证报告列表

        Returns:
            CSV格式字符串
        """
        lines = []
        lines.append("序号,患者ID,申请单号,违规类型,严重程度,违规描述,整改建议,约束来源,发现时间")

        for i, report in enumerate(reports, 1):
            for entry in report.get("ledger_entries", []):
                lines.append(
                    f"{entry['序号']},"
                    f"{entry['患者ID']},"
                    f"{entry['申请单号']},"
                    f"{entry['违规类型']},"
                    f"{entry['严重程度']},"
                    f"\"{entry['违规描述']}\","
                    f"\"{entry['整改建议']}\","
                    f"{entry['约束来源']},"
                    f"{entry['发现时间']}"
                )

        return "\n".join(lines)

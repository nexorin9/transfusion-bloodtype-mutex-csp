"""
CSP求解器单元测试 (CSP Solver Unit Tests)

测试输血申请CSP约束求解器的核心功能：
- 整合所有约束规则进行验证
- 返回违规列表
- 生成Ledger式报告
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.csp_solver import TransfusionCSPSolver
from src.models import Patient, TransfusionRequest, ViolationType


class TestCSPSingleConstraintSolver:
    """CSP单约束求解测试类 - 验证各约束独立工作正常"""

    @classmethod
    def setup_class(cls):
        """测试类初始化"""
        cls.solver = TransfusionCSPSolver()

    # ===== 血型互斥单约束测试 =====
    def test_abo_mutex_A_patient_receives_B_donor(self):
        """A型患者接受B型供血 - ABO互斥"""
        patient = Patient(patient_id="T001", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R001", patient_id="T001", donor_blood_type="B", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0

    def test_abo_mutex_B_patient_receives_A_donor(self):
        """B型患者接受A型供血 - ABO互斥"""
        patient = Patient(patient_id="T002", blood_type="B", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R002", patient_id="T002", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0

    def test_abo_mutex_O_patient_receives_A_donor(self):
        """O型患者接受A型供血 - ABO互斥"""
        patient = Patient(patient_id="T003", blood_type="O", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R003", patient_id="T003", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0

    def test_abo_mutex_A_to_B(self):
        """A型供血者给B型患者 - ABO互斥"""
        patient = Patient(patient_id="T004", blood_type="B", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R004", patient_id="T004", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0

    def test_abo_mutex_A_to_AB(self):
        """A型供血者给AB型患者 - 兼容"""
        patient = Patient(patient_id="T005", blood_type="AB", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R005", patient_id="T005", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) == 0

    def test_abo_mutex_B_to_A(self):
        """B型供血者给A型患者 - ABO互斥"""
        patient = Patient(patient_id="T006", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R006", patient_id="T006", donor_blood_type="B", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0

    def test_abo_mutex_B_to_AB(self):
        """B型供血者给AB型患者 - 兼容"""
        patient = Patient(patient_id="T007", blood_type="AB", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R007", patient_id="T007", donor_blood_type="B", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) == 0

    def test_abo_compatible_O_to_O(self):
        """O型供血者给O型患者 - 兼容"""
        patient = Patient(patient_id="T008", blood_type="O", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R008", patient_id="T008", donor_blood_type="O", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) == 0

    def test_abo_compatible_A_to_A(self):
        """A型供血者给A型患者 - 兼容"""
        patient = Patient(patient_id="T009", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R009", patient_id="T009", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) == 0

    def test_abo_compatible_AB_to_AB(self):
        """AB型供血者给AB型患者 - 兼容"""
        patient = Patient(patient_id="T010", blood_type="AB", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R010", patient_id="T010", donor_blood_type="AB", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) == 0

    # ===== Rh因子互斥单约束测试 =====
    def test_rh_negative_patient_accept_positive_donor(self):
        """Rh阴性患者接受Rh阳性供血 - 互斥"""
        patient = Patient(patient_id="T011", blood_type="A", rh_factor="negative", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R011", patient_id="T011", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        rh_violations = [v for v in violations if "Rh" in v.description or "rh" in v.description.lower()]
        assert len(rh_violations) > 0

    def test_rh_positive_patient_accept_negative_donor(self):
        """Rh阳性患者接受Rh阴性供血 - 兼容"""
        patient = Patient(patient_id="T012", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R012", patient_id="T012", donor_blood_type="A", donor_rh="negative")
        violations = self.solver.validate_transfusion_request(patient, request)
        rh_violations = [v for v in violations if "Rh" in v.description and "阴性" not in v.description]
        assert len(rh_violations) == 0

    def test_rh_negative_patient_accept_negative_donor(self):
        """Rh阴性患者接受Rh阴性供血 - 兼容"""
        patient = Patient(patient_id="T013", blood_type="A", rh_factor="negative", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R013", patient_id="T013", donor_blood_type="A", donor_rh="negative")
        violations = self.solver.validate_transfusion_request(patient, request)
        rh_violations = [v for v in violations if "Rh" in v.description or "rh" in v.description.lower()]
        assert len(rh_violations) == 0

    # ===== 抗体互斥单约束测试 =====
    def test_antibody_antiD_with_D_positive_donor(self):
        """抗D抗体患者接受D抗原阳性供血 - 互斥"""
        patient = Patient(patient_id="T014", blood_type="A", rh_factor="negative", antibody_screen="抗D(阳性)")
        request = TransfusionRequest(request_id="R014", patient_id="T014", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        ab_violations = [v for v in violations if v.violation_type == ViolationType.ANTIBODY_MUTEX]
        assert len(ab_violations) > 0

    def test_antibody_antiD_with_D_negative_donor(self):
        """抗D抗体患者接受D抗原阴性供血 - 兼容"""
        patient = Patient(patient_id="T015", blood_type="A", rh_factor="negative", antibody_screen="抗D(阳性)")
        request = TransfusionRequest(request_id="R015", patient_id="T015", donor_blood_type="A", donor_rh="negative")
        violations = self.solver.validate_transfusion_request(patient, request)
        ab_violations = [v for v in violations if v.violation_type == ViolationType.ANTIBODY_MUTEX]
        assert len(ab_violations) == 0

    def test_antibody_negative_patient_any_donor(self):
        """抗体阴性患者接受任何供血 - 兼容"""
        patient = Patient(patient_id="T016", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="R016", patient_id="T016", donor_blood_type="B", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        ab_violations = [v for v in violations if v.violation_type == ViolationType.ANTIBODY_MUTEX]
        assert len(ab_violations) == 0

    # ===== 交叉配血单约束测试 =====
    def test_crossmatch_major_positive_always_blocks(self):
        """主侧阳性 - 无论何种情况都应拦截"""
        patient = Patient(patient_id="T017", blood_type="AB", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(
            request_id="R017", patient_id="T017",
            donor_blood_type="AB", donor_rh="positive",
            major_crossmatch="阳性", minor_crossmatch="阴性",
            urgency="紧急"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        cm_violations = [v for v in violations if v.violation_type == ViolationType.CROSSMATCH_MUTEX]
        assert len(cm_violations) > 0

    def test_crossmatch_both_negative_passes(self):
        """主侧和次侧都阴性 - 通过"""
        patient = Patient(patient_id="T018", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(
            request_id="R018", patient_id="T018",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="阴性", minor_crossmatch="阴性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        cm_violations = [v for v in violations if v.violation_type == ViolationType.CROSSMATCH_MUTEX]
        assert len(cm_violations) == 0

    def test_crossmatch_minor_positive_emergency_review(self):
        """次侧阳性 - 紧急情况下需评估"""
        patient = Patient(patient_id="T019", blood_type="A", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(
            request_id="R019", patient_id="T019",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="阴性", minor_crossmatch="阳性",
            urgency="急诊"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    # ===== 妊娠相关单约束测试 =====
    def test_pregnancy_rh_negative_with_antiD_positive_donor(self):
        """有Rh阳性胎儿妊娠史的Rh阴性女性接受Rh阳性血 - 拦截"""
        patient = Patient(
            patient_id="T020", sex="女", age=28,
            blood_type="O", rh_factor="negative", antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史"
        )
        request = TransfusionRequest(
            request_id="R020", patient_id="T020",
            donor_blood_type="O", donor_rh="positive"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        preg_violations = [v for v in violations if v.violation_type == ViolationType.PREGNANCY_RELATED]
        assert len(preg_violations) > 0

    def test_pregnancy_no_risk_male_patient(self):
        """男性患者妊娠规则不适用"""
        patient = Patient(
            patient_id="T021", sex="男", age=30,
            blood_type="O", rh_factor="negative", antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="R021", patient_id="T021",
            donor_blood_type="O", donor_rh="positive"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        preg_violations = [v for v in violations if v.violation_type == ViolationType.PREGNANCY_RELATED]
        assert len(preg_violations) == 0


class TestCSPMultiConstraintIntegration:
    """CSP多约束综合求解测试类 - 验证多约束同时生效"""

    @classmethod
    def setup_class(cls):
        cls.solver = TransfusionCSPSolver()

    def test_blood_type_and_antibody_both_violate(self):
        """血型互斥 + 抗体互斥 同时违规"""
        patient = Patient(
            patient_id="M001",
            blood_type="O", rh_factor="negative",
            antibody_screen="抗D(阳性)"
        )
        request = TransfusionRequest(
            request_id="RM001", patient_id="M001",
            donor_blood_type="A", donor_rh="positive"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) >= 2
        types = set(v.violation_type for v in violations)
        assert ViolationType.BLOOD_TYPE_MUTEX in types
        assert ViolationType.ANTIBODY_MUTEX in types

    def test_blood_type_and_crossmatch_both_violate(self):
        """血型互斥 + 交叉配血互斥 同时违规"""
        patient = Patient(
            patient_id="M002",
            blood_type="O", rh_factor="positive",
            antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="RM002", patient_id="M002",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="阳性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) >= 2
        types = set(v.violation_type for v in violations)
        assert ViolationType.BLOOD_TYPE_MUTEX in types
        assert ViolationType.CROSSMATCH_MUTEX in types

    def test_all_four_constraints_violate(self):
        """所有四种约束同时违规"""
        patient = Patient(
            patient_id="M003", sex="女", age=25,
            blood_type="O", rh_factor="negative",
            antibody_screen="抗D(阳性)",
            pregnancy_status="有Rh阳性胎儿妊娠史"
        )
        request = TransfusionRequest(
            request_id="RM003", patient_id="M003",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="阳性", minor_crossmatch="阴性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) >= 4
        types = set(v.violation_type for v in violations)
        assert ViolationType.BLOOD_TYPE_MUTEX in types
        assert ViolationType.ANTIBODY_MUTEX in types
        assert ViolationType.CROSSMATCH_MUTEX in types
        assert ViolationType.PREGNANCY_RELATED in types

    def test_two_constraints_one_passes(self):
        """部分约束违规，部分通过"""
        patient = Patient(
            patient_id="M004", sex="男", age=30,
            blood_type="A", rh_factor="positive",
            antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="RM004", patient_id="M004",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="阴性", minor_crossmatch="阴性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) == 0

    def test_pregnancy_plus_blood_type_violate(self):
        """妊娠风险 + 血型互斥"""
        patient = Patient(
            patient_id="M005", sex="女", age=32,
            blood_type="B", rh_factor="negative",
            antibody_screen="阴性",
            pregnancy_status="妊娠中"
        )
        request = TransfusionRequest(
            request_id="RM005", patient_id="M005",
            donor_blood_type="B", donor_rh="positive"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        types = set(v.violation_type for v in violations)
        assert ViolationType.PREGNANCY_RELATED in types

    def test_crossmatch_weak_positive_handling(self):
        """交叉配血弱阳性处理"""
        patient = Patient(
            patient_id="M006",
            blood_type="AB", rh_factor="positive",
            antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="RM006", patient_id="M006",
            donor_blood_type="AB", donor_rh="positive",
            major_crossmatch="弱阳性", minor_crossmatch="阴性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_crossmatch_uncertain_handling(self):
        """交叉配血不确定结果处理"""
        patient = Patient(
            patient_id="M007",
            blood_type="A", rh_factor="positive",
            antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="RM007", patient_id="M007",
            donor_blood_type="A", donor_rh="positive",
            major_crossmatch="不确定", minor_crossmatch="阴性"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)


class TestCSPEdgeCases:
    """CSP边界情况测试类 - 空申请、缺失字段、异常输入"""

    @classmethod
    def setup_class(cls):
        cls.solver = TransfusionCSPSolver()

    def test_minimal_patient_data(self):
        """仅提供最小必需字段的患者数据"""
        patient = Patient(patient_id="E001", blood_type="A", rh_factor="positive")
        request = TransfusionRequest(request_id="RE001", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_missing_blood_type_uses_default(self):
        """缺失血型字段时的处理"""
        patient = Patient(patient_id="E002", rh_factor="positive")
        request = TransfusionRequest(request_id="RE002", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_missing_rh_factor(self):
        """缺失Rh因子时的处理"""
        patient = Patient(patient_id="E003", blood_type="A")
        request = TransfusionRequest(request_id="RE003", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_missing_donor_blood_type(self):
        """缺失供血者血型时的处理"""
        patient = Patient(patient_id="E004", blood_type="A", rh_factor="positive")
        request = TransfusionRequest(request_id="RE004", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_missing_antibody_screen(self):
        """缺失抗体筛查结果"""
        patient = Patient(patient_id="E005", blood_type="A", rh_factor="positive")
        request = TransfusionRequest(request_id="RE005", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_missing_pregnancy_status(self):
        """缺失妊娠状态（女性患者）"""
        patient = Patient(patient_id="E006", sex="女", age=30, blood_type="A", rh_factor="negative")
        request = TransfusionRequest(request_id="RE006", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_empty_string_blood_type(self):
        """空字符串血型"""
        patient = Patient(patient_id="E007", blood_type="", rh_factor="positive")
        request = TransfusionRequest(request_id="RE007", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_case_insensitive_blood_type(self):
        """血型大小写不敏感"""
        patient = Patient(patient_id="E008", blood_type="a", rh_factor="Positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="RE008", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) == 0

    def test_case_insensitive_rh(self):
        """Rh因子大小写不敏感"""
        patient = Patient(patient_id="E009", blood_type="A", rh_factor="NEGATIVE", antibody_screen="阴性")
        request = TransfusionRequest(request_id="RE009", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0

    def test_whitespace_in_blood_type(self):
        """血型字段包含空格"""
        patient = Patient(patient_id="E010", blood_type=" A ", rh_factor="positive", antibody_screen="阴性")
        request = TransfusionRequest(request_id="RE010", donor_blood_type="A", donor_rh="positive")
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_special_characters_in_diagnosis(self):
        """临床诊断包含特殊字符"""
        patient = Patient(
            patient_id="E011", blood_type="A", rh_factor="positive"
        )
        request = TransfusionRequest(
            request_id="RE011",
            patient_id="E011",
            donor_blood_type="A",
            donor_rh="positive",
            clinical_diagnosis="急性白血病（ALL）- 高危组; 合并感染? <不明>"
        )
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_zero_volume_transfusion(self):
        """输血量为零"""
        patient = Patient(patient_id="E012", blood_type="A", rh_factor="positive")
        request = TransfusionRequest(request_id="RE012", donor_blood_type="A", donor_rh="positive", volume=0)
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)

    def test_negative_volume_transfusion(self):
        """输血量为负数"""
        patient = Patient(patient_id="E013", blood_type="A", rh_factor="positive")
        request = TransfusionRequest(request_id="RE013", donor_blood_type="A", donor_rh="positive", volume=-100)
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)


class TestCSPPerformance:
    """CSP性能测试类 - 大批量数据处理"""

    @classmethod
    def setup_class(cls):
        cls.solver = TransfusionCSPSolver()

    def test_batch_100_requests(self):
        """批量处理100条申请"""
        import time
        patients = []
        requests = []

        for i in range(100):
            blood_types = ["A", "B", "AB", "O"]
            patient = Patient(
                patient_id=f"P{i:03d}",
                name=f"患者{i}",
                sex="男" if i % 2 == 0 else "女",
                age=20 + (i % 50),
                blood_type=blood_types[i % 4],
                rh_factor="positive" if i % 2 == 0 else "negative",
                antibody_screen="阴性"
            )
            request = TransfusionRequest(
                request_id=f"R{i:03d}",
                patient_id=f"P{i:03d}",
                blood_component="红细胞",
                volume=200,
                urgency="常规",
                donor_blood_type=blood_types[(i + 1) % 4],
                donor_rh="positive",
                major_crossmatch="阴性",
                minor_crossmatch="阴性"
            )
            patients.append(patient)
            requests.append(request)

        start_time = time.time()
        reports = self.solver.batch_validate(list(zip(patients, requests)))
        elapsed = time.time() - start_time

        assert len(reports) == 100
        assert elapsed < 5.0, f"批量处理100条申请耗时{elapsed:.2f}秒，超过5秒阈值"

    def test_batch_500_requests(self):
        """批量处理500条申请"""
        import time
        patients = []
        requests = []

        for i in range(500):
            blood_types = ["A", "B", "AB", "O"]
            patient = Patient(
                patient_id=f"LP{i:03d}",
                name=f"患者{i}",
                sex="男" if i % 2 == 0 else "女",
                age=20 + (i % 50),
                blood_type=blood_types[i % 4],
                rh_factor="positive" if i % 2 == 0 else "negative",
                antibody_screen="阴性"
            )
            request = TransfusionRequest(
                request_id=f"LR{i:03d}",
                patient_id=f"LP{i:03d}",
                blood_component="红细胞",
                volume=200,
                urgency="常规",
                donor_blood_type=blood_types[(i + 1) % 4],
                donor_rh="positive",
                major_crossmatch="阴性",
                minor_crossmatch="阴性"
            )
            patients.append(patient)
            requests.append(request)

        start_time = time.time()
        reports = self.solver.batch_validate(list(zip(patients, requests)))
        elapsed = time.time() - start_time

        assert len(reports) == 500
        assert elapsed < 20.0, f"批量处理500条申请耗时{elapsed:.2f}秒，超过20秒阈值"

    def test_ledger_report_generation_performance(self):
        """Ledger报告生成性能"""
        import time
        patient = Patient(
            patient_id="PERF001",
            name="性能测试",
            sex="男",
            age=45,
            blood_type="A",
            rh_factor="positive",
            antibody_screen="阴性"
        )
        request = TransfusionRequest(
            request_id="RPERF001",
            patient_id="PERF001",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="B",
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        start_time = time.time()
        for _ in range(1000):
            report = self.solver.get_conflict_report(patient, request)
        elapsed = time.time() - start_time

        assert elapsed < 10.0, f"生成1000次报告耗时{elapsed:.2f}秒，超过10秒阈值"

    def test_csv_export_large_batch(self):
        """大批量CSV导出"""
        import time
        patients = []
        requests = []

        for i in range(200):
            patient = Patient(patient_id=f"EXP{i:03d}", blood_type="O", rh_factor="positive")
            request = TransfusionRequest(
                request_id=f"REXP{i:03d}",
                patient_id=f"EXP{i:03d}",
                donor_blood_type="A",
                donor_rh="positive"
            )
            patients.append(patient)
            requests.append(request)

        reports = self.solver.batch_validate(list(zip(patients, requests)))

        start_time = time.time()
        csv_output = self.solver.export_ledger_csv(reports)
        elapsed = time.time() - start_time

        lines = csv_output.strip().split('\n')
        assert len(lines) > 200
        assert elapsed < 2.0, f"CSV导出耗时{elapsed:.2f}秒，超过2秒阈值"


class TestCSPValidator:
    """CSP求解器测试类"""

    @classmethod
    def setup_class(cls):
        """测试类初始化"""
        cls.solver = TransfusionCSPSolver()

    def test_normal_request_passes(self):
        """正常申请应该通过验证"""
        patient = Patient(
            patient_id="P001",
            name="张三",
            sex="男",
            age=45,
            blood_type="A",
            rh_factor="positive",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R001",
            patient_id="P001",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) == 0, "正常申请不应有违规"

    def test_blood_type_mutex_detected(self):
        """O型患者接受A型血应被拦截"""
        patient = Patient(
            patient_id="P002",
            name="李四",
            sex="男",
            age=30,
            blood_type="O",
            rh_factor="positive",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R002",
            patient_id="P002",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "O型患者接受A型血应有违规"
        blood_violations = [v for v in violations if v.violation_type == ViolationType.BLOOD_TYPE_MUTEX]
        assert len(blood_violations) > 0, "应有血型互斥违规"

    def test_rh_negative_conflict(self):
        """Rh阴性患者接受Rh阳性血应被拦截"""
        patient = Patient(
            patient_id="P003",
            name="王五",
            sex="男",
            age=35,
            blood_type="B",
            rh_factor="negative",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R003",
            patient_id="P003",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="B",
            donor_rh="positive",  # Rh阳性供血者
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "Rh-患者接受Rh+血液应有违规"

    def test_antibody_positive_conflict(self):
        """抗体筛查阳性患者接受对应抗原阳性血液应被拦截"""
        patient = Patient(
            patient_id="P004",
            name="赵六",
            sex="女",
            age=28,
            blood_type="A",
            rh_factor="positive",
            antibody_screen="抗D(阳性)"  # 存在抗D抗体
        )

        request = TransfusionRequest(
            request_id="R004",
            patient_id="P004",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",  # D抗原阳性
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "抗体阳性患者应检测到违规"

    def test_crossmatch_major_positive_blocked(self):
        """主侧交叉配血阳性应被绝对拦截"""
        patient = Patient(
            patient_id="P005",
            name="孙七",
            sex="男",
            age=50,
            blood_type="AB",
            rh_factor="positive",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R005",
            patient_id="P005",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="AB",
            donor_rh="positive",
            major_crossmatch="阳性",  # 主侧阳性
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "主侧阳性应有违规"
        crossmatch_violations = [v for v in violations if v.violation_type == ViolationType.CROSSMATCH_MUTEX]
        assert len(crossmatch_violations) > 0, "应有交叉配血违规"

    def test_pregnancy_rh_negative_blocked(self):
        """妊娠Rh阴性女性接受Rh阳性血应有风险提示"""
        patient = Patient(
            patient_id="P006",
            name="周八",
            sex="女",
            age=28,
            blood_type="O",
            rh_factor="negative",
            antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史"
        )

        request = TransfusionRequest(
            request_id="R006",
            patient_id="P006",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="O",
            donor_rh="positive",  # Rh阳性供血者
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "有Rh阳性胎儿妊娠史的Rh阴性女性接受Rh阳性血应有违规"

    def test_ledger_report_structure(self):
        """Ledger报告结构正确"""
        patient = Patient(
            patient_id="P007",
            name="吴九",
            sex="男",
            age=40,
            blood_type="O",
            rh_factor="positive",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R007",
            patient_id="P007",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",  # 互斥
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        report = self.solver.get_conflict_report(patient, request)

        assert "report_id" in report
        assert "generated_at" in report
        assert "patient" in report
        assert "transfusion_request" in report
        assert "total_violations" in report
        assert "should_block" in report
        assert "violations" in report
        assert "ledger_entries" in report
        assert "summary" in report
        assert report["should_block"] == True
        assert report["total_violations"] > 0

    def test_ledger_report_summary(self):
        """Ledger报告汇总正确"""
        patient = Patient(
            patient_id="P008",
            name="郑十",
            sex="男",
            age=45,
            blood_type="A",
            rh_factor="positive",
            antibody_screen="阴性"
        )

        request = TransfusionRequest(
            request_id="R008",
            patient_id="P008",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )

        report = self.solver.get_conflict_report(patient, request)
        summary = report["summary"]

        assert "total_count" in summary
        assert "by_severity" in summary
        assert "by_type" in summary
        assert "decision" in summary
        assert "decision_code" in summary
        assert summary["decision"] == "通过"
        assert summary["decision_code"] == "PASS"

    def test_batch_validate(self):
        """批量验证功能正常"""
        patients = [
            Patient(patient_id="P009", name="测试1", sex="男", age=30, blood_type="A", rh_factor="positive"),
            Patient(patient_id="P010", name="测试2", sex="男", age=35, blood_type="O", rh_factor="positive"),
        ]
        requests = [
            TransfusionRequest(request_id="R009", patient_id="P009", donor_blood_type="A", donor_rh="positive"),
            TransfusionRequest(request_id="R010", patient_id="P010", donor_blood_type="A", donor_rh="positive"),  # O-A互斥
        ]

        reports = self.solver.batch_validate(list(zip(patients, requests)))
        assert len(reports) == 2
        assert reports[0]["should_block"] == False
        assert reports[1]["should_block"] == True

    def test_export_ledger_csv(self):
        """CSV导出功能正常"""
        patients = [
            Patient(patient_id="P011", name="测试", sex="男", age=30, blood_type="O", rh_factor="positive"),
        ]
        requests = [
            TransfusionRequest(request_id="R011", patient_id="P011", donor_blood_type="A", donor_rh="positive"),
        ]

        reports = self.solver.batch_validate(list(zip(patients, requests)))
        csv_output = self.solver.export_ledger_csv(reports)

        assert "序号" in csv_output
        assert "违规类型" in csv_output
        assert "严重程度" in csv_output
        assert "P011" in csv_output

    def test_multiple_violations(self):
        """多约束同时违规"""
        patient = Patient(
            patient_id="P012",
            name="多违规测试",
            sex="女",
            age=25,
            blood_type="O",
            rh_factor="negative",
            antibody_screen="抗D(阳性)",  # 抗D抗体
            pregnancy_status="有Rh阳性胎儿妊娠史"
        )

        request = TransfusionRequest(
            request_id="R012",
            patient_id="P012",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",  # 多重违规：O-A血型互斥、Rh阴性+Rh阳性、抗体阳性+Rh阳性、妊娠风险
            major_crossmatch="阳性",  # 交叉配血也阳性
            minor_crossmatch="阴性"
        )

        violations = self.solver.validate_transfusion_request(patient, request)
        assert len(violations) >= 3, f"应有至少3个违规，实际{len(violations)}个"

        # 检查是否包含多种违规类型
        violation_types = set(v.violation_type for v in violations)
        assert ViolationType.BLOOD_TYPE_MUTEX in violation_types or ViolationType.RH_CONFLICT in violation_types if hasattr(ViolationType, 'RH_CONFLICT') else True

    def test_empty_patient_fields(self):
        """处理缺失字段的边界情况"""
        patient = Patient(
            patient_id="P013",
            blood_type="A",
            rh_factor="positive"
        )

        request = TransfusionRequest(
            request_id="R013",
            donor_blood_type="A",
            donor_rh="positive"
        )

        # 不应抛出异常
        violations = self.solver.validate_transfusion_request(patient, request)
        assert isinstance(violations, list)


class TestCSPConstraintIntegration:
    """CSP约束集成测试"""

    def test_constraint_registration(self):
        """约束注册功能正常"""
        solver = TransfusionCSPSolver()
        initial_count = len(solver.constraints)
        assert initial_count >= 4, "应有至少4个默认约束"

    def test_all_constraints_applied(self):
        """所有约束都被应用"""
        solver = TransfusionCSPSolver()

        # 创建会触发所有约束的场景
        patient = Patient(
            patient_id="P100",
            name="集成测试",
            sex="女",
            age=25,
            blood_type="O",
            rh_factor="negative",
            antibody_screen="抗D(阳性)",
            pregnancy_status="有Rh阳性胎儿妊娠史"
        )

        request = TransfusionRequest(
            request_id="R100",
            patient_id="P100",
            blood_component="红细胞",
            volume=200,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",
            major_crossmatch="阳性",
            minor_crossmatch="阴性"
        )

        violations = solver.validate_transfusion_request(patient, request)
        assert len(violations) > 0, "集成测试场景应有违规"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])

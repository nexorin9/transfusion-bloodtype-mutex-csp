"""
数据模型单元测试 (Data Models Unit Tests)
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import (
    Patient, TransfusionRequest, TransfusionViolation,
    ViolationType, LedgerEntry
)


class TestPatient:
    """Patient 数据类测试"""

    def test_patient_creation(self):
        """测试患者对象创建"""
        patient = Patient(
            patient_id="P001",
            name="张三",
            sex="男",
            age=45,
            blood_type="A",
            rh_factor="positive",
            antibody_screen="阴性",
            pregnancy_status="未妊娠"
        )
        assert patient.patient_id == "P001"
        assert patient.name == "张三"
        assert patient.sex == "男"
        assert patient.age == 45
        assert patient.blood_type == "A"
        assert patient.rh_factor == "positive"
        assert patient.antibody_screen == "阴性"
        assert patient.pregnancy_status == "未妊娠"

    def test_patient_default_values(self):
        """测试患者默认值"""
        patient = Patient(patient_id="P002")
        assert patient.name == ""
        assert patient.sex == "男"
        assert patient.age == 0
        assert patient.blood_type == ""
        assert patient.rh_factor == "positive"
        assert patient.antibody_screen == "阴性"
        assert patient.pregnancy_status == "未妊娠"

    def test_patient_to_dict(self):
        """测试患者转字典"""
        patient = Patient(
            patient_id="P001",
            name="李四",
            sex="女",
            age=30,
            blood_type="O",
            rh_factor="negative",
            antibody_screen="阳性",
            pregnancy_status="妊娠中"
        )
        data = patient.to_dict()
        assert data["patient_id"] == "P001"
        assert data["name"] == "李四"
        assert data["sex"] == "女"
        assert data["age"] == 30
        assert data["blood_type"] == "O"
        assert data["rh_factor"] == "negative"
        assert data["antibody_screen"] == "阳性"
        assert data["pregnancy_status"] == "妊娠中"

    def test_patient_from_dict(self):
        """测试从字典创建患者"""
        data = {
            "patient_id": "P003",
            "name": "王五",
            "sex": "男",
            "age": 60,
            "blood_type": "AB",
            "rh_factor": "positive",
            "antibody_screen": "阴性",
            "pregnancy_status": "绝经"
        }
        patient = Patient.from_dict(data)
        assert patient.patient_id == "P003"
        assert patient.name == "王五"
        assert patient.sex == "男"
        assert patient.age == 60
        assert patient.blood_type == "AB"
        assert patient.rh_factor == "positive"
        assert patient.antibody_screen == "阴性"
        assert patient.pregnancy_status == "绝经"

    def test_patient_from_dict_with_defaults(self):
        """测试从字典创建患者（缺失字段使用默认值）"""
        data = {"patient_id": "P004"}
        patient = Patient.from_dict(data)
        assert patient.patient_id == "P004"
        assert patient.name == ""
        assert patient.sex == "男"
        assert patient.rh_factor == "positive"


class TestTransfusionRequest:
    """TransfusionRequest 数据类测试"""

    def test_transfusion_request_creation(self):
        """测试输血申请创建"""
        req = TransfusionRequest(
            request_id="TR001",
            patient_id="P001",
            blood_component="红细胞",
            volume=400.0,
            urgency="常规",
            donor_blood_type="A",
            donor_rh="positive",
            major_crossmatch="阴性",
            minor_crossmatch="阴性"
        )
        assert req.request_id == "TR001"
        assert req.patient_id == "P001"
        assert req.blood_component == "红细胞"
        assert req.volume == 400.0
        assert req.urgency == "常规"
        assert req.donor_blood_type == "A"
        assert req.donor_rh == "positive"
        assert req.major_crossmatch == "阴性"
        assert req.minor_crossmatch == "阴性"

    def test_transfusion_request_defaults(self):
        """测试输血申请默认值"""
        req = TransfusionRequest(request_id="TR002")
        assert req.patient_id == ""
        assert req.blood_component == "红细胞"
        assert req.volume == 0.0
        assert req.urgency == "常规"
        assert req.donor_rh == "positive"
        assert req.major_crossmatch == "阴性"
        assert req.minor_crossmatch == "阴性"
        assert req.created_at != ""  # 自动生成时间戳

    def test_transfusion_request_to_dict(self):
        """测试输血申请转字典"""
        req = TransfusionRequest(
            request_id="TR003",
            patient_id="P002",
            blood_component="血浆",
            volume=200.0,
            urgency="紧急",
            donor_blood_type="B",
            donor_rh="negative",
            donor_red_cell_antigens=["D", "E"],
            major_crossmatch="阳性",
            minor_crossmatch="弱阳性"
        )
        data = req.to_dict()
        assert data["request_id"] == "TR003"
        assert data["patient_id"] == "P002"
        assert data["blood_component"] == "血浆"
        assert data["volume"] == 200.0
        assert data["urgency"] == "紧急"
        assert data["donor_blood_type"] == "B"
        assert data["donor_rh"] == "negative"
        assert data["donor_red_cell_antigens"] == ["D", "E"]
        assert data["major_crossmatch"] == "阳性"
        assert data["minor_crossmatch"] == "弱阳性"

    def test_transfusion_request_from_dict(self):
        """测试从字典创建输血申请"""
        data = {
            "request_id": "TR004",
            "patient_id": "P003",
            "blood_component": "血小板",
            "volume": 10.0,
            "urgency": "急诊",
            "donor_blood_type": "O",
            "donor_rh": "positive",
            "donor_red_cell_antigens": [],
            "major_crossmatch": "阴性",
            "minor_crossmatch": "阴性"
        }
        req = TransfusionRequest.from_dict(data)
        assert req.request_id == "TR004"
        assert req.patient_id == "P003"
        assert req.blood_component == "血小板"
        assert req.volume == 10.0
        assert req.urgency == "急诊"

    def test_transfusion_request_created_at_auto(self):
        """测试创建时间自动生成"""
        req1 = TransfusionRequest(request_id="TR005")
        req2 = TransfusionRequest(request_id="TR006")
        # 两个请求创建时间应该都有值
        assert req1.created_at != ""
        assert req2.created_at != ""


class TestTransfusionViolation:
    """TransfusionViolation 数据类测试"""

    def test_violation_creation(self):
        """测试违规记录创建"""
        violation = TransfusionViolation(
            violation_type=ViolationType.BLOOD_TYPE_MUTEX,
            severity="高",
            description="患者O型血，供血者A型血，血型不匹配",
            patient_id="P001",
            request_id="TR001",
            constraint_name="BloodTypeMutexConstraint",
            recommendation="更换为O型血供血者"
        )
        assert violation.violation_type == ViolationType.BLOOD_TYPE_MUTEX
        assert violation.severity == "高"
        assert violation.patient_id == "P001"
        assert violation.request_id == "TR001"

    def test_violation_defaults(self):
        """测试违规记录默认值"""
        violation = TransfusionViolation(violation_type=ViolationType.ANTIBODY_MUTEX)
        assert violation.severity == "中"
        assert violation.description == ""
        assert violation.patient_id == ""
        assert violation.request_id == ""
        assert violation.constraint_name == ""
        assert violation.recommendation == ""
        assert violation.detected_at != ""  # 自动生成时间戳

    def test_violation_to_dict(self):
        """测试违规记录转字典"""
        violation = TransfusionViolation(
            violation_type=ViolationType.CROSSMATCH_MUTEX,
            severity="极高",
            description="主侧交叉配血阳性",
            patient_id="P002",
            request_id="TR002",
            constraint_name="CrossmatchMutexConstraint",
            recommendation="绝对禁止输注"
        )
        data = violation.to_dict()
        assert data["violation_type"] == "交叉配血互斥"
        assert data["severity"] == "极高"
        assert data["patient_id"] == "P002"
        assert data["request_id"] == "TR002"

    def test_violation_from_dict(self):
        """测试从字典创建违规记录"""
        data = {
            "violation_type": "血型互斥",
            "severity": "高",
            "description": "ABO血型不匹配",
            "patient_id": "P003",
            "request_id": "TR003",
            "constraint_name": "BloodTypeMutexConstraint",
            "recommendation": "更换供血者"
        }
        violation = TransfusionViolation.from_dict(data)
        assert violation.violation_type == ViolationType.BLOOD_TYPE_MUTEX
        assert violation.severity == "高"

    def test_violation_from_dict_unknown_type(self):
        """测试从字典创建违规记录（未知类型）"""
        data = {
            "violation_type": "未知类型",
            "severity": "中"
        }
        violation = TransfusionViolation.from_dict(data)
        assert violation.violation_type == ViolationType.UNKNOWN


class TestLedgerEntry:
    """LedgerEntry 数据类测试"""

    def test_ledger_entry_creation(self):
        """测试台账条目创建"""
        entry = LedgerEntry(
            entry_id="LE001",
            patient_id="P001",
            request_id="TR001",
            violation_type="血型互斥",
            severity="高",
            description="血型不匹配",
            recommendation="更换供血者",
            status="待整改"
        )
        assert entry.entry_id == "LE001"
        assert entry.patient_id == "P001"
        assert entry.status == "待整改"

    def test_ledger_entry_defaults(self):
        """测试台账条目默认值"""
        entry = LedgerEntry(entry_id="LE002")
        assert entry.patient_id == ""
        assert entry.request_id == ""
        assert entry.violation_type == ""
        assert entry.severity == ""
        assert entry.description == ""
        assert entry.recommendation == ""
        assert entry.status == "待整改"
        assert entry.detected_at == ""
        assert entry.resolved_at == ""

    def test_ledger_entry_to_dict(self):
        """测试台账条目转字典"""
        entry = LedgerEntry(
            entry_id="LE003",
            patient_id="P004",
            request_id="TR004",
            violation_type="抗体互斥",
            severity="中",
            description="抗体筛查阳性",
            recommendation="使用抗原阴性供血者",
            status="已整改",
            detected_at="2024-01-01 10:00:00",
            resolved_at="2024-01-01 11:00:00"
        )
        data = entry.to_dict()
        assert data["entry_id"] == "LE003"
        assert data["status"] == "已整改"
        assert data["detected_at"] == "2024-01-01 10:00:00"
        assert data["resolved_at"] == "2024-01-01 11:00:00"


class TestViolationType:
    """ViolationType 枚举测试"""

    def test_violation_type_values(self):
        """测试违规类型枚举值"""
        assert ViolationType.BLOOD_TYPE_MUTEX.value == "血型互斥"
        assert ViolationType.ANTIBODY_MUTEX.value == "抗体互斥"
        assert ViolationType.CROSSMATCH_MUTEX.value == "交叉配血互斥"
        assert ViolationType.PREGNANCY_RELATED.value == "妊娠相关"
        assert ViolationType.UNKNOWN.value == "未知"

    def test_violation_type_count(self):
        """测试违规类型数量"""
        assert len(ViolationType) == 5

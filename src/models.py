"""
数据模型 (Data Models)

定义输血申请CSP求解器使用的数据模型：
- Patient: 患者信息
- TransfusionRequest: 输血申请记录
- TransfusionViolation: 输血违规记录
- ViolationType: 违规类型枚举
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime


class ViolationType(Enum):
    """违规类型枚举"""
    BLOOD_TYPE_MUTEX = "血型互斥"
    ANTIBODY_MUTEX = "抗体互斥"
    CROSSMATCH_MUTEX = "交叉配血互斥"
    PREGNANCY_RELATED = "妊娠相关"
    UNKNOWN = "未知"


@dataclass
class Patient:
    """患者信息数据类

    Attributes:
        patient_id: 患者ID
        name: 姓名
        sex: 性别（男/女）
        age: 年龄
        blood_type: ABO血型 (A/B/AB/O)
        rh_factor: Rh因子 (positive/negative/+/-/Rh+/Rh-)
        antibody_screen: 抗体筛查结果
        pregnancy_status: 妊娠状态（仅对女性）
    """
    patient_id: str
    name: str = ""
    sex: str = "男"
    age: int = 0
    blood_type: str = ""
    rh_factor: str = "positive"
    antibody_screen: str = "阴性"
    pregnancy_status: str = "未妊娠"  # 未妊娠/妊娠中/有妊娠史/有Rh阳性胎儿妊娠史/绝经/不详

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "sex": self.sex,
            "age": self.age,
            "blood_type": self.blood_type,
            "rh_factor": self.rh_factor,
            "antibody_screen": self.antibody_screen,
            "pregnancy_status": self.pregnancy_status
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Patient":
        """从字典创建"""
        return cls(
            patient_id=data.get("patient_id", ""),
            name=data.get("name", ""),
            sex=data.get("sex", "男"),
            age=data.get("age", 0),
            blood_type=data.get("blood_type", ""),
            rh_factor=data.get("rh_factor", "positive"),
            antibody_screen=data.get("antibody_screen", "阴性"),
            pregnancy_status=data.get("pregnancy_status", "未妊娠")
        )


@dataclass
class TransfusionRequest:
    """输血申请记录数据类

    Attributes:
        request_id: 申请单号
        patient_id: 患者ID
        blood_component: 血液成分（红细胞/血浆/血小板/全血等）
        volume: 申请血量 (ml)
        urgency: 急迫程度（常规/紧急/急诊）
        donor_blood_type: 供血者血型
        donor_rh: 供血者Rh因子
        donor_red_cell_antigens: 供血者红细胞抗原列表（可选）
        major_crossmatch: 主侧交叉配血结果
        minor_crossmatch: 次侧交叉配血结果
        clinical_diagnosis: 临床诊断
        transfusion_indication: 输血指征
        created_at: 申请时间
    """
    request_id: str
    patient_id: str = ""
    blood_component: str = "红细胞"
    volume: float = 0.0
    urgency: str = "常规"
    donor_blood_type: str = ""
    donor_rh: str = "positive"
    donor_red_cell_antigens: List[str] = field(default_factory=list)
    major_crossmatch: str = "阴性"
    minor_crossmatch: str = "阴性"
    clinical_diagnosis: str = ""
    transfusion_indication: str = ""
    created_at: str = ""

    def __post_init__(self):
        """初始化后处理"""
        if not self.created_at:
            self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "request_id": self.request_id,
            "patient_id": self.patient_id,
            "blood_component": self.blood_component,
            "volume": self.volume,
            "urgency": self.urgency,
            "donor_blood_type": self.donor_blood_type,
            "donor_rh": self.donor_rh,
            "donor_red_cell_antigens": self.donor_red_cell_antigens,
            "major_crossmatch": self.major_crossmatch,
            "minor_crossmatch": self.minor_crossmatch,
            "clinical_diagnosis": self.clinical_diagnosis,
            "transfusion_indication": self.transfusion_indication,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TransfusionRequest":
        """从字典创建"""
        return cls(
            request_id=data.get("request_id", ""),
            patient_id=data.get("patient_id", ""),
            blood_component=data.get("blood_component", "红细胞"),
            volume=data.get("volume", 0.0),
            urgency=data.get("urgency", "常规"),
            donor_blood_type=data.get("donor_blood_type", ""),
            donor_rh=data.get("donor_rh", "positive"),
            donor_red_cell_antigens=data.get("donor_red_cell_antigens", []),
            major_crossmatch=data.get("major_crossmatch", "阴性"),
            minor_crossmatch=data.get("minor_crossmatch", "阴性"),
            clinical_diagnosis=data.get("clinical_diagnosis", ""),
            transfusion_indication=data.get("transfusion_indication", ""),
            created_at=data.get("created_at", "")
        )


@dataclass
class TransfusionViolation:
    """输血违规记录数据类

    用于存储输血申请验证过程中发现的违规情况，
    支持Ledger式台账展示和整改追踪。

    Attributes:
        violation_type: 违规类型
        severity: 严重程度（无/低/中/中高/高/极高）
        description: 违规描述
        patient_id: 患者ID
        request_id: 申请单号
        constraint_name: 触发的约束名称
        recommendation: 整改建议
        detected_at: 发现时间
    """
    violation_type: ViolationType
    severity: str = "中"
    description: str = ""
    patient_id: str = ""
    request_id: str = ""
    constraint_name: str = ""
    recommendation: str = ""
    detected_at: str = ""

    def __post_init__(self):
        """初始化后处理"""
        if not self.detected_at:
            self.detected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "violation_type": self.violation_type.value if hasattr(self.violation_type, 'value') else str(self.violation_type),
            "severity": self.severity,
            "description": self.description,
            "patient_id": self.patient_id,
            "request_id": self.request_id,
            "constraint_name": self.constraint_name,
            "recommendation": self.recommendation,
            "detected_at": self.detected_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TransfusionViolation":
        """从字典创建"""
        vtype = data.get("violation_type", "未知")
        if isinstance(vtype, str):
            try:
                vtype = ViolationType(vtype)
            except ValueError:
                vtype = ViolationType.UNKNOWN

        return cls(
            violation_type=vtype,
            severity=data.get("severity", "中"),
            description=data.get("description", ""),
            patient_id=data.get("patient_id", ""),
            request_id=data.get("request_id", ""),
            constraint_name=data.get("constraint_name", ""),
            recommendation=data.get("recommendation", ""),
            detected_at=data.get("detected_at", "")
        )


@dataclass
class LedgerEntry:
    """Ledger台账条目（用于兼容旧接口）"""
    entry_id: str = ""
    patient_id: str = ""
    request_id: str = ""
    violation_type: str = ""
    severity: str = ""
    description: str = ""
    recommendation: str = ""
    status: str = "待整改"  # 待整改/已整改/无法整改
    detected_at: str = ""
    resolved_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "entry_id": self.entry_id,
            "patient_id": self.patient_id,
            "request_id": self.request_id,
            "violation_type": self.violation_type,
            "severity": self.severity,
            "description": self.description,
            "recommendation": self.recommendation,
            "status": self.status,
            "detected_at": self.detected_at,
            "resolved_at": self.resolved_at
        }

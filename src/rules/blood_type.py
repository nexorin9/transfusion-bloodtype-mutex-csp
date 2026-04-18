"""
血型互斥约束规则 (Blood Type Mutex Constraint Rules)

ABO血型系统：
- A型血红细胞表面有A抗原，血清中有抗B抗体
- B型血红细胞表面有B抗原，血清中有抗A抗体
- AB型血红细胞表面有A和B抗原，血清中无抗体
- O型血红细胞表面无抗原，血清中有抗A和抗B抗体

Rh因子系统：
- Rh阳性(Rh+)：红细胞表面有D抗原
- Rh阴性(Rh-)：红细胞表面无D抗原

互斥定义（基于抗原-抗体反应）：
当供血者血液中的抗原与受血者血清中的抗体相遇时，会引发溶血反应，构成互斥。
"""

from typing import List, Tuple, Optional, Dict


# ABO血型互斥对 (patient_type, donor_type) -> 是否互斥
# 受血者血清中的抗体若攻击供血者红细胞上的抗原，则互斥
ABO_MUTEX_PAIRS: List[Tuple[str, str]] = [
    # O型受血者：血清中有抗A、抗B抗体，不能接受A、B、AB型血
    ('O', 'A'),
    ('O', 'B'),
    ('O', 'AB'),
    # A型受血者：血清中有抗B抗体，不能接受B、AB型血
    ('A', 'B'),
    ('A', 'AB'),
    # B型受血者：血清中有抗A抗体，不能接受A、AB型血
    ('B', 'A'),
    ('B', 'AB'),
    # AB型受血者：血清中无抗体，可接受任何血型（非互斥）
    # 注意：AB可接受所有血型，因此不列入互斥对
]

# Rh因子互斥规则
# (patient_rh, donor_rh) -> 是否互斥
# Rh阴性患者血清中可能有抗D抗体，不能接受Rh阳性血液
RH_MUTEX_RULES: Dict[Tuple[str, str], bool] = {
    ('negative', 'positive'): True,   # Rh- 患者不能接受 Rh+ 血液（会产生抗D抗体）
    ('positive', 'positive'): False,  # Rh+ 患者可接受 Rh+ 血液
    ('negative', 'negative'): False,   # Rh- 患者可接受 Rh- 血液
    ('positive', 'negative'): False,   # Rh+ 患者可接受 Rh- 血液（极少溶血风险）
}

# ABO血型名称映射（支持多种表示方式）
ABO_BLOOD_TYPES = ['A', 'B', 'AB', 'O']
RH_FACTORS = ['positive', 'negative', 'Rh+', 'Rh-', '+', '-']

# ABO血型互斥对的便捷查询
ABO_MUTEX_MAP: Dict[Tuple[str, str], bool] = {
    (patient, donor): True
    for patient, donor in ABO_MUTEX_PAIRS
}


class BloodTypeMutexConstraint:
    """血型互斥约束检查器

    检查输血申请中受血者与供血者之间的ABO血型和Rh因子兼容性。
    不兼容的输血会触发拦截并生成Ledger式违规清单。
    """

    def __init__(self):
        self.name = "血型互斥约束"
        self.description = "ABO血型系统和Rh因子系统互斥规则"

    def check_constraint(
        self,
        patient_blood_type: str,
        patient_rh: str,
        donor_blood_type: str,
        donor_rh: str
    ) -> bool:
        """
        检查血型互斥约束

        Args:
            patient_blood_type: 受血者ABO血型 (A/B/AB/O)
            patient_rh: 受血者Rh因子 (positive/negative 或 +/- 或 Rh+/Rh-)
            donor_blood_type: 供血者ABO血型 (A/B/AB/O)
            donor_rh: 供血者Rh因子 (positive/negative 或 +/- 或 Rh+/Rh-)

        Returns:
            True if there is a mutex conflict (transfusion should be blocked)
            False if compatible
        """
        # 标准化血型表示
        patient_blood_type = patient_blood_type.upper().strip()
        donor_blood_type = donor_blood_type.upper().strip()
        patient_rh = self._normalize_rh(patient_rh)
        donor_rh = self._normalize_rh(donor_rh)

        # 检查ABO血型互斥
        if self._is_abo_mutex(patient_blood_type, donor_blood_type):
            return True

        # 检查Rh因子互斥
        if self._is_rh_mutex(patient_rh, donor_rh):
            return True

        return False

    def _normalize_rh(self, rh: str) -> str:
        """标准化Rh因子表示"""
        rh = rh.lower().strip()
        if rh in ['positive', 'rh+', '+']:
            return 'positive'
        elif rh in ['negative', 'rh-', '-']:
            return 'negative'
        return rh

    def _is_abo_mutex(self, patient_type: str, donor_type: str) -> bool:
        """检查ABO血型是否互斥"""
        return (patient_type, donor_type) in ABO_MUTEX_MAP

    def _is_rh_mutex(self, patient_rh: str, donor_rh: str) -> bool:
        """检查Rh因子是否互斥"""
        key = (patient_rh, donor_rh)
        return RH_MUTEX_RULES.get(key, False)

    def get_conflict_description(
        self,
        patient_blood_type: str,
        patient_rh: str,
        donor_blood_type: str,
        donor_rh: str
    ) -> Optional[str]:
        """
        获取冲突描述

        Returns:
            冲突描述字符串，若无冲突则返回None
        """
        patient_blood_type = patient_blood_type.upper().strip()
        donor_blood_type = donor_blood_type.upper().strip()
        patient_rh = self._normalize_rh(patient_rh)
        donor_rh = self._normalize_rh(donor_rh)

        conflicts = []

        # ABO冲突
        if self._is_abo_mutex(patient_blood_type, donor_blood_type):
            conflict = self._get_abo_conflict_reason(patient_blood_type, donor_blood_type)
            conflicts.append(conflict)

        # Rh冲突
        if self._is_rh_mutex(patient_rh, donor_rh):
            conflict = self._get_rh_conflict_reason(patient_rh, donor_rh)
            conflicts.append(conflict)

        if conflicts:
            return "；".join(conflicts)
        return None

    def _get_abo_conflict_reason(self, patient_type: str, donor_type: str) -> str:
        """获取ABO血型冲突原因"""
        reasons = {
            ('O', 'A'): "O型受血者血清含抗A抗体，会攻击A型供血者红细胞",
            ('O', 'B'): "O型受血者血清含抗B抗体，会攻击B型供血者红细胞",
            ('O', 'AB'): "O型受血者血清含抗A、抗B抗体，会攻击AB型供血者红细胞",
            ('A', 'B'): "A型受血者血清含抗B抗体，会攻击B型供血者红细胞",
            ('A', 'AB'): "A型受血者血清含抗B抗体，会攻击AB型供血者红细胞",
            ('B', 'A'): "B型受血者血清含抗A抗体，会攻击A型供血者红细胞",
            ('B', 'AB'): "B型受血者血清含抗A抗体，会攻击AB型供血者红细胞",
        }
        return reasons.get((patient_type, donor_type), f"{patient_type}型与{donor_type}型ABO血型不兼容")

    def _get_rh_conflict_reason(self, patient_rh: str, donor_rh: str) -> str:
        """获取Rh因子冲突原因"""
        if patient_rh == 'negative' and donor_rh == 'positive':
            return "Rh阴性受血者体内无D抗原，接受Rh阳性血液后可能产生抗D抗体（致敏）"
        return f"Rh{patient_rh}与Rh{donor_rh}不兼容"

    def get_compatible_blood_types(self, patient_blood_type: str, patient_rh: str) -> List[str]:
        """
        获取与受血者兼容的血型列表

        Args:
            patient_blood_type: 受血者ABO血型
            patient_rh: 受血者Rh因子

        Returns:
            兼容的血型列表，格式如 ["A+", "O+", ...]
        """
        patient_blood_type = patient_blood_type.upper().strip()
        patient_rh = self._normalize_rh(patient_rh)

        compatible = []
        for bt in ABO_BLOOD_TYPES:
            for rh in ['positive', 'negative']:
                donor_type = f"{bt}{'+' if rh == 'positive' else '-'}"
                if not self.check_constraint(patient_blood_type, patient_rh, bt, rh):
                    compatible.append(donor_type)

        return compatible

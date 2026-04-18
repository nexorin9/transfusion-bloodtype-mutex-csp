"""
妊娠/生育状态互斥约束规则 (Pregnancy-Related Mutex Constraint Rules)

妊娠/生育状态相关输血安全规则：
- 育龄期女性（18-50岁）Rh阴性患者，如有妊娠史，需特别关注抗D抗体风险
- 有妊娠史的Rh阴性女性，可能已产生抗D抗体（若曾孕育Rh阳性胎儿）
- 抗D抗体风险：一旦产生，再次接受Rh阳性血液会引发严重溶血反应
- 输血申请时需关联患者妊娠状态和生育史

临床背景：
- 妊娠过程中，胎儿红细胞可能进入母体循环，刺激产生抗体
- Rh阴性母亲孕育Rh阳性胎儿时，首次妊娠通常安全（不产生抗体）
- 但后续妊娠或输血可能触发免疫应答
- 育龄期女性在输血前应详细询问妊娠史和生育史
"""

from typing import Optional, List, Dict


# 妊娠相关风险等级
class PregnancyRiskLevel:
    """妊娠相关输血风险等级"""
    NO_RISK = "无风险"
    LOW_RISK = "低风险"
    MEDIUM_RISK = "中风险"
    HIGH_RISK = "高风险"
    BLOCK = "禁止输注"


# 妊娠状态枚举
PREGNANCY_STATUS = {
    "未妊娠": "未妊娠",
    "妊娠中": "妊娠中",
    "有妊娠史": "有妊娠史",
    "有Rh阳性胎儿妊娠史": "有Rh阳性胎儿妊娠史",
    "绝经": "绝经",
    "不详": "不详",
}


class PregnancyRelatedConstraint:
    """妊娠/生育状态互斥约束检查器

    检查育龄期女性Rh阴性患者的妊娠史与输血申请的兼容性。
    核心风险：有妊娠史的Rh阴性女性可能已产生抗D抗体，
    接受Rh阳性血液会引发严重溶血反应。
    """

    def __init__(self):
        self.name = "妊娠/生育状态互斥约束"
        self.description = "育龄期女性Rh阴性患者妊娠史与输血兼容性规则"

    def check_constraint(
        self,
        patient_rh: str,
        patient_sex: str,
        patient_age: int,
        patient_antibody_screen: str,
        pregnancy_status: str,
        donor_rh: str,
        urgency: str = "常规"
    ) -> bool:
        """
        检查妊娠相关互斥约束

        Args:
            patient_rh: 受血者Rh因子（阳性/阴性、+/—）
            patient_sex: 受血者性别
            patient_age: 受血者年龄
            patient_antibody_screen: 受血者抗体筛查结果
            pregnancy_status: 妊娠状态（未妊娠/妊娠中/有妊娠史/有Rh阳性胎儿妊娠史/绝经/不详）
            donor_rh: 供血者Rh因子
            urgency: 输血急迫程度（常规/紧急/急诊）

        Returns:
            True if transfusion should be blocked
            False if compatible
        """
        # 只针对女性患者
        if not self._is_female(patient_sex):
            return False

        # 只针对育龄期女性（18-50岁）
        if not self._is_childbearing_age(patient_age):
            return False

        # 只针对Rh阴性患者
        if not self._is_rh_negative(patient_rh):
            return False

        # 如果抗体筛查已明确有抗D抗体，Rh阳性供血者绝对禁止
        if self._has_anti_d_antibody(patient_antibody_screen):
            if self._is_rh_positive(donor_rh):
                return True

        # 有Rh阳性胎儿妊娠史，Rh阳性供血者高风险
        if pregnancy_status == "有Rh阳性胎儿妊娠史":
            if self._is_rh_positive(donor_rh):
                # 紧急/急诊情况下需权衡，但常规应拦截
                if urgency == "常规":
                    return True
                # 紧急情况提示风险但不绝对拦截
                return False  # 紧急情况下由临床医生权衡

        # 有妊娠史（包括有Rh阳性胎儿妊娠史），Rh阳性供血者需评估
        if pregnancy_status in ["有妊娠史", "有Rh阳性胎儿妊娠史"]:
            # 先检查抗体筛查是否有抗D
            if not self._has_anti_d_antibody(patient_antibody_screen):
                # 抗体筛查阴性但有妊娠史，仍属于风险人群
                # 建议使用Rh阴性血液，但非绝对禁止
                pass  # 不拦截，但会在描述中提示风险

        # 妊娠中女性，Rh阳性供血者需特别谨慎
        if pregnancy_status == "妊娠中":
            if self._is_rh_positive(donor_rh):
                # 妊娠中接受Rh阳性血液可能刺激抗体产生
                # 影响当前妊娠和未来孕育
                if urgency == "常规":
                    return True  # 常规输血建议使用Rh阴性血液

        return False

    def _is_female(self, sex: str) -> bool:
        """判断是否为女性"""
        if not sex:
            return False
        sex_upper = sex.upper().strip()
        return sex_upper in ["女", "FEMALE", "F", "女性"]

    def _is_childbearing_age(self, age: int) -> bool:
        """判断是否为育龄期女性（18-50岁）"""
        return 18 <= age <= 50

    def _is_rh_negative(self, rh: str) -> bool:
        """判断是否为Rh阴性"""
        if not rh:
            return False
        rh_upper = rh.upper().strip()
        # 负号、阴性、negative等都视为Rh阴性
        return ("-" in rh_upper or "阴" in rh_upper or
                "NEGATIVE" in rh_upper or "RH-" in rh_upper or
                rh_upper == "—")

    def _is_rh_positive(self, rh: str) -> bool:
        """判断是否为Rh阳性"""
        if not rh:
            return False
        rh_upper = rh.upper().strip()
        return ("+" in rh_upper and "阴" not in rh_upper and "NEGATIVE" not in rh_upper) or rh_upper in ["阳性", "RH+", "POSITIVE", "RH POSITIVE"]

    def _has_anti_d_antibody(self, antibody_screen: str) -> bool:
        """判断抗体筛查中是否含有抗D抗体"""
        if not antibody_screen:
            return False
        antibody_upper = antibody_screen.upper()
        # 检查明确的抗D抗体阳性
        return ("抗D" in antibody_screen and
                ("阳" in antibody_upper or "(+)" in antibody_screen or "阳性" in antibody_upper))

    def get_conflict_description(
        self,
        patient_rh: str,
        patient_sex: str,
        patient_age: int,
        patient_antibody_screen: str,
        pregnancy_status: str,
        donor_rh: str,
        urgency: str = "常规"
    ) -> Optional[str]:
        """
        获取冲突描述

        Returns:
            冲突描述字符串，若无冲突则返回None
        """
        # 只针对女性患者
        if not self._is_female(patient_sex):
            return None

        # 只针对育龄期女性
        if not self._is_childbearing_age(patient_age):
            return None

        # 只针对Rh阴性患者
        if not self._is_rh_negative(patient_rh):
            return None

        conflicts = []

        # 抗体筛查已阳性
        if self._has_anti_d_antibody(patient_antibody_screen):
            if self._is_rh_positive(donor_rh):
                conflicts.append(
                    "受血者抗体筛查显示存在抗D抗体，Rh阳性供血者含D抗原，"
                    "输注后可能引发严重急性溶血反应，绝对禁止"
                )
                return "；".join(conflicts)

        # 有Rh阳性胎儿妊娠史
        if pregnancy_status == "有Rh阳性胎儿妊娠史":
            if self._is_rh_positive(donor_rh):
                if urgency == "常规":
                    conflicts.append(
                        f"育龄期Rh阴性女性曾孕育Rh阳性胎儿，体内可能存在抗D抗体。"
                        f"建议使用Rh阴性血液；Rh阳性血液禁止常规输注"
                    )
                else:
                    conflicts.append(
                        f"育龄期Rh阴性女性曾孕育Rh阳性胎儿，体内可能存在抗D抗体。"
                        f"紧急情况下如需输注Rh阳性血液，须签署知情同意书并密切监测"
                    )

        # 妊娠中
        if pregnancy_status == "妊娠中":
            if self._is_rh_positive(donor_rh):
                if urgency == "常规":
                    conflicts.append(
                        "受血者处于妊娠期，Rh阳性血液可能刺激产生抗D抗体，"
                        "影响当前妊娠及未来生育，建议使用Rh阴性血液"
                    )
                else:
                    conflicts.append(
                        "受血者处于妊娠期，紧急输注Rh阳性血液须权衡利弊，"
                        "并做好胎儿监护"
                    )

        # 有妊娠史但抗体筛查阴性
        if pregnancy_status == "有妊娠史":
            if self._is_rh_positive(donor_rh):
                if not self._has_anti_d_antibody(patient_antibody_screen):
                    conflicts.append(
                        "受血者为有妊娠史的育龄期Rh阴性女性，虽当前抗体筛查阴性，"
                        "但属于抗D抗体产生风险人群，建议优先使用Rh阴性血液"
                    )

        if conflicts:
            return "；".join(conflicts)
        return None

    def get_risk_level(
        self,
        patient_rh: str,
        patient_sex: str,
        patient_age: int,
        patient_antibody_screen: str,
        pregnancy_status: str,
        donor_rh: str,
        urgency: str = "常规"
    ) -> str:
        """
        获取风险等级

        Returns:
            风险等级字符串：无风险/低风险/中风险/高风险/禁止输注
        """
        # 不在风险范围内
        if not self._is_female(patient_sex):
            return "无风险"
        if not self._is_childbearing_age(patient_age):
            return "无风险"
        if not self._is_rh_negative(patient_rh):
            return "无风险"

        # 抗体筛查阳性 + Rh阳性供血者
        if self._has_anti_d_antibody(patient_antibody_screen):
            if self._is_rh_positive(donor_rh):
                return "禁止输注"

        # 有Rh阳性胎儿妊娠史 + Rh阳性供血者
        if pregnancy_status == "有Rh阳性胎儿妊娠史":
            if self._is_rh_positive(donor_rh):
                if urgency == "常规":
                    return "高风险"
                else:
                    return "中风险"

        # 妊娠中 + Rh阳性供血者
        if pregnancy_status == "妊娠中":
            if self._is_rh_positive(donor_rh):
                if urgency == "常规":
                    return "高风险"
                else:
                    return "中风险"

        # 有妊娠史 + Rh阳性供血者 + 抗体筛查阴性
        if pregnancy_status == "有妊娠史":
            if self._is_rh_positive(donor_rh):
                if not self._has_anti_d_antibody(patient_antibody_screen):
                    return "低风险"

        return "无风险"

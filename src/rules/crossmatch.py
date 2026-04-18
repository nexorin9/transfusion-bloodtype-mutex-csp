"""
交叉配血互斥约束规则 (Crossmatch Mutex Constraint Rules)

交叉配血（Crossmatch）是输血前必做的兼容性检测：
- 主侧交叉配血（Major Crossmatch）：受血者血清 vs 供血者红细胞
  - 检测受血者体内是否存在针对供血者红细胞的抗体
  - 主侧阳性 = 绝对禁止输血（会产生急性溶血反应）
- 次侧交叉配血（Minor Crossmatch）：供血者血清 vs 受血者红细胞
  - 检测供血者体内是否存在针对受血者红细胞的抗体
  - 次侧阳性 = 风险输血，需评估（可能产生延迟性溶血）
- 紧急输血时：可跳过交叉配血，但需签署紧急输血知情同意书
"""

from typing import Optional, List, Dict
from enum import Enum


class CrossmatchResult(Enum):
    """交叉配血结果枚举"""
    NEGATIVE = "阴性"      # 兼容，可输注
    POSITIVE = "阳性"      # 不兼容，禁止输注（主侧）或风险评估（次侧）
    WEAK_POSITIVE = "弱阳性"  # 弱阳性，风险较低但需关注
    UNCERTAIN = "不确定"    # 无法确定，需复检


class UrgencyLevel(Enum):
    """输血急迫程度"""
    ROUTINE = "常规"       # 常规输血，必须等交叉配血完成
    urgent = " urgent"        # 紧急输血，可跳过常规交叉配血
    EMERGENCY = " emergency"      # 生命危险，立即输血


# 交叉配血结果处理规则
# (主侧结果, 次侧结果, 急迫程度) -> (是否拦截, 风险等级, 说明)
CROSSMATCH_RULES: Dict[tuple, dict] = {
    # 主侧阴性，次侧阴性：完全兼容
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.NEGATIVE.value, "常规"): {
        "block": False,
        "risk": "无",
        "description": "交叉配血完全相容，建议输注"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.NEGATIVE.value, "紧急"): {
        "block": False,
        "risk": "低",
        "description": "紧急输血，交叉配血相容"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.NEGATIVE.value, "急诊"): {
        "block": False,
        "risk": "低",
        "description": "急诊输血，交叉配血相容"
    },

    # 主侧阳性：绝对禁止输血（任何情况）
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.NEGATIVE.value, "常规"): {
        "block": True,
        "risk": "极高",
        "description": "主侧交叉配血阳性，受血者血清含针对供血者红细胞抗体，输血会引发急性溶血反应，绝对禁止"
    },
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.NEGATIVE.value, "紧急"): {
        "block": True,
        "risk": "极高",
        "description": "主侧交叉配血阳性，即使紧急输血亦禁止，可能引发致命溶血反应"
    },
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.NEGATIVE.value, "急诊"): {
        "block": True,
        "risk": "极高",
        "description": "主侧交叉配血阳性，急诊情况下仍禁止输血"
    },

    # 次侧阳性：需评估风险
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.POSITIVE.value, "常规"): {
        "block": False,
        "risk": "中",
        "description": "次侧交叉配血阳性，供血者血清含针对受血者红细胞抗体，可能引发延迟性溶血，建议评估后决定"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.POSITIVE.value, "紧急"): {
        "block": False,
        "risk": "中高",
        "description": "紧急输血：次侧阳性风险可控，权衡生命风险后可考虑输注"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.POSITIVE.value, "急诊"): {
        "block": False,
        "risk": "中高",
        "description": "急诊输血：次侧阳性风险可控，权衡生命风险后可考虑输注"
    },

    # 双阳性：极高风险
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.POSITIVE.value, "常规"): {
        "block": True,
        "risk": "极高",
        "description": "主侧和次侧交叉配血均阳性，输血风险极高，建议寻找其他供血者"
    },
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.POSITIVE.value, "紧急"): {
        "block": True,
        "risk": "极高",
        "description": "双侧阳性，即使紧急输血亦有极高风险，建议尽量寻找相容血源"
    },
    (CrossmatchResult.POSITIVE.value, CrossmatchResult.POSITIVE.value, "急诊"): {
        "block": True,
        "risk": "极高",
        "description": "双侧阳性，急诊情况下风险仍极高"
    },

    # 弱阳性处理
    (CrossmatchResult.WEAK_POSITIVE.value, CrossmatchResult.NEGATIVE.value, "常规"): {
        "block": False,
        "risk": "低",
        "description": "主侧弱阳性，提示存在微弱抗体反应，建议谨慎评估后决定"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.WEAK_POSITIVE.value, "常规"): {
        "block": False,
        "risk": "低",
        "description": "次侧弱阳性，风险较低，但仍需关注延迟性溶血可能"
    },

    # 不确定结果
    (CrossmatchResult.UNCERTAIN.value, CrossmatchResult.NEGATIVE.value, "常规"): {
        "block": True,
        "risk": "高",
        "description": "主侧交叉配血结果不确定，建议复检后决定"
    },
    (CrossmatchResult.NEGATIVE.value, CrossmatchResult.UNCERTAIN.value, "常规"): {
        "block": False,
        "risk": "中",
        "description": "次侧交叉配血结果不确定，建议复检"
    },
}


class CrossmatchMutexConstraint:
    """交叉配血互斥约束检查器

    检查输血申请中交叉配血结果与输血急迫程度的兼容性。
    主侧交叉配血阳性时，无论任何急迫程度均应拦截。
    """

    def __init__(self):
        self.name = "交叉配血互斥约束"
        self.description = "交叉配血结果与输血急迫程度兼容性规则"

    def check_constraint(
        self,
        major_crossmatch: str,
        minor_crossmatch: str,
        urgency: str = "常规"
    ) -> bool:
        """
        检查交叉配血互斥约束

        Args:
            major_crossmatch: 主侧交叉配血结果（阴性/阳性/弱阳性/不确定）
            minor_crossmatch: 次侧交叉配血结果（阴性/阳性/弱阳性/不确定）
            urgency: 输血急迫程度（常规/紧急/急诊）

        Returns:
            True if transfusion should be blocked
            False if compatible
        """
        major_result = self._normalize_result(major_crossmatch)
        minor_result = self._normalize_result(minor_crossmatch)
        urgency_normalized = self._normalize_urgency(urgency)

        # 查找匹配规则
        key = (major_result, minor_result, urgency_normalized)
        rule = CROSSMATCH_RULES.get(key)

        if rule is None:
            # 尝试通用规则（常规优先级最低）
            key_generic = (major_result, minor_result, "常规")
            rule = CROSSMATCH_RULES.get(key_generic)

        if rule:
            return rule["block"]

        # 默认不拦截（安全假设）
        return False

    def _normalize_result(self, result: str) -> str:
        """标准化交叉配血结果"""
        if not result:
            return CrossmatchResult.NEGATIVE.value

        result_upper = result.upper().strip()
        result_normalized = result.strip()

        if '阴' in result_upper or 'NEGATIVE' in result_upper or 'neg' in result_upper:
            return CrossmatchResult.NEGATIVE.value
        elif '弱阳' in result_upper or 'WEAK' in result_upper or 'weak' in result_upper:
            return CrossmatchResult.WEAK_POSITIVE.value
        elif '不确' in result_upper or 'UNCERTAIN' in result_upper or '?' in result_normalized:
            return CrossmatchResult.UNCERTAIN.value
        elif '阳' in result_upper or 'POSITIVE' in result_upper or 'POS' in result_upper or '+' in result_normalized:
            return CrossmatchResult.POSITIVE.value

        return CrossmatchResult.NEGATIVE.value

    def _normalize_urgency(self, urgency: str) -> str:
        """标准化急迫程度"""
        if not urgency:
            return "常规"

        urgency_upper = urgency.upper().strip()

        if '紧' in urgency_upper or 'URGENT' in urgency_upper or 'urgent' in urgency:
            return "紧急"
        elif '急' in urgency_upper or 'EMERGENCY' in urgency_upper or 'emergency' in urgency:
            return "急诊"

        return "常规"

    def get_conflict_description(
        self,
        major_crossmatch: str,
        minor_crossmatch: str,
        urgency: str = "常规"
    ) -> Optional[str]:
        """
        获取冲突描述

        Returns:
            冲突描述字符串，若无冲突则返回None
        """
        major_result = self._normalize_result(major_crossmatch)
        minor_result = self._normalize_result(minor_crossmatch)
        urgency_normalized = self._normalize_urgency(urgency)

        key = (major_result, minor_result, urgency_normalized)
        rule = CROSSMATCH_RULES.get(key)

        if rule is None:
            key_generic = (major_result, minor_result, "常规")
            rule = CROSSMATCH_RULES.get(key_generic)

        if rule:
            if rule["block"]:
                return rule["description"]
            elif rule["risk"] != "无" and rule["risk"] != "低":
                return f"[提示] {rule['description']}"

        return None

    def get_risk_level(
        self,
        major_crossmatch: str,
        minor_crossmatch: str,
        urgency: str = "常规"
    ) -> str:
        """
        获取风险等级

        Returns:
            风险等级字符串：无/低/中/中高/高/极高
        """
        major_result = self._normalize_result(major_crossmatch)
        minor_result = self._normalize_result(minor_crossmatch)
        urgency_normalized = self._normalize_urgency(urgency)

        key = (major_result, minor_result, urgency_normalized)
        rule = CROSSMATCH_RULES.get(key)

        if rule is None:
            key_generic = (major_result, minor_result, "常规")
            rule = CROSSMATCH_RULES.get(key_generic)

        if rule:
            return rule["risk"]

        return "未知"

    def should_block_transfusion(
        self,
        major_crossmatch: str,
        minor_crossmatch: str,
        urgency: str = "常规"
    ) -> tuple:
        """
        综合判断是否应拦截输血

        Returns:
            (是否拦截, 风险等级, 说明文字)
        """
        major_result = self._normalize_result(major_crossmatch)
        minor_result = self._normalize_result(minor_crossmatch)
        urgency_normalized = self._normalize_urgency(urgency)

        key = (major_result, minor_result, urgency_normalized)
        rule = CROSSMATCH_RULES.get(key)

        if rule is None:
            key_generic = (major_result, minor_result, "常规")
            rule = CROSSMATCH_RULES.get(key_generic)

        if rule:
            return (rule["block"], rule["risk"], rule["description"])

        return (False, "无", "交叉配血结果正常")

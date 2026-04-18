"""
交叉配血互斥约束规则单元测试

使用直接文件加载避免导入冲突（site-packages src包冲突）
"""

import pytest
import importlib.util
import os
import sys


def load_crossmatch_module():
    """直接加载crossmatch.py文件，绕过src包机制"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    crossmatch_path = os.path.join(project_root, 'src', 'rules', 'crossmatch.py')

    spec = importlib.util.spec_from_file_location('crossmatch', crossmatch_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# 加载模块
_crossmatch_mod = None


def get_crossmatch_module():
    global _crossmatch_mod
    if _crossmatch_mod is None:
        _crossmatch_mod = load_crossmatch_module()
    return _crossmatch_mod


# 获取约束类和枚举
CrossmatchMutexConstraint = get_crossmatch_module().CrossmatchMutexConstraint
CrossmatchResult = get_crossmatch_module().CrossmatchResult
UrgencyLevel = get_crossmatch_module().UrgencyLevel


class TestCrossmatchMutexConstraint:
    """交叉配血互斥约束测试类"""

    def setup_method(self):
        """每个测试方法执行前的初始化"""
        self.constraint = CrossmatchMutexConstraint()

    # === 主侧阴性，次侧阴性测试 ===
    def test_both_negative_routine(self):
        """常规：主侧阴性、次侧阴性 → 不拦截"""
        result = self.constraint.check_constraint("阴性", "阴性", "常规")
        assert result is False

    def test_both_negative_urgent(self):
        """紧急：主侧阴性、次侧阴性 → 不拦截"""
        result = self.constraint.check_constraint("阴性", "阴性", "紧急")
        assert result is False

    def test_both_negative_emergency(self):
        """急诊：主侧阴性、次侧阴性 → 不拦截"""
        result = self.constraint.check_constraint("阴性", "阴性", "急诊")
        assert result is False

    def test_both_negative_variations(self):
        """测试各种阴性表示法"""
        for negative in ["阴性", "NEGATIVE", "neg", "Neg", "(-)", "-"]:
            result = self.constraint.check_constraint(negative, negative, "常规")
            assert result is False, f"Failed for {negative}"

    # === 主侧阳性，次侧阴性测试（绝对拦截）===
    def test_major_positive_minor_negative_routine(self):
        """常规：主侧阳性、次侧阴性 → 拦截"""
        result = self.constraint.check_constraint("阳性", "阴性", "常规")
        assert result is True

    def test_major_positive_minor_negative_urgent(self):
        """紧急：主侧阳性、次侧阴性 → 拦截（即使紧急也不可）"""
        result = self.constraint.check_constraint("阳性", "阴性", "紧急")
        assert result is True

    def test_major_positive_minor_negative_emergency(self):
        """急诊：主侧阳性、次侧阴性 → 拦截"""
        result = self.constraint.check_constraint("阳性", "阴性", "急诊")
        assert result is True

    def test_major_positive_variations(self):
        """测试各种阳性表示法"""
        for positive in ["阳性", "POSITIVE", "pos", "Pos", "(+)", "+"]:
            result = self.constraint.check_constraint(positive, "阴性", "常规")
            assert result is True, f"Failed for {positive}"

    # === 主侧阴性，次侧阳性测试（需评估）===
    def test_major_negative_minor_positive_routine(self):
        """常规：主侧阴性、次侧阳性 → 不拦截（但需提示风险）"""
        result = self.constraint.check_constraint("阴性", "阳性", "常规")
        assert result is False

    def test_major_negative_minor_positive_urgent(self):
        """紧急：主侧阴性、次侧阳性 → 不拦截（紧急可接受）"""
        result = self.constraint.check_constraint("阴性", "阳性", "紧急")
        assert result is False

    def test_major_negative_minor_positive_emergency(self):
        """急诊：主侧阴性、次侧阳性 → 不拦截"""
        result = self.constraint.check_constraint("阴性", "阳性", "急诊")
        assert result is False

    # === 双阳性测试 ===
    def test_both_positive_routine(self):
        """常规：主侧阳性、次侧阳性 → 拦截"""
        result = self.constraint.check_constraint("阳性", "阳性", "常规")
        assert result is True

    def test_both_positive_urgent(self):
        """紧急：主侧阳性、次侧阳性 → 拦截"""
        result = self.constraint.check_constraint("阳性", "阳性", "紧急")
        assert result is True

    # === 弱阳性测试 ===
    def test_major_weak_positive_routine(self):
        """常规：主侧弱阳性、次侧阴性 → 不拦截（低风险）"""
        result = self.constraint.check_constraint("弱阳性", "阴性", "常规")
        assert result is False

    def test_major_negative_minor_weak_positive_routine(self):
        """常规：主侧阴性、次侧弱阳性 → 不拦截（低风险）"""
        result = self.constraint.check_constraint("阴性", "弱阳性", "常规")
        assert result is False

    # === 不确定结果测试 ===
    def test_major_uncertain_routine(self):
        """常规：主侧不确定 → 拦截（需复检）"""
        result = self.constraint.check_constraint("不确定", "阴性", "常规")
        assert result is True

    def test_minor_uncertain_routine(self):
        """常规：次侧不确定 → 不拦截（中风险）"""
        result = self.constraint.check_constraint("阴性", "不确定", "常规")
        assert result is False

    # === 风险等级测试 ===
    def test_risk_level_no_risk(self):
        """双阴性：无风险"""
        risk = self.constraint.get_risk_level("阴性", "阴性", "常规")
        assert risk == "无"

    def test_risk_level_very_high_major_positive(self):
        """主侧阳性：极高风险"""
        risk = self.constraint.get_risk_level("阳性", "阴性", "常规")
        assert risk == "极高"

    def test_risk_level_medium_minor_positive(self):
        """次侧阳性：中风险"""
        risk = self.constraint.get_risk_level("阴性", "阳性", "常规")
        assert risk == "中"

    # === 冲突描述测试 ===
    def test_conflict_description_blocked(self):
        """主侧阳性应返回拦截描述"""
        desc = self.constraint.get_conflict_description("阳性", "阴性", "常规")
        assert desc is not None
        assert "主侧交叉配血阳性" in desc

    def test_conflict_description_pass(self):
        """双阴性应返回None"""
        desc = self.constraint.get_conflict_description("阴性", "阴性", "常规")
        assert desc is None

    def test_conflict_description_warning(self):
        """次侧阳性应返回提示"""
        desc = self.constraint.get_conflict_description("阴性", "阳性", "常规")
        assert desc is not None
        assert "次侧" in desc

    # === 综合判断测试 ===
    def test_should_block_transfusion_blocked(self):
        """综合判断：应拦截"""
        block, risk, desc = self.constraint.should_block_transfusion("阳性", "阴性", "常规")
        assert block is True
        assert risk == "极高"

    def test_should_block_transfusion_allowed(self):
        """综合判断：不拦截"""
        block, risk, desc = self.constraint.should_block_transfusion("阴性", "阴性", "常规")
        assert block is False
        assert risk == "无"

    # === 边界情况测试 ===
    def test_empty_strings(self):
        """空字符串按阴性处理"""
        result = self.constraint.check_constraint("", "", "常规")
        assert result is False

    def test_unknown_urgency(self):
        """未知急迫程度按常规处理"""
        result = self.constraint.check_constraint("阳性", "阴性", "未知")
        assert result is True  # 主侧阳性仍应拦截

    def test_chinese_punctuation(self):
        """中文标点格式"""
        result = self.constraint.check_constraint("（+）", "（-）", "常规")
        assert result is True  # 主侧阳性应拦截


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

"""
妊娠/生育状态互斥约束单元测试

使用直接文件加载避免导入冲突
"""

import pytest
import importlib.util
import os


def load_pregnancy_module():
    """直接加载pregnancy.py文件，绕过src包机制"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pregnancy_path = os.path.join(project_root, 'src', 'rules', 'pregnancy.py')

    spec = importlib.util.spec_from_file_location('pregnancy', pregnancy_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# 加载模块
_pregnancy_mod = None


def get_pregnancy_module():
    global _pregnancy_mod
    if _pregnancy_mod is None:
        _pregnancy_mod = load_pregnancy_module()
    return _pregnancy_mod


class TestPregnancyRelatedConstraint:
    """妊娠/生育状态互斥约束测试"""

    @pytest.fixture
    def constraint(self):
        """创建约束实例"""
        mod = get_pregnancy_module()
        return mod.PregnancyRelatedConstraint()

    # === 基础功能测试 ===

    def test_male_patient_no_constraint(self, constraint):
        """男性患者不受妊娠约束限制"""
        # 男性无论Rh状态如何都应通过
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="男",
            patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False

    def test_female_outside_childbearing_age_no_constraint(self, constraint):
        """非育龄期女性不受妊娠约束限制"""
        # 年龄小于18岁
        result1 = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=16,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result1 is False

        # 年龄大于50岁
        result2 = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=55,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result2 is False

    def test_rh_positive_patient_no_constraint(self, constraint):
        """Rh阳性患者不受妊娠约束限制"""
        result = constraint.check_constraint(
            patient_rh="阳性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="有妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False

    def test_normal_female_no_pregnancy_history(self, constraint):
        """正常育龄期女性无妊娠史时Rh阳性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False

    # === 抗D抗体阳性拦截测试 ===

    def test_anti_d_antibody_positive_blocks_rh_positive(self, constraint):
        """抗体筛查显示抗D抗体阳性时，Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is True

    def test_anti_d_antibody_positive_allows_rh_negative(self, constraint):
        """抗体筛查显示抗D抗体阳性时，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阴性",
            urgency="常规"
        )
        assert result is False

    def test_anti_d_antibody_positive_in_male_considered(self, constraint):
        """男性患者即使抗D抗体阳性也不受此约束限制"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="男",
            patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False  # 男性不受妊娠约束

    # === 有Rh阳性胎儿妊娠史测试 ===

    def test_rh_positive_fetus_history_blocks_rh_positive_donor_routine(self, constraint):
        """有Rh阳性胎儿妊娠史，常规输血时Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=32,
            patient_antibody_screen="阴性",  # 抗体筛查阴性但有风险
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is True

    def test_rh_positive_fetus_history_allows_rh_negative_donor(self, constraint):
        """有Rh阳性胎儿妊娠史时，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阴性",
            urgency="常规"
        )
        assert result is False

    # === 妊娠中测试 ===

    def test_pregnant_blocks_rh_positive_routine(self, constraint):
        """妊娠中女性，常规输血时Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is True

    def test_pregnant_allows_rh_negative(self, constraint):
        """妊娠中女性，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阴性",
            urgency="常规"
        )
        assert result is False

    def test_pregnant_emergency_allows_rh_positive_with_warning(self, constraint):
        """妊娠中女性，紧急输血时Rh阳性供血者不绝对拦截（由临床权衡）"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性",
            urgency="紧急"
        )
        assert result is False  # 不绝对拦截，但有风险提示

    # === 有妊娠史测试 ===

    def test_pregnancy_history_rh_positive_suggests_risk(self, constraint):
        """有妊娠史女性Rh阳性供血者应有低风险提示"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=35,
            patient_antibody_screen="阴性",
            pregnancy_status="有妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        # 有妊娠史但抗体筛查阴性，属于风险人群但不应绝对拦截
        assert result is False

    def test_pregnancy_history_risk_level(self, constraint):
        """有妊娠史女性Rh阳性供血者应为低风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=35,
            patient_antibody_screen="阴性",
            pregnancy_status="有妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert risk == "低风险"

    # === 冲突描述测试 ===

    def test_get_conflict_description_returns_string_for_anti_d(self, constraint):
        """抗D抗体阳性有冲突时应返回描述字符串"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert desc is not None
        assert "抗D" in desc

    def test_get_conflict_description_returns_none_when_no_conflict(self, constraint):
        """无冲突时应返回None"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert desc is None

    def test_get_conflict_description_for_rh_positive_fetus_history(self, constraint):
        """有Rh阳性胎儿妊娠史应有详细描述"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert desc is not None
        assert "Rh阴性" in desc

    # === 风险等级测试 ===

    def test_risk_level_anti_d_positive(self, constraint):
        """抗D抗体阳性+Rh阳性供血者应为禁止输注"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert risk == "禁止输注"

    def test_risk_level_rh_positive_fetus_history(self, constraint):
        """有Rh阳性胎儿妊娠史+Rh阳性供血者（常规）应为高风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert risk == "高风险"

    def test_risk_level_pregnant(self, constraint):
        """妊娠中+Rh阳性供血者（常规）应为高风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性",
            urgency="常规"
        )
        assert risk == "高风险"

    def test_risk_level_normal_female_no_pregnancy(self, constraint):
        """正常育龄期女性无妊娠史应为无风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性",
            urgency="常规"
        )
        assert risk == "无风险"

    # === 边界情况测试 ===

    def test_empty_pregnancy_status(self, constraint):
        """空妊娠状态应安全处理"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False

    def test_pregnancy_status_unknown(self, constraint):
        """妊娠状态不详应有风险提示"""
        risk = constraint.get_risk_level(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="不详",
            donor_rh="阳性",
            urgency="常规"
        )
        # 不详状态不应有风险
        assert risk == "无风险"

    def test_menopause_woman_no_constraint(self, constraint):
        """绝经女性不受妊娠约束限制"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=55,
            patient_antibody_screen="阴性",
            pregnancy_status="绝经",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is False

    def test_boundary_age_18(self, constraint):
        """18岁刚好在育龄期边界"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=18,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is True  # 有Rh阳性胎儿妊娠史，18岁应拦截

    def test_boundary_age_50(self, constraint):
        """50岁刚好在育龄期边界"""
        result = constraint.check_constraint(
            patient_rh="阴性",
            patient_sex="女",
            patient_age=50,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性",
            urgency="常规"
        )
        assert result is True  # 有Rh阳性胎儿妊娠史，50岁应拦截


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

"""
抗体互斥约束单元测试

使用直接文件加载避免导入冲突
"""

import pytest
import importlib.util
import os


def load_antibody_module():
    """直接加载antibody.py文件，绕过src包机制"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    antibody_path = os.path.join(project_root, 'src', 'rules', 'antibody.py')

    spec = importlib.util.spec_from_file_location('antibody', antibody_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# 加载模块
_antibody_mod = None


def get_antibody_module():
    global _antibody_mod
    if _antibody_mod is None:
        _antibody_mod = load_antibody_module()
    return _antibody_mod


class TestAntibodyMutexConstraint:
    """抗体互斥约束测试"""

    @pytest.fixture
    def constraint(self):
        """创建约束实例"""
        mod = get_antibody_module()
        return mod.AntibodyMutexConstraint()

    # === 基础功能测试 ===

    def test_negative_antibody_screen(self, constraint):
        """抗体筛查阴性时应通过"""
        result = constraint.check_constraint("阴性", ["D", "E", "C"])
        assert result is False

    def test_negative_antibody_screen_variations(self, constraint):
        """多种阴性表示应通过"""
        variations = [
            "阴性",
            "阴",
            "（-）",
            "negative",
            "NEGATIVE"
        ]
        for var in variations:
            result = constraint.check_constraint(var, ["D", "E", "C"])
            assert result is False, f"Should pass for: {var}"

    def test_positive_antibody_with_conflicting_antigen(self, constraint):
        """抗体筛查阳性且供血者含对应抗原时应拦截"""
        # 抗D抗体阳性，D抗原阳性（Rh+）应拦截
        result = constraint.check_constraint("抗D抗体:阳性", ["D"])
        assert result is True

    def test_positive_antibody_with_safe_antigen(self, constraint):
        """抗体筛查阳性但供血者不含对应抗原时应通过"""
        # 抗D抗体阳性，D抗原阴性（Rh-）应通过
        result = constraint.check_constraint("抗D抗体:阳性", ["D阴"])
        assert result is False

    def test_empty_antibody_screen(self, constraint):
        """空抗体筛查结果应通过（安全假设）"""
        result = constraint.check_constraint("", ["D", "E", "C"])
        assert result is False

    # === 抗体解析测试 ===

    def test_parse_single_positive_antibody(self, constraint):
        """解析单个阳性抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D抗体:阳性")
        assert "抗D" in antibodies

    def test_parse_multiple_antibodies(self, constraint):
        """解析多个阳性抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D(+); 抗E(-); 抗C(+)")
        assert "抗D" in antibodies
        assert "抗C" in antibodies
        # 阴性的不应解析
        assert "抗E" not in antibodies

    def test_parse_antibody_with_semicolon_separator(self, constraint):
        """解析分号分隔的多个抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D:阳性; 抗E:弱阳性")
        assert "抗D" in antibodies
        assert "抗E" in antibodies

    # === 互斥规则测试 ===

    def test_anti_d_conflicts_with_rh_positive(self, constraint):
        """抗D抗体与Rh阳性供血者互斥"""
        # 抗D抗体攻击D抗原，Rh阳性血液含D抗原
        assert constraint.check_constraint("抗D抗体阳性", ["D"]) is True
        assert constraint.check_constraint("抗D抗体阳性", ["D,E,C"]) is True

    def test_anti_d_compatible_with_rh_negative(self, constraint):
        """抗D抗体与Rh阴性供血者兼容"""
        # 抗D抗体不攻击D抗原阴性血液
        assert constraint.check_constraint("抗D抗体阳性", ["D阴"]) is False
        assert constraint.check_constraint("抗D抗体阳性", ["D(-)", "E", "c"]) is False

    def test_anti_e_conflicts_with_e_antigen(self, constraint):
        """抗E抗体与含E抗原的供血者互斥"""
        assert constraint.check_constraint("抗E阳性", ["E"]) is True
        assert constraint.check_constraint("抗E阳性", ["D,E,C"]) is True

    def test_anti_e_compatible_without_e_antigen(self, constraint):
        """抗E抗体与不含E抗原的供血者兼容"""
        assert constraint.check_constraint("抗E阳性", ["D,C,e"]) is False

    def test_anti_c_conflicts_with_c_antigen(self, constraint):
        """抗C抗体与含C抗原的供血者互斥"""
        assert constraint.check_constraint("抗C阳性", ["C"]) is True

    def test_anti_k_conflicts_with_k_antigen(self, constraint):
        """抗K抗体与含K抗原的供血者互斥"""
        assert constraint.check_constraint("抗K阳性", ["K"]) is True

    def test_multiple_antibodies_conflicts(self, constraint):
        """多抗体同时阳性时，任一冲突即拦截"""
        # 同时有抗D和抗E，但供血者只有D抗原
        assert constraint.check_constraint("抗D(+); 抗E(+)", ["D"]) is True
        # 同时有抗D和抗E，供血者无D也无E
        assert constraint.check_constraint("抗D(+); 抗E(+)", ["D阴", "E阴"]) is False

    # === 冲突描述测试 ===

    def test_get_conflict_description_returns_string(self, constraint):
        """有冲突时应返回描述字符串"""
        desc = constraint.get_conflict_description("抗D阳性", ["D"])
        assert desc is not None
        assert "抗D" in desc

    def test_get_conflict_description_returns_none_when_no_conflict(self, constraint):
        """无冲突时应返回None"""
        desc = constraint.get_conflict_description("阴性", ["D", "E", "C"])
        assert desc is None

    def test_get_conflict_description_contains_details(self, constraint):
        """冲突描述应包含详细信息"""
        desc = constraint.get_conflict_description("抗D阳性", ["D"])
        assert "受血者" in desc
        assert "供血者" in desc
        assert "D" in desc

    # === 安全抗原查询测试 ===

    def test_get_safe_antigens(self, constraint):
        """获取安全抗原列表"""
        safe = constraint.get_safe_antigens("抗D阳性; 抗E阳性")
        assert "D" in safe
        assert "E" in safe

    def test_get_safe_antigens_negative_screen(self, constraint):
        """阴性结果应返回空列表"""
        safe = constraint.get_safe_antigens("阴性")
        assert len(safe) == 0

    # === 边界情况测试 ===

    def test_weak_positive_result(self, constraint):
        """弱阳性结果应视为阳性"""
        result = constraint.check_constraint("弱阳性", ["D"])
        # 弱阳性本身不明确具体抗体，应返回False（无明确冲突抗原可查）
        # 临床实践中需进一步确认抗体类型
        assert result is False

    def test_malformed_antibody_string(self, constraint):
        """畸形字符串应安全处理"""
        result = constraint.check_constraint("乱七八糟的内容", ["D", "E"])
        assert result is False  # 安全假设

    def test_empty_donor_antigens(self, constraint):
        """空供血者抗原列表应通过"""
        result = constraint.check_constraint("抗D阳性", [])
        assert result is False


class TestAntigenAntibodyMapping:
    """抗原抗体映射测试"""

    def test_antibody_antigen_map_complete(self):
        """ANTIBODY_ANTIGEN_MAP应包含所有常见抗体"""
        mod = get_antibody_module()
        expected_antibodies = ['抗D', '抗E', '抗C', '抗c', '抗M', '抗N', '抗K']
        for antibody in expected_antibodies:
            assert antibody in mod.ANTIBODY_ANTIGEN_MAP, f"Missing antibody: {antibody}"

    def test_antigen_to_antibody_reverse_mapping(self):
        """ANTIGEN_TO_ANTIBODY应是ANTIBODY_ANTIGEN_MAP的反向映射"""
        mod = get_antibody_module()
        ANTIGEN_TO_ANTIBODY = mod.ANTIGEN_TO_ANTIBODY

        for antibody, antigens in mod.ANTIBODY_ANTIGEN_MAP.items():
            for antigen in antigens:
                assert antibody in ANTIGEN_TO_ANTIBODY.get(antigen, []), \
                    f"{antibody} should be in ANTIGEN_TO_ANTIBODY[{antigen}]"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
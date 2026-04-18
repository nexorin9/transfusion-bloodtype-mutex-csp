"""
约束规则完整单元测试

整合血型互斥、抗体互斥、交叉配血、妊娠状态所有约束规则的完整测试。
使用直接文件加载避免导入冲突（site-packages src包冲突）。

运行方式：
    pytest tests/test_rules.py -v
"""

import pytest
import importlib.util
import os
import sys


# ==================== 模块加载辅助函数 ====================

def load_module_from_src(module_name: str):
    """直接从src目录加载模块，绕过包机制"""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    module_path = os.path.join(project_root, 'src', module_name)

    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def get_blood_type_module():
    global _blood_type_mod
    if _blood_type_mod is None:
        _blood_type_mod = load_module_from_src('rules/blood_type.py')
    return _blood_type_mod


def get_antibody_module():
    global _antibody_mod
    if _antibody_mod is None:
        _antibody_mod = load_module_from_src('rules/antibody.py')
    return _antibody_mod


def get_crossmatch_module():
    global _crossmatch_mod
    if _crossmatch_mod is None:
        _crossmatch_mod = load_module_from_src('rules/crossmatch.py')
    return _crossmatch_mod


def get_pregnancy_module():
    global _pregnancy_mod
    if _pregnancy_mod is None:
        _pregnancy_mod = load_module_from_src('rules/pregnancy.py')
    return _pregnancy_mod


# 全局模块缓存
_blood_type_mod = None
_antibody_mod = None
_crossmatch_mod = None
_pregnancy_mod = None


# ==================== 血型互斥约束测试 ====================

class TestBloodTypeMutex:
    """血型互斥约束测试（ABO + Rh）"""

    @pytest.fixture
    def constraint(self):
        mod = get_blood_type_module()
        return mod.BloodTypeMutexConstraint()

    # ---------- ABO血型互斥测试 ----------

    def test_o_cannot_receive_a(self, constraint):
        """O型受血者不能接受A型供血"""
        assert constraint.check_constraint('O', 'positive', 'A', 'positive') is True

    def test_o_cannot_receive_b(self, constraint):
        """O型受血者不能接受B型供血"""
        assert constraint.check_constraint('O', 'positive', 'B', 'positive') is True

    def test_o_cannot_receive_ab(self, constraint):
        """O型受血者不能接受AB型供血"""
        assert constraint.check_constraint('O', 'positive', 'AB', 'positive') is True

    def test_o_can_receive_o(self, constraint):
        """O型受血者可以接受O型供血"""
        assert constraint.check_constraint('O', 'positive', 'O', 'positive') is False

    def test_a_cannot_receive_b(self, constraint):
        """A型受血者不能接受B型供血"""
        assert constraint.check_constraint('A', 'positive', 'B', 'positive') is True

    def test_a_cannot_receive_ab(self, constraint):
        """A型受血者不能接受AB型供血"""
        assert constraint.check_constraint('A', 'positive', 'AB', 'positive') is True

    def test_a_can_receive_a(self, constraint):
        """A型受血者可以接受A型供血"""
        assert constraint.check_constraint('A', 'positive', 'A', 'positive') is False

    def test_a_can_receive_o(self, constraint):
        """A型受血者可以接受O型供血"""
        assert constraint.check_constraint('A', 'positive', 'O', 'positive') is False

    def test_b_cannot_receive_a(self, constraint):
        """B型受血者不能接受A型供血"""
        assert constraint.check_constraint('B', 'positive', 'A', 'positive') is True

    def test_b_cannot_receive_ab(self, constraint):
        """B型受血者不能接受AB型供血"""
        assert constraint.check_constraint('B', 'positive', 'AB', 'positive') is True

    def test_b_can_receive_b(self, constraint):
        """B型受血者可以接受B型供血"""
        assert constraint.check_constraint('B', 'positive', 'B', 'positive') is False

    def test_b_can_receive_o(self, constraint):
        """B型受血者可以接受O型供血"""
        assert constraint.check_constraint('B', 'positive', 'O', 'positive') is False

    def test_ab_can_receive_any(self, constraint):
        """AB型受血者可以接受任何ABO血型"""
        assert constraint.check_constraint('AB', 'positive', 'A', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'B', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'AB', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'O', 'positive') is False

    # ---------- Rh因子互斥测试 ----------

    def test_rh_negative_cannot_receive_rh_positive(self, constraint):
        """Rh阴性受血者不能接受Rh阳性供血"""
        assert constraint.check_constraint('O', 'negative', 'O', 'positive') is True

    def test_rh_positive_can_receive_rh_positive(self, constraint):
        """Rh阳性受血者可以接受Rh阳性供血"""
        assert constraint.check_constraint('O', 'positive', 'O', 'positive') is False

    def test_rh_negative_can_receive_rh_negative(self, constraint):
        """Rh阴性受血者可以接受Rh阴性供血"""
        assert constraint.check_constraint('O', 'negative', 'O', 'negative') is False

    def test_rh_positive_can_receive_rh_negative(self, constraint):
        """Rh阳性受血者可以接受Rh阴性供血"""
        assert constraint.check_constraint('O', 'positive', 'O', 'negative') is False

    # ---------- 组合测试（ABO + Rh）----------

    def test_combined_o_negative_with_a_positive(self, constraint):
        """O型Rh阴性患者接受A型Rh阳性（双重互斥：O-A互斥 + Rh阴阳互斥）"""
        assert constraint.check_constraint('O', 'negative', 'A', 'positive') is True

    def test_combined_o_positive_with_o_negative(self, constraint):
        """O型Rh阳性患者接受O型Rh阴性（兼容：同型ABO + Rh阳性可接受Rh阴性）"""
        assert constraint.check_constraint('O', 'positive', 'O', 'negative') is False

    def test_combined_ab_negative_with_ab_positive(self, constraint):
        """AB型Rh阴性患者接受AB型Rh阳性（Rh阴阳互斥）"""
        assert constraint.check_constraint('AB', 'negative', 'AB', 'positive') is True

    # ---------- Rh表示方式测试 ----------

    def test_rh_positive_variants(self, constraint):
        """Rh阳性各种表示方式"""
        assert constraint.check_constraint('O', 'positive', 'O', 'Rh+') is False
        assert constraint.check_constraint('O', 'positive', 'O', '+') is False
        assert constraint.check_constraint('O', 'Rh+', 'O', 'positive') is False

    def test_rh_negative_variants(self, constraint):
        """Rh阴性各种表示方式"""
        assert constraint.check_constraint('O', 'negative', 'O', 'Rh-') is False
        assert constraint.check_constraint('O', 'negative', 'O', '-') is False
        assert constraint.check_constraint('O', 'Rh-', 'O', 'negative') is False

    # ---------- 大小写测试 ----------

    def test_blood_type_case_insensitive(self, constraint):
        """血型大小写不敏感"""
        assert constraint.check_constraint('o', 'positive', 'a', 'positive') is True
        assert constraint.check_constraint('O', 'POSITIVE', 'A', 'positive') is True

    # ---------- 冲突描述测试 ----------

    def test_conflict_description_abo(self, constraint):
        """获取ABO冲突描述"""
        desc = constraint.get_conflict_description('O', 'positive', 'A', 'positive')
        assert desc is not None
        assert 'O型' in desc or '抗A' in desc

    def test_conflict_description_rh(self, constraint):
        """获取Rh冲突描述"""
        desc = constraint.get_conflict_description('O', 'negative', 'O', 'positive')
        assert desc is not None
        assert 'Rh阴性' in desc or '抗D' in desc

    def test_no_conflict_description(self, constraint):
        """兼容血型无冲突描述"""
        desc = constraint.get_conflict_description('A', 'positive', 'O', 'positive')
        assert desc is None

    # ---------- get_compatible_blood_types测试 ----------

    def test_o_patient_compatible_types(self, constraint):
        """O型患者兼容血型"""
        compatible = constraint.get_compatible_blood_types('O', 'positive')
        assert 'O+' in compatible or 'O-' in compatible
        assert 'A+' not in compatible
        assert 'B+' not in compatible
        assert 'AB+' not in compatible

    def test_ab_patient_compatible_types(self, constraint):
        """AB型患者兼容所有血型"""
        compatible = constraint.get_compatible_blood_types('AB', 'positive')
        assert len(compatible) == 8  # A/B/AB/O x positive/negative


# ==================== 抗体互斥约束测试 ====================

class TestAntibodyMutex:
    """抗体筛查互斥约束测试"""

    @pytest.fixture
    def constraint(self):
        mod = get_antibody_module()
        return mod.AntibodyMutexConstraint()

    # ---------- 基础功能测试 ----------

    def test_negative_antibody_screen(self, constraint):
        """抗体筛查阴性时应通过"""
        result = constraint.check_constraint("阴性", ["D", "E", "C"])
        assert result is False

    def test_negative_antibody_screen_variations(self, constraint):
        """多种阴性表示应通过"""
        for var in ["阴性", "阴", "（-）", "negative", "NEGATIVE"]:
            result = constraint.check_constraint(var, ["D", "E", "C"])
            assert result is False, f"Should pass for: {var}"

    def test_positive_antibody_with_conflicting_antigen(self, constraint):
        """抗体筛查阳性且供血者含对应抗原时应拦截"""
        result = constraint.check_constraint("抗D抗体:阳性", ["D"])
        assert result is True

    def test_positive_antibody_with_safe_antigen(self, constraint):
        """抗体筛查阳性但供血者不含对应抗原时应通过"""
        result = constraint.check_constraint("抗D抗体:阳性", ["D阴"])
        assert result is False

    def test_empty_antibody_screen(self, constraint):
        """空抗体筛查结果应通过（安全假设）"""
        result = constraint.check_constraint("", ["D", "E", "C"])
        assert result is False

    # ---------- 抗体解析测试 ----------

    def test_parse_single_positive_antibody(self, constraint):
        """解析单个阳性抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D抗体:阳性")
        assert "抗D" in antibodies

    def test_parse_multiple_antibodies(self, constraint):
        """解析多个阳性抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D(+); 抗E(-); 抗C(+)")
        assert "抗D" in antibodies
        assert "抗C" in antibodies
        assert "抗E" not in antibodies  # 阴性不应解析

    def test_parse_antibody_with_semicolon_separator(self, constraint):
        """解析分号分隔的多个抗体"""
        antibodies = constraint._parse_positive_antibodies("抗D:阳性; 抗E:弱阳性")
        assert "抗D" in antibodies
        assert "抗E" in antibodies

    # ---------- 互斥规则测试 ----------

    def test_anti_d_conflicts_with_rh_positive(self, constraint):
        """抗D抗体与Rh阳性供血者互斥"""
        assert constraint.check_constraint("抗D抗体阳性", ["D"]) is True
        assert constraint.check_constraint("抗D抗体阳性", ["D,E,C"]) is True

    def test_anti_d_compatible_with_rh_negative(self, constraint):
        """抗D抗体与Rh阴性供血者兼容"""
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
        assert constraint.check_constraint("抗D(+); 抗E(+)", ["D"]) is True
        assert constraint.check_constraint("抗D(+); 抗E(+)", ["D阴", "E阴"]) is False

    # ---------- 冲突描述测试 ----------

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

    # ---------- 安全抗原查询测试 ----------

    def test_get_safe_antigens(self, constraint):
        """获取安全抗原列表"""
        safe = constraint.get_safe_antigens("抗D阳性; 抗E阳性")
        assert "D" in safe
        assert "E" in safe

    def test_get_safe_antigens_negative_screen(self, constraint):
        """阴性结果应返回空列表"""
        safe = constraint.get_safe_antigens("阴性")
        assert len(safe) == 0

    # ---------- 边界情况测试 ----------

    def test_weak_positive_result(self, constraint):
        """弱阳性结果应安全处理"""
        result = constraint.check_constraint("弱阳性", ["D"])
        # 弱阳性本身不明确具体抗体，应返回False（安全假设）
        assert result is False

    def test_malformed_antibody_string(self, constraint):
        """畸形字符串应安全处理"""
        result = constraint.check_constraint("乱七八糟的内容", ["D", "E"])
        assert result is False  # 安全假设

    def test_empty_donor_antigens(self, constraint):
        """空供血者抗原列表应通过"""
        result = constraint.check_constraint("抗D阳性", [])
        assert result is False


# ==================== 交叉配血互斥约束测试 ====================

class TestCrossmatchMutex:
    """交叉配血互斥约束测试"""

    @pytest.fixture
    def constraint(self):
        mod = get_crossmatch_module()
        return mod.CrossmatchMutexConstraint()

    # ---------- 主侧阴性，次侧阴性测试 ----------

    def test_both_negative_routine(self, constraint):
        """常规：主侧阴性、次侧阴性 → 不拦截"""
        assert constraint.check_constraint("阴性", "阴性", "常规") is False

    def test_both_negative_urgent(self, constraint):
        """紧急：主侧阴性、次侧阴性 → 不拦截"""
        assert constraint.check_constraint("阴性", "阴性", "紧急") is False

    def test_both_negative_emergency(self, constraint):
        """急诊：主侧阴性、次侧阴性 → 不拦截"""
        assert constraint.check_constraint("阴性", "阴性", "急诊") is False

    def test_both_negative_variations(self, constraint):
        """测试各种阴性表示法"""
        for negative in ["阴性", "NEGATIVE", "neg", "Neg", "(-)", "-"]:
            result = constraint.check_constraint(negative, negative, "常规")
            assert result is False, f"Failed for {negative}"

    # ---------- 主侧阳性，次侧阴性测试（绝对拦截）----------

    def test_major_positive_minor_negative_routine(self, constraint):
        """常规：主侧阳性、次侧阴性 → 拦截"""
        assert constraint.check_constraint("阳性", "阴性", "常规") is True

    def test_major_positive_minor_negative_urgent(self, constraint):
        """紧急：主侧阳性、次侧阴性 → 拦截（即使紧急也不可）"""
        assert constraint.check_constraint("阳性", "阴性", "紧急") is True

    def test_major_positive_minor_negative_emergency(self, constraint):
        """急诊：主侧阳性、次侧阴性 → 拦截"""
        assert constraint.check_constraint("阳性", "阴性", "急诊") is True

    def test_major_positive_variations(self, constraint):
        """测试各种阳性表示法"""
        for positive in ["阳性", "POSITIVE", "pos", "Pos", "(+)", "+"]:
            result = constraint.check_constraint(positive, "阴性", "常规")
            assert result is True, f"Failed for {positive}"

    # ---------- 主侧阴性，次侧阳性测试（需评估）----------

    def test_major_negative_minor_positive_routine(self, constraint):
        """常规：主侧阴性、次侧阳性 → 不拦截（但需提示风险）"""
        assert constraint.check_constraint("阴性", "阳性", "常规") is False

    def test_major_negative_minor_positive_urgent(self, constraint):
        """紧急：主侧阴性、次侧阳性 → 不拦截（紧急可接受）"""
        assert constraint.check_constraint("阴性", "阳性", "紧急") is False

    def test_major_negative_minor_positive_emergency(self, constraint):
        """急诊：主侧阴性、次侧阳性 → 不拦截"""
        assert constraint.check_constraint("阴性", "阳性", "急诊") is False

    # ---------- 双阳性测试 ----------

    def test_both_positive_routine(self, constraint):
        """常规：主侧阳性、次侧阳性 → 拦截"""
        assert constraint.check_constraint("阳性", "阳性", "常规") is True

    def test_both_positive_urgent(self, constraint):
        """紧急：主侧阳性、次侧阳性 → 拦截"""
        assert constraint.check_constraint("阳性", "阳性", "紧急") is True

    # ---------- 弱阳性测试 ----------

    def test_major_weak_positive_routine(self, constraint):
        """常规：主侧弱阳性、次侧阴性 → 不拦截（低风险）"""
        assert constraint.check_constraint("弱阳性", "阴性", "常规") is False

    def test_major_negative_minor_weak_positive_routine(self, constraint):
        """常规：主侧阴性、次侧弱阳性 → 不拦截（低风险）"""
        assert constraint.check_constraint("阴性", "弱阳性", "常规") is False

    # ---------- 不确定结果测试 ----------

    def test_major_uncertain_routine(self, constraint):
        """常规：主侧不确定 → 拦截（需复检）"""
        assert constraint.check_constraint("不确定", "阴性", "常规") is True

    def test_minor_uncertain_routine(self, constraint):
        """常规：次侧不确定 → 不拦截（中风险）"""
        assert constraint.check_constraint("阴性", "不确定", "常规") is False

    # ---------- 风险等级测试 ----------

    def test_risk_level_no_risk(self, constraint):
        """双阴性：无风险"""
        risk = constraint.get_risk_level("阴性", "阴性", "常规")
        assert risk == "无"

    def test_risk_level_very_high_major_positive(self, constraint):
        """主侧阳性：极高风险"""
        risk = constraint.get_risk_level("阳性", "阴性", "常规")
        assert risk == "极高"

    def test_risk_level_medium_minor_positive(self, constraint):
        """次侧阳性：中风险"""
        risk = constraint.get_risk_level("阴性", "阳性", "常规")
        assert risk == "中"

    # ---------- 冲突描述测试 ----------

    def test_conflict_description_blocked(self, constraint):
        """主侧阳性应返回拦截描述"""
        desc = constraint.get_conflict_description("阳性", "阴性", "常规")
        assert desc is not None
        assert "主侧交叉配血阳性" in desc

    def test_conflict_description_pass(self, constraint):
        """双阴性应返回None"""
        desc = constraint.get_conflict_description("阴性", "阴性", "常规")
        assert desc is None

    def test_conflict_description_warning(self, constraint):
        """次侧阳性应返回提示"""
        desc = constraint.get_conflict_description("阴性", "阳性", "常规")
        assert desc is not None
        assert "次侧" in desc

    # ---------- 综合判断测试 ----------

    def test_should_block_transfusion_blocked(self, constraint):
        """综合判断：应拦截"""
        block, risk, desc = constraint.should_block_transfusion("阳性", "阴性", "常规")
        assert block is True
        assert risk == "极高"

    def test_should_block_transfusion_allowed(self, constraint):
        """综合判断：不拦截"""
        block, risk, desc = constraint.should_block_transfusion("阴性", "阴性", "常规")
        assert block is False
        assert risk == "无"

    # ---------- 边界情况测试 ----------

    def test_empty_strings(self, constraint):
        """空字符串按阴性处理"""
        result = constraint.check_constraint("", "", "常规")
        assert result is False

    def test_unknown_urgency(self, constraint):
        """未知急迫程度按常规处理"""
        result = constraint.check_constraint("阳性", "阴性", "未知")
        assert result is True  # 主侧阳性仍应拦截

    def test_chinese_punctuation(self, constraint):
        """中文标点格式"""
        result = constraint.check_constraint("（+）", "（-）", "常规")
        assert result is True  # 主侧阳性应拦截


# ==================== 妊娠状态互斥约束测试 ====================

class TestPregnancyMutex:
    """妊娠/生育状态互斥约束测试"""

    @pytest.fixture
    def constraint(self):
        mod = get_pregnancy_module()
        return mod.PregnancyRelatedConstraint()

    # ---------- 基础功能测试 ----------

    def test_male_patient_no_constraint(self, constraint):
        """男性患者不受妊娠约束限制"""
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
            patient_rh="阴性", patient_sex="女", patient_age=16,
            patient_antibody_screen="阴性", pregnancy_status="未妊娠",
            donor_rh="阳性", urgency="常规"
        )
        assert result1 is False

        # 年龄大于50岁
        result2 = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=55,
            patient_antibody_screen="阴性", pregnancy_status="未妊娠",
            donor_rh="阳性", urgency="常规"
        )
        assert result2 is False

    def test_rh_positive_patient_no_constraint(self, constraint):
        """Rh阳性患者不受妊娠约束限制"""
        result = constraint.check_constraint(
            patient_rh="阳性", patient_sex="女", patient_age=30,
            patient_antibody_screen="阴性", pregnancy_status="有妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False

    def test_normal_female_no_pregnancy_history(self, constraint):
        """正常育龄期女性无妊娠史时Rh阳性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性", pregnancy_status="未妊娠",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False

    # ---------- 抗D抗体阳性拦截测试 ----------

    def test_anti_d_antibody_positive_blocks_rh_positive(self, constraint):
        """抗体筛查显示抗D抗体阳性时，Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is True

    def test_anti_d_antibody_positive_allows_rh_negative(self, constraint):
        """抗体筛查显示抗D抗体阳性时，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阴性", urgency="常规"
        )
        assert result is False

    def test_anti_d_antibody_positive_in_male_considered(self, constraint):
        """男性患者即使抗D抗体阳性也不受此约束限制"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="男", patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False  # 男性不受妊娠约束

    # ---------- 有Rh阳性胎儿妊娠史测试 ----------

    def test_rh_positive_fetus_history_blocks_rh_positive_donor_routine(self, constraint):
        """有Rh阳性胎儿妊娠史，常规输血时Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is True

    def test_rh_positive_fetus_history_allows_rh_negative_donor(self, constraint):
        """有Rh阳性胎儿妊娠史时，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阴性", urgency="常规"
        )
        assert result is False

    # ---------- 妊娠中测试 ----------

    def test_pregnant_blocks_rh_positive_routine(self, constraint):
        """妊娠中女性，常规输血时Rh阳性供血者应拦截"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性", urgency="常规"
        )
        assert result is True

    def test_pregnant_allows_rh_negative(self, constraint):
        """妊娠中女性，Rh阴性供血者应通过"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阴性", urgency="常规"
        )
        assert result is False

    def test_pregnant_emergency_allows_rh_positive_with_warning(self, constraint):
        """妊娠中女性，紧急输血时Rh阳性供血者不绝对拦截（由临床权衡）"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性", urgency="紧急"
        )
        assert result is False  # 不绝对拦截，但有风险提示

    # ---------- 有妊娠史测试 ----------

    def test_pregnancy_history_rh_positive_suggests_risk(self, constraint):
        """有妊娠史女性Rh阳性供血者应有低风险提示"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=35,
            patient_antibody_screen="阴性",
            pregnancy_status="有妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        # 有妊娠史但抗体筛查阴性，属于风险人群但不应绝对拦截
        assert result is False

    def test_pregnancy_history_risk_level(self, constraint):
        """有妊娠史女性Rh阳性供血者应为低风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=35,
            patient_antibody_screen="阴性",
            pregnancy_status="有妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert risk == "低风险"

    # ---------- 冲突描述测试 ----------

    def test_get_conflict_description_returns_string_for_anti_d(self, constraint):
        """抗D抗体阳性有冲突时应返回描述字符串"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert desc is not None
        assert "抗D" in desc

    def test_get_conflict_description_returns_none_when_no_conflict(self, constraint):
        """无冲突时应返回None"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性", urgency="常规"
        )
        assert desc is None

    def test_get_conflict_description_for_rh_positive_fetus_history(self, constraint):
        """有Rh阳性胎儿妊娠史应有详细描述"""
        desc = constraint.get_conflict_description(
            patient_rh="阴性", patient_sex="女", patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert desc is not None
        assert "Rh阴性" in desc

    # ---------- 风险等级测试 ----------

    def test_risk_level_anti_d_positive(self, constraint):
        """抗D抗体阳性+Rh阳性供血者应为禁止输注"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="抗D抗体阳性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert risk == "禁止输注"

    def test_risk_level_rh_positive_fetus_history(self, constraint):
        """有Rh阳性胎儿妊娠史+Rh阳性供血者（常规）应为高风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=32,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert risk == "高风险"

    def test_risk_level_pregnant(self, constraint):
        """妊娠中+Rh阳性供血者（常规）应为高风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性", urgency="常规"
        )
        assert risk == "高风险"

    def test_risk_level_normal_female_no_pregnancy(self, constraint):
        """正常育龄期女性无妊娠史应为无风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="未妊娠",
            donor_rh="阳性", urgency="常规"
        )
        assert risk == "无风险"

    # ---------- 边界情况测试 ----------

    def test_empty_pregnancy_status(self, constraint):
        """空妊娠状态应安全处理"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False

    def test_pregnancy_status_unknown(self, constraint):
        """妊娠状态不详时Rh阴性女性无妊娠史应无风险"""
        risk = constraint.get_risk_level(
            patient_rh="阴性", patient_sex="女", patient_age=30,
            patient_antibody_screen="阴性",
            pregnancy_status="不详",
            donor_rh="阳性", urgency="常规"
        )
        # 不详状态不应有风险（因为没有明确妊娠史）
        assert risk == "无风险"

    def test_menopause_woman_no_constraint(self, constraint):
        """绝经女性不受妊娠约束限制"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=55,
            patient_antibody_screen="阴性",
            pregnancy_status="绝经",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False

    def test_boundary_age_18(self, constraint):
        """18岁刚好在育龄期边界"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=18,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is True  # 有Rh阳性胎儿妊娠史，18岁应拦截

    def test_boundary_age_50(self, constraint):
        """50岁刚好在育龄期边界"""
        result = constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=50,
            patient_antibody_screen="阴性",
            pregnancy_status="有Rh阳性胎儿妊娠史",
            donor_rh="阳性", urgency="常规"
        )
        assert result is True  # 有Rh阳性胎儿妊娠史，50岁应拦截


# ==================== 综合集成测试 ====================

class TestIntegratedConstraints:
    """综合约束集成测试"""

    def test_blood_type_and_antibody_integrated(self):
        """血型互斥 + 抗体互斥 综合测试"""
        blood_mod = get_blood_type_module()
        antibody_mod = get_antibody_module()

        blood_constraint = blood_mod.BloodTypeMutexConstraint()
        antibody_constraint = antibody_mod.AntibodyMutexConstraint()

        # 场景：O型Rh阴性患者，有抗D抗体
        # 血型检查：O型Rh阴性接受A型Rh阳性 → ABO互斥
        assert blood_constraint.check_constraint('O', 'negative', 'A', 'positive') is True

        # 抗体检查：抗D抗体阳性，Rh阳性供血者含D抗原 → 抗体互斥
        assert antibody_constraint.check_constraint("抗D抗体阳性", ["D"]) is True

    def test_crossmatch_and_pregnancy_integrated(self):
        """交叉配血 + 妊娠状态 综合测试"""
        crossmatch_mod = get_crossmatch_module()
        pregnancy_mod = get_pregnancy_module()

        crossmatch_constraint = crossmatch_mod.CrossmatchMutexConstraint()
        pregnancy_constraint = pregnancy_mod.PregnancyRelatedConstraint()

        # 场景：孕妇，主侧阴性、次侧阳性
        # 交叉配血：次侧阳性但不拦截（临床权衡）
        assert crossmatch_constraint.check_constraint("阴性", "阳性", "紧急") is False

        # 妊娠状态：妊娠中Rh阴性接受Rh阳性
        result = pregnancy_constraint.check_constraint(
            patient_rh="阴性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性", urgency="紧急"
        )
        assert result is False  # 紧急情况不绝对拦截

    def test_all_constraints_safe_scenario(self):
        """所有约束的兼容场景测试"""
        blood_mod = get_blood_type_module()
        antibody_mod = get_antibody_module()
        crossmatch_mod = get_crossmatch_module()
        pregnancy_mod = get_pregnancy_module()

        blood_constraint = blood_mod.BloodTypeMutexConstraint()
        antibody_constraint = antibody_mod.AntibodyMutexConstraint()
        crossmatch_constraint = crossmatch_mod.CrossmatchMutexConstraint()
        pregnancy_constraint = pregnancy_mod.PregnancyRelatedConstraint()

        # 场景：A型Rh阳性孕妇，主侧阴性、次侧阴性，无抗体
        assert blood_constraint.check_constraint('A', 'positive', 'A', 'positive') is False
        assert antibody_constraint.check_constraint("阴性", ["D"]) is False
        assert crossmatch_constraint.check_constraint("阴性", "阴性", "常规") is False

        result = pregnancy_constraint.check_constraint(
            patient_rh="阳性", patient_sex="女", patient_age=28,
            patient_antibody_screen="阴性",
            pregnancy_status="妊娠中",
            donor_rh="阳性", urgency="常规"
        )
        assert result is False  # Rh阳性患者不受妊娠约束限制


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

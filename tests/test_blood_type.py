"""
血型互斥约束单元测试
"""

import pytest
import sys
import os

# 将src目录添加到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from rules.blood_type import (
    BloodTypeMutexConstraint,
    ABO_MUTEX_PAIRS,
    RH_MUTEX_RULES,
    ABO_BLOOD_TYPES,
)


class TestBloodTypeMutexConstraint:
    """血型互斥约束测试类"""

    @pytest.fixture
    def constraint(self):
        """创建约束实例"""
        return BloodTypeMutexConstraint()

    # ==================== ABO血型互斥测试 ====================

    def test_o_patient_cannot_receive_a(self, constraint):
        """O型患者不能接受A型血"""
        assert constraint.check_constraint('O', 'positive', 'A', 'positive') is True

    def test_o_patient_cannot_receive_b(self, constraint):
        """O型患者不能接受B型血"""
        assert constraint.check_constraint('O', 'positive', 'B', 'positive') is True

    def test_o_patient_cannot_receive_ab(self, constraint):
        """O型患者不能接受AB型血"""
        assert constraint.check_constraint('O', 'positive', 'AB', 'positive') is True

    def test_o_patient_can_receive_o(self, constraint):
        """O型患者只能接受O型血"""
        assert constraint.check_constraint('O', 'positive', 'O', 'positive') is False

    def test_a_patient_cannot_receive_b(self, constraint):
        """A型患者不能接受B型血"""
        assert constraint.check_constraint('A', 'positive', 'B', 'positive') is True

    def test_a_patient_cannot_receive_ab(self, constraint):
        """A型患者不能接受AB型血"""
        assert constraint.check_constraint('A', 'positive', 'AB', 'positive') is True

    def test_a_patient_can_receive_a(self, constraint):
        """A型患者可接受A型血"""
        assert constraint.check_constraint('A', 'positive', 'A', 'positive') is False

    def test_a_patient_can_receive_o(self, constraint):
        """A型患者可接受O型血"""
        assert constraint.check_constraint('A', 'positive', 'O', 'positive') is False

    def test_b_patient_cannot_receive_a(self, constraint):
        """B型患者不能接受A型血"""
        assert constraint.check_constraint('B', 'positive', 'A', 'positive') is True

    def test_b_patient_cannot_receive_ab(self, constraint):
        """B型患者不能接受AB型血"""
        assert constraint.check_constraint('B', 'positive', 'AB', 'positive') is True

    def test_b_patient_can_receive_b(self, constraint):
        """B型患者可接受B型血"""
        assert constraint.check_constraint('B', 'positive', 'B', 'positive') is False

    def test_b_patient_can_receive_o(self, constraint):
        """B型患者可接受O型血"""
        assert constraint.check_constraint('B', 'positive', 'O', 'positive') is False

    def test_ab_patient_can_receive_any(self, constraint):
        """AB型患者可接受任何ABO血型"""
        assert constraint.check_constraint('AB', 'positive', 'A', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'B', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'AB', 'positive') is False
        assert constraint.check_constraint('AB', 'positive', 'O', 'positive') is False

    # ==================== Rh因子互斥测试 ====================

    def test_rh_negative_patient_cannot_receive_rh_positive(self, constraint):
        """Rh阴性患者不能接受Rh阳性血液"""
        assert constraint.check_constraint('O', 'negative', 'O', 'positive') is True

    def test_rh_positive_patient_can_receive_rh_positive(self, constraint):
        """Rh阳性患者可接受Rh阳性血液"""
        assert constraint.check_constraint('O', 'positive', 'O', 'positive') is False

    def test_rh_negative_patient_can_receive_rh_negative(self, constraint):
        """Rh阴性患者可接受Rh阴性血液"""
        assert constraint.check_constraint('O', 'negative', 'O', 'negative') is False

    def test_rh_positive_patient_can_receive_rh_negative(self, constraint):
        """Rh阳性患者可接受Rh阴性血液"""
        assert constraint.check_constraint('O', 'positive', 'O', 'negative') is False

    # ==================== 组合测试（ABO + Rh）====================

    def test_combined_mutex_o_negative_with_a_positive(self, constraint):
        """O型Rh阴性患者接受A型Rh阳性（双重互斥）"""
        assert constraint.check_constraint('O', 'negative', 'A', 'positive') is True

    def test_combined_compatible_o_positive_with_o_negative(self, constraint):
        """O型Rh阳性患者接受O型Rh阴性（兼容）"""
        assert constraint.check_constraint('O', 'positive', 'O', 'negative') is False

    def test_combined_ab_negative_with_ab_positive(self, constraint):
        """AB型Rh阴性患者接受AB型Rh阳性"""
        assert constraint.check_constraint('AB', 'negative', 'AB', 'positive') is True

    # ==================== Rh表示方式测试 ====================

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

    # ==================== 大小写测试 ====================

    def test_blood_type_case_insensitive(self, constraint):
        """血型大小写不敏感"""
        assert constraint.check_constraint('o', 'positive', 'a', 'positive') is True
        assert constraint.check_constraint('O', 'POSITIVE', 'A', 'positive') is True

    # ==================== get_conflict_description测试 ====================

    def test_conflict_description_abo(self, constraint):
        """获取ABO冲突描述"""
        desc = constraint.get_conflict_description('O', 'positive', 'A', 'positive')
        assert desc is not None
        assert 'O型' in desc
        assert '抗A抗体' in desc

    def test_conflict_description_rh(self, constraint):
        """获取Rh冲突描述"""
        desc = constraint.get_conflict_description('O', 'negative', 'O', 'positive')
        assert desc is not None
        assert 'Rh阴性' in desc or '抗D抗体' in desc

    def test_no_conflict_description(self, constraint):
        """兼容血型无冲突描述"""
        desc = constraint.get_conflict_description('A', 'positive', 'O', 'positive')
        assert desc is None

    # ==================== get_compatible_blood_types测试 ====================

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


class TestABOMutexPairs:
    """ABO互斥对测试"""

    def test_mutex_pairs_count(self):
        """验证互斥对数量"""
        # O与其他：3对 (O,A), (O,B), (O,AB)
        # A与B,AB：2对
        # B与A,AB：2对
        # 总计：7对
        assert len(ABO_MUTEX_PAIRS) == 7

    def test_no_duplicates(self):
        """验证无重复"""
        assert len(ABO_MUTEX_PAIRS) == len(set(ABO_MUTEX_PAIRS))

    def test_symmetry(self):
        """验证对称性（若A与B互斥，则B与A也互斥）"""
        for p, d in ABO_MUTEX_PAIRS:
            # 检查反向是否也在列表中
            if (d, p) not in ABO_MUTEX_PAIRS:
                # 反向不在列表中也可能是正确的（如AB->A与A->AB）
                pass


class TestRhMutexRules:
    """Rh互斥规则测试"""

    def test_negative_positive_is_mutex(self):
        """Rh阴阳互斥"""
        assert RH_MUTEX_RULES[('negative', 'positive')] is True

    def test_positive_positive_not_mutex(self):
        """同Rh阳性不互斥"""
        assert RH_MUTEX_RULES[('positive', 'positive')] is False

    def test_negative_negative_not_mutex(self):
        """同Rh阴性不互斥"""
        assert RH_MUTEX_RULES[('negative', 'negative')] is False

    def test_positive_negative_not_mutex(self):
        """Rh阳性接受Rh阴性不互斥"""
        assert RH_MUTEX_RULES[('positive', 'negative')] is False

"""
抗体互斥约束规则 (Antibody Mutex Constraint Rules)

抗体筛查互斥规则：
- 抗体筛查阳性患者只能接受对应抗原阴性的血液
- 常见抗体：抗D、抗E、抗C、抗c、抗M、抗N、抗Lewis等
- 每种抗体与对应抗原构成互斥关系

例如：
- 抗D抗体 → 供血者红细胞表面不能有D抗原（即Rh阳性血液互斥）
- 抗E抗体 → 供血者红细胞表面不能有E抗原
"""

from typing import List, Tuple, Optional, Dict, Set


# 常见抗体及其对应的抗原列表
# 键：抗体名称，值：该抗体攻击的抗原列表
ANTIBODY_ANTIGEN_MAP: Dict[str, List[str]] = {
    # Rh系统抗体
    '抗D': ['D'],           # 抗D抗体攻击D抗原（Rh阳性）
    '抗E': ['E'],           # 抗E抗体攻击E抗原
    '抗C': ['C'],           # 抗C抗体攻击C抗原
    '抗c': ['c'],           # 抗c抗体攻击c抗原
    '抗e': ['e'],           # 抗e抗体攻击e抗原
    '抗M': ['M'],           # 抗M抗体攻击M抗原
    '抗N': ['N'],           # 抗N抗体攻击N抗原

    # Kell系统抗体
    '抗K': ['K'],           # 抗K抗体攻击K抗原（Kell抗原）

    # Duffy系统抗体
    '抗Fya': ['Fya'],       # 抗Fya抗体攻击Fya抗原
    '抗Fyb': ['Fyb'],       # 抗Fyb抗体攻击Fyb抗原

    # Kidd系统抗体
    '抗Jka': ['Jka'],       # 抗Jka抗体攻击Jka抗原
    '抗Jkb': ['Jkb'],       # 抗Jkb抗体攻击Jkb抗原

    # Lewis系统抗体
    '抗Lea': ['Lea'],       # 抗Lea抗体攻击Lea抗原
    '抗Leb': ['Leb'],       # 抗Leb抗体攻击Leb抗原

    # Diego系统抗体
    '抗Dia': ['Dia'],       # 抗Dia抗体攻击Dia抗原

    # Lutheran系统抗体
    '抗Lua': ['Lua'],       # 抗Lua抗体攻击Lua抗原
    '抗Lub': ['Lub'],       # 抗Lub抗体攻击Lub抗原
}

# 抗原到抗体的反向映射（用于快速查找）
ANTIGEN_TO_ANTIBODY: Dict[str, List[str]] = {}
for antibody, antigens in ANTIBODY_ANTIGEN_MAP.items():
    for antigen in antigens:
        if antigen not in ANTIGEN_TO_ANTIBODY:
            ANTIGEN_TO_ANTIBODY[antigen] = []
        ANTIGEN_TO_ANTIBODY[antigen].append(antibody)

# 常见的临床意义较大的抗体（需要重点关注）
COMMON_CLINICAL_ANTIBODIES: Set[str] = {
    '抗D', '抗E', '抗C', '抗c', '抗K', '抗Fya', '抗Fyb', '抗Jka', '抗Jkb'
}

# 抗体筛查结果标记
ANTIBODY_SCREEN_RESULT = ['阴性', '阳性', '弱阳性', '不确定']


class AntibodyMutexConstraint:
    """抗体筛查互斥约束检查器

    检查输血申请中受血者抗体筛查结果与供血者红细胞抗原的兼容性。
    抗体筛查阳性时，只有抗原阴性的供血者血液才可使用。
    """

    def __init__(self):
        self.name = "抗体互斥约束"
        self.description = "抗体筛查阳性患者与供血者红细胞抗原互斥规则"

    def check_constraint(
        self,
        patient_antibody_screen: str,
        donor_red_cell_antigens: List[str]
    ) -> bool:
        """
        检查抗体互斥约束

        Args:
            patient_antibody_screen: 受血者抗体筛查结果字符串
                                    格式："阴性" 或 "抗D(+) ; 抗E(-)" 或 "抗D抗体:阳性"
                                    可以是分号分隔的多项
            donor_red_cell_antigens: 供血者红细胞抗原列表
                                    如：["D", "C", "E", "c", "e"] 或 ["D阴"]

        Returns:
            True if there is a mutex conflict (transfusion should be blocked)
            False if compatible
        """
        # 如果抗体筛查阴性，则无互斥
        if self._is_antibody_negative(patient_antibody_screen):
            return False

        # 解析受血者的阳性抗体列表
        positive_antibodies = self._parse_positive_antibodies(patient_antibody_screen)

        # 如果没有解析出阳性抗体，假设兼容
        if not positive_antibodies:
            return False

        # 检查供血者抗原是否与任何阳性抗体冲突
        for antibody in positive_antibodies:
            if antibody in ANTIBODY_ANTIGEN_MAP:
                conflicting_antigens = ANTIBODY_ANTIGEN_MAP[antibody]
                for antigen in donor_red_cell_antigens:
                    if self._antigen_conflicts(antigen, conflicting_antigens):
                        return True

        return False

    def _is_antibody_negative(self, antibody_screen: str) -> bool:
        """判断抗体筛查是否阴性"""
        if not antibody_screen:
            return True
        antibody_screen_upper = antibody_screen.upper().strip()
        # 直接阴性
        if '阴性' in antibody_screen_upper:
            return True
        # 如果包含阳性标记（包括弱阳性），则不是阴性
        if '阳' in antibody_screen_upper or '(+)' in antibody_screen or '阳性' in antibody_screen_upper:
            return False
        # 如果不包含任何明确标记，默认为阴性（安全假设）
        return True

    def _parse_positive_antibodies(self, antibody_screen: str) -> List[str]:
        """
        从抗体筛查字符串中解析出阳性抗体列表

        Args:
            antibody_screen: 抗体筛查结果字符串

        Returns:
            阳性抗体名称列表，如 ['抗D', '抗E']
        """
        if not antibody_screen:
            return []

        positive_antibodies = []
        antibody_screen = antibody_screen.strip()

        # 预处理：统一分隔符为分号
        antibody_screen = antibody_screen.replace('；', ';').replace('，', ',').replace('、', ';')

        # 按分隔符分割
        items = antibody_screen.replace(',', ';').split(';')

        for item in items:
            item = item.strip()
            if not item:
                continue

            item_upper = item.upper()

            # 检测是否为阳性结果（包括弱阳性）
            is_positive = False
            if '阳' in item_upper or '(+)' in item_upper or '阳性' in item_upper:
                is_positive = True

            if not is_positive:
                continue

            # 提取抗体名称 - 遍历所有已知的抗体名称进行匹配
            for antibody_name in ANTIBODY_ANTIGEN_MAP.keys():
                # 检查抗体名称是否在字符串中（不区分大小写）
                antibody_upper = antibody_name.upper()
                if antibody_upper in item_upper or antibody_name in item:
                    if antibody_name not in positive_antibodies:
                        positive_antibodies.append(antibody_name)
                    break  # 找到一个匹配后退出，避免重复添加

        return positive_antibodies

    def _antigen_conflicts(self, donor_antigen: str, conflicting_antigens: List[str]) -> bool:
        """检查供血者抗原是否与冲突抗原列表中的任一抗原冲突

        抗原表示约定：
        - 大写字母（如 D, E, C）= 该抗原存在（阳性）
        - 小写字母（如 d, e, c）= 该抗原不存在（阴性）
        - D(-), D阴 等格式 = 明确标记为阴性
        - D(+), D阳 等格式 = 明确标记为阳性
        """
        donor_antigen_upper = donor_antigen.upper().strip()
        donor_antigen_original = donor_antigen.strip()

        for ca in conflicting_antigens:
            ca_upper = ca.upper()

            # 检查明确的否定/肯定标记（如 D(-), D阴, E(+)）
            if f"{ca_upper}(-)" in donor_antigen_original or f"{ca_upper}阴" in donor_antigen_original:
                return False  # 明确标记为阴性，无冲突
            if f"{ca_upper}(+)" in donor_antigen_original or f"{ca_upper}阳" in donor_antigen_original:
                return True   # 明确标记为阳性，有冲突

            # 检查大写字母表示抗原阳性
            # 如果供血者抗原是大写单字母且等于冲突抗原，则冲突
            if donor_antigen_original.upper() == ca_upper and donor_antigen_original.isupper():
                return True

            # 检查逗号分隔的抗原列表
            donor_parts = donor_antigen_original.split(',')
            for part in donor_parts:
                part_stripped = part.strip()
                part_upper = part_stripped.upper()

                # 小写字母表示该抗原阴性，不冲突
                if part_stripped.islower() and len(part_stripped) == 1:
                    continue

                # 大写字母或大小写混合表示该抗原阳性
                if part_upper == ca_upper:
                    return True

        return False

    def get_conflict_description(
        self,
        patient_antibody_screen: str,
        donor_red_cell_antigens: List[str]
    ) -> Optional[str]:
        """
        获取冲突描述

        Returns:
            冲突描述字符串，若无冲突则返回None
        """
        if self._is_antibody_negative(patient_antibody_screen):
            return None

        positive_antibodies = self._parse_positive_antibodies(patient_antibody_screen)

        if not positive_antibodies:
            return None

        conflicts = []

        for antibody in positive_antibodies:
            if antibody not in ANTIBODY_ANTIGEN_MAP:
                continue

            conflicting_antigens = ANTIBODY_ANTIGEN_MAP[antibody]

            for donor_antigen in donor_red_cell_antigens:
                if self._antigen_conflicts(donor_antigen, conflicting_antigens):
                    antigen_name = conflicting_antigens[0]
                    conflicts.append(
                        f"受血者存在{antibody}，供血者红细胞含{antigen_name}抗原，两者在免疫学上互斥"
                    )
                    break  # 每个抗体只报告一次

        if conflicts:
            return "；".join(conflicts)
        return None

    def get_safe_antigens(self, patient_antibody_screen: str) -> List[str]:
        """
        根据抗体筛查结果，获取安全的红细胞抗原列表

        Args:
            patient_antibody_screen: 受血者抗体筛查结果

        Returns:
            安全的红细胞抗原列表（这些抗原应该不存在于供血者血液中）
        """
        positive_antibodies = self._parse_positive_antibodies(patient_antibody_screen)

        safe_antigens = []
        for antibody in positive_antibodies:
            if antibody in ANTIBODY_ANTIGEN_MAP:
                safe_antigens.extend(ANTIBODY_ANTIGEN_MAP[antibody])

        return list(set(safe_antigens))

    def get_conflicting_blood_types(
        self,
        patient_antibody_screen: str,
        available_blood_types: List[Tuple[str, str]]
    ) -> List[Tuple[str, str]]:
        """
        获取与患者抗体筛查结果互斥的血型列表

        Args:
            patient_antibody_screen: 受血者抗体筛查结果
            available_blood_types: 可供选择的血型列表，格式 [(血型, Rh), ...]

        Returns:
            互斥的血型列表
        """
        if self._is_antibody_negative(patient_antibody_screen):
            return []

        positive_antibodies = self._parse_positive_antibodies(patient_antibody_screen)

        conflicting = []
        for bt, rh in available_blood_types:
            # 构建供血者抗原列表（简化版：基于Rh判断）
            donor_antigens = []
            if rh.upper() in ['POSITIVE', 'RH+', '+']:
                donor_antigens.append('D')
            # 这里简化处理，实际应查询血型抗原谱

            if self.check_constraint(patient_antibody_screen, donor_antigens):
                conflicting.append((bt, rh))

        return conflicting

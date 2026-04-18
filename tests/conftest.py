"""
pytest配置：确保项目src目录优先于site-packages
"""

import sys
import os

# 获取项目根目录（tests的父目录）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 将项目根目录插入到sys.path最前面
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 同时将src目录添加进去
src_path = os.path.join(project_root, 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# 清理sys.modules中错误的src缓存
for mod_name in list(sys.modules.keys()):
    if mod_name.startswith('src'):
        mod = sys.modules.get(mod_name)
        if mod and hasattr(mod, '__file__') and mod.__file__:
            # 如果src模块不是来自项目目录，从sys.modules中移除
            if 'transfusion-bloodtype-mutex-csp' not in mod.__file__:
                del sys.modules[mod_name]

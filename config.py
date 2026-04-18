"""
输血申请血型互斥CSP实时拦截器 - 应用配置

包含所有可配置的参数：
- Flask应用配置
- CSP求解器配置
- 文件上传配置
- Ledger台账配置
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# ============== Flask应用配置 ==============
class FlaskConfig:
    """Flask应用配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'transfusion-csp-secret-key-2024')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'data', 'uploads')
    LEDGER_FILE = os.path.join(PROJECT_ROOT, 'data', 'ledger.json')
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}

    @staticmethod
    def allowed_file(filename):
        """检查文件扩展名是否允许"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in FlaskConfig.ALLOWED_EXTENSIONS


# ============== CSP求解器配置 ==============
class CSPSolverConfig:
    """CSP求解器配置"""
    # 约束检查严格程度
    STRICT_MODE = True

    # 血型互斥规则（已在 src/rules 中实现）
    BLOOD_TYPE_CHECK = True
    ANTIBODY_CHECK = True
    CROSSMATCH_CHECK = True
    PREGNANCY_CHECK = True

    # 批量处理配置
    BATCH_SIZE = 100  # 每批处理数量
    MAX_BATCH_SIZE = 10000  # 最大批量处理数量

    # 缓存配置
    ENABLE_CACHE = True
    CACHE_TTL = 3600  # 缓存有效期（秒）


# ============== Ledger台账配置 ==============
class LedgerConfig:
    """Ledger台账配置"""
    # 台账文件路径
    LEDGER_FILE = os.path.join(PROJECT_ROOT, 'data', 'ledger.json')

    # 状态选项
    STATUS_OPTIONS = ['待整改', '整改中', '已整改', '已忽略']

    # 严重程度选项
    SEVERITY_OPTIONS = ['低', '中', '中高', '高', '极高']

    # 违规类型
    VIOLATION_TYPES = ['血型互斥', '抗体互斥', '交叉配血互斥', '妊娠相关']

    # 分页配置
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100


# ============== Web服务配置 ==============
class WebServerConfig:
    """Web服务配置"""
    HOST = os.environ.get('FLASK_HOST', '127.0.0.1')
    PORT = int(os.environ.get('FLASK_PORT', 5000))
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'


# ============== CLI配置 ==============
class CLIConfig:
    """CLI配置"""
    # 输出配置
    DEFAULT_OUTPUT_FORMAT = 'text'
    JSON_INDENT = 2

    # 颜色输出
    ENABLE_COLOR = True

    # 日志配置
    LOG_FILE = os.path.join(PROJECT_ROOT, 'logs', 'transfusion-cli.log')
    LOG_LEVEL = 'INFO'


# ============== 开发环境配置 ==============
class DevelopmentConfig:
    """开发环境配置"""
    DEBUG = True
    TESTING = False
    FLASK_DEBUG = True


# ============== 生产环境配置 ==============
class ProductionConfig:
    """生产环境配置"""
    DEBUG = False
    TESTING = False
    FLASK_DEBUG = False


# ============== 测试环境配置 ==============
class TestingConfig:
    """测试环境配置"""
    DEBUG = True
    TESTING = True
    FLASK_DEBUG = True
    LEDGER_FILE = os.path.join(PROJECT_ROOT, 'data', 'test_ledger.json')


# 配置字典
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(name='default'):
    """获取配置类

    Args:
        name: 配置名称（development/production/testing/default）

    Returns:
        配置类
    """
    return config_by_name.get(name, DevelopmentConfig)


# 导出所有配置类
__all__ = [
    'FlaskConfig',
    'CSPSolverConfig',
    'LedgerConfig',
    'WebServerConfig',
    'CLIConfig',
    'DevelopmentConfig',
    'ProductionConfig',
    'TestingConfig',
    'get_config'
]
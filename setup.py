"""
输血申请血型互斥CSP实时拦截器 - 安装配置

使用方法：
    pip install -e .              # 开发模式安装
    python setup.py install       # 标准安装
    python setup.py sdist         # 创建源码分发包
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取README
readme_file = Path(__file__).parent / 'README.md'
long_description = readme_file.read_text(encoding='utf-8') if readme_file.exists() else ''

# 读取requirements
requirements_file = Path(__file__).parent / 'requirements.txt'
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip()
        for line in requirements_file.read_text(encoding='utf-8').splitlines()
        if line.strip() and not line.startswith('#')
    ]

setup(
    name='transfusion-bloodtype-mutex-csp',
    version='1.0.0',
    author='XUNHUAN MED',
    author_email='contact@xunhuanmed.com',
    description='用CSP约束建模输血申请血型互斥规则，实时拦截违规申请',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/xunhuanmed/transfusion-bloodtype-mutex-csp',
    packages=find_packages(exclude=['tests', 'tests.*']),
    include_package_data=True,
    install_requires=requirements,
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'transfusion-cli=cli:transfusion_cli',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Healthcare Industry',
        'Topic :: Scientific/Engineering :: Medical Science',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: OS Independent',
    ],
    keywords='transfusion blood-type csp constraint medical healthcare hospital',
    project_urls={
        'Bug Reports': 'https://github.com/xunhuanmed/transfusion-bloodtype-mutex-csp/issues',
        'Source': 'https://github.com/xunhuanmed/transfusion-bloodtype-mutex-csp',
    },
)

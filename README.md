# 输血申请血型互斥CSP实时拦截器

用CSP约束建模输血申请血型互斥规则，在开立时实时拦截血型/Rh/抗体互斥的申请，输出Ledger式拦截清单供输血科主任整改。纯规则引擎，无LLM幻觉风险。

## 项目背景

输血申请是医院临床用血的关键环节，但血型互斥错误可能导致严重的溶血反应，甚至危及患者生命。传统的互斥检测依赖人工核对，效率低且易出错。本项目用**约束求解（CSP）**技术建模输血互斥规则，实现**实时拦截**和**Ledger式整改清单**输出。

## 功能特性

- **ABO血型互斥检测**：O型可接受A/B/AB型血但不能给A/B/AB型输血（反之亦然）
- **Rh因子互斥检测**：Rh阴性患者不能接受Rh阳性血
- **抗体筛查互斥检测**：常见抗体（抗D、抗E、抗C、抗c等）与对应Rh抗原互斥
- **交叉配血互斥检测**：主侧交叉配血阳性时禁止输血
- **妊娠/生育状态关联**：育龄期女性Rh阴性患者需关注抗D抗体风险
- **多模式输出**：CLI命令行 + Flask Web界面 + Ledger台账

## 技术栈

- Python 3.x + python-constraint（约束求解）
- Click（CLI命令行）
- Flask（Web服务）
- Pandas（数据处理）

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### CLI模式

```bash
# 单条检测
python cli.py check --patient-blood-type O --patient-rh negative --request-blood-type A

# 批量检测
python cli.py batch --input data/sample_requests.csv

# 导出报告
python cli.py export --input data/sample_requests.csv --output report.csv
```

### Web模式

```bash
python app.py serve
# 访问 http://localhost:5000
```

## 技术架构

- `src/rules/` - 各类约束规则实现
  - `blood_type.py` - ABO/Rh血型互斥
  - `antibody.py` - 抗体筛查互斥
  - `crossmatch.py` - 交叉配血互斥
  - `pregnancy.py` - 妊娠状态关联
- `src/csp_solver.py` - CSP约束求解器核心
- `src/models.py` - 数据模型
- `src/web/` - Web接口模块
- `cli.py` - CLI命令行入口
- `app.py` - Flask Web应用入口
- `config.py` - 应用配置

## 示例输出

### CLI 单条检测输出

```bash
$ python cli.py check --patient-id P001 --patient-name 张三 \
    --patient-blood-type A --patient-rh positive \
    --request-id R001 --donor-blood-type B --donor-rh positive

╔══════════════════════════════════════════════════════════╗
║           输血申请合规性检测结果 - R001                    ║
╚══════════════════════════════════════════════════════════╝

患者信息: P001 张三 | A型 Rh(+)
供血申请: B型 Rh(+) | 2单位 | 常规

【严重】血型互斥 - ABO血型不兼容
  患者血型 A型，供血者血型 B型
  A型患者只能接受 A型 或 O型 红细胞制品
  建议：更换为 A型 或 O型 供血者

【严重】Rh因子互斥
  患者Rh阳性，可接受Rh阴性或Rh阳性供血者
  此项检测通过

建议处理: 拦截申请，请输血科重新评估供血者血型
```

### CLI 批量检测输出

```bash
$ python cli.py batch --input data/sample_requests.csv --output results.json

批量检测完成！
总计: 10 条申请
通过: 7 条
拦截: 3 条

拦截详情已保存至 results.json
```

### Web 界面示例

**首页** (`/`): 展示系统功能入口，包含「单条检测」「批量上传」「Ledger台账」三个主要入口卡片。

**单条检测页** (`/check`):
- 左侧表单：患者信息（血型、Rh、抗体筛查、妊娠状态）和输血申请（供血者血型、交叉配血结果）
- 右侧结果区：实时显示检测结果，违规项以红色高亮，标注严重程度和建议

**批量上传页** (`/batch`):
- 文件上传区：支持 CSV/Excel 格式
- 进度显示：批量处理进度条
- 结果预览：检测完成后可预览违规记录

**Ledger 台账页** (`/ledger`):
- 表格展示：违规记录列表，含患者、申请、血型、违规类型、严重程度、整改建议
- 筛选区：按区级（急诊/常规）、违规类型、时间范围筛选
- 导出按钮：支持 CSV/Excel 导出，供输血科主任整改使用

### Ledger 违规台账示例

| 患者ID | 患者姓名 | 患者血型 | 申请ID | 供血血型 | 违规类型 | 严重程度 | 整改建议 |
|--------|----------|----------|--------|----------|----------|----------|----------|
| P003 | 李四 | O型 Rh(-) | R003 | A型 Rh(+) | 血型互斥+Rh互斥 | 严重 | 更换为O型Rh(-)供血者 |
| P007 | 王七 | B型 Rh(+) | R007 | B型 Rh(+) | 主侧交叉配血阳性 | 绝对拦截 | 禁止输血，重新配型 |

## 数据文件说明

- `data/sample_requests.csv` - 示例输血申请数据（10条，含正常和违规案例）
- `data/ledger.json` - Ledger 台账数据存储（Web模式使用）

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |

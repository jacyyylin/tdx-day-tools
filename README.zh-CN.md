# TDX Day Tools · 开放历史行情数据解析工具

**让历史行情数据更可靠、可移植、可复现。**

[English](README.md) · [MIT 开源许可证](LICENSE) · [自动化测试](https://github.com/jacyyylin/tdx-day-tools/actions/workflows/test.yml)

## 为什么做这个项目？

量化研究的可靠性，首先取决于数据底层，而不只是策略或模型。许多历史行情以专用二进制格式保存；解析环节的细微错误可能在不被察觉的情况下污染大量历史记录。例如，将无符号成交量误读为有符号整数，可能把很大的正数变成负数。

TDX Day Tools 将常见通达信日线文件中的数据转换成可审阅、可迁移的开放表格，为独立研究者、数据工程师和开发者提供一个轻量、透明的底层入口。它从持续维护的个人行情数据工作流中独立拆出，目前是早期开源项目，欢迎真实的使用反馈。

## 核心特点

- **数据精度：** OHLC 价格采用精确十进制表达，保留无符号成交量，避免符号溢出。
- **可复现：** 明确文件字节布局和输出字段，合成样本测试不依赖外部行情。
- **稳定性：** 检查不完整记录、无效日期和异常非有限成交金额。
- **可移植：** Python 标准库实现，零运行时第三方依赖、无网络请求、无需 API 密钥。
- **可审阅：** 支持逐条读取，方便将透明的解析过程接入独立的数据验证和分析流程。

## 快速使用

需要 Python 3.10 及以上：

```sh
git clone https://github.com/jacyyylin/tdx-day-tools.git
cd tdx-day-tools
python3 -m tdx_day /path/to/sh600000.day > daily.csv
```

调用 Python 模块：

```python
from tdx_day import iter_day_records

for row in iter_day_records("sh600000.day"):
    print(row.date, row.close, row.volume)
```

支持 `sh/sz/bj` 加六位代码的常见 32 字节逐日记录格式。成交额、成交量保留文件原始数值，不自行推断单位、复权方式或资产类型。遇到错误会返回非零退出码，输出可能部分完成；请先核对退出状态再使用。

## 开源与维护

本项目只提供通用文件解析器、文档及合成测试，不发布私人持仓、策略、密钥或原始行情数据。通过跨 Python 版本的自动化测试验证可复现性。

欢迎提交格式兼容性问题、最小合成测试样本与代码改进，见[贡献指南](CONTRIBUTING.md)。详细二进制布局和应用边界见[英文技术文档](README.md#data-contract)。

本项目与通达信软件供应方无关联，不提供投资建议。请仅处理有合法访问权限的数据。

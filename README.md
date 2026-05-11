# 🔧 MCPForge-Pro

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Zero-Dependencies-orange.svg)]()
[![MCP](https://img.shields.io/badge/MCP-Protocol-purple.svg)](https://modelcontextprotocol.io)

**Advanced MCP Server Debug, Test & Analysis Engine**

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

## <a name="english"></a> 🎉 English

### Overview

**MCPForge-Pro** is a comprehensive CLI tool designed for debugging, testing, and analyzing MCP (Model Context Protocol) servers. It provides developers with powerful capabilities to ensure their MCP implementations are robust, performant, and compliant with the protocol specification.

### ✨ Key Features

- 🔍 **Server Discovery** - Automatically discover and catalog server capabilities, tools, resources, and prompts
- 🧪 **Tool Testing** - Test individual tools with custom parameters and validate responses
- 📊 **Performance Benchmarking** - Run comprehensive benchmarks with latency percentiles (P50, P95, P99)
- 🔍 **Call Tracing** - Trace and record complete call chains for debugging complex workflows
- 🔧 **Smart Diagnostics** - Automatically detect protocol issues, performance bottlenecks, and compatibility problems
- 📝 **Report Generation** - Export detailed JSON reports for further analysis
- 🚀 **Zero Dependencies** - Pure Python 3.8+ implementation with no external dependencies

### 🚀 Quick Start

#### Requirements

- Python 3.8 or higher
- An MCP server to test

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/MCPForge-Pro.git
cd MCPForge-Pro

# No installation needed - pure Python!
python mcpforge_pro.py --help
```

#### Basic Usage

```bash
# Discover server capabilities
python mcpforge_pro.py discover --server "python your_mcp_server.py"

# Test a specific tool
python mcpforge_pro.py test --server "python your_mcp_server.py" \
    --tool "search" --params '{"query": "test"}'

# Run performance benchmark
python mcpforge_pro.py benchmark --server "python your_mcp_server.py" \
    --tool "search" -n 100

# Diagnose server issues
python mcpforge_pro.py diagnose --server "python your_mcp_server.py"

# Trace call chain
python mcpforge_pro.py trace --server "python your_mcp_server.py" \
    --operations operations.json
```

### 📖 Detailed Usage

#### 1. Server Discovery

Discover all capabilities of an MCP server:

```bash
python mcpforge_pro.py discover -s "python server.py" -o report.json
```

Output includes:
- List of available tools with schemas
- Available resources with MIME types
- Supported prompts
- Protocol capabilities

#### 2. Tool Testing

Test individual tools with specific parameters:

```bash
python mcpforge_pro.py test \
    -s "python server.py" \
    -t "calculate" \
    -p '{"a": 10, "b": 20, "operation": "add"}'
```

#### 3. Performance Benchmarking

Run comprehensive performance tests:

```bash
python mcpforge_pro.py benchmark \
    -s "python server.py" \
    -t "search" \
    -n 100 \
    -o benchmark.json
```

Metrics collected:
- Average latency
- Min/Max latency
- P50, P95, P99 percentiles
- Success rate
- Error details

#### 4. Call Tracing

Trace complete call chains for debugging:

```bash
# Create operations file
cat > operations.json << 'EOF'
[
  {"method": "initialize", "params": {...}},
  {"method": "tools/list", "params": {}},
  {"method": "tools/call", "params": {"name": "echo", ...}}
]
EOF

# Run trace
python mcpforge_pro.py trace -s "python server.py" -ops operations.json
```

#### 5. Smart Diagnostics

Automatically detect and report issues:

```bash
python mcpforge_pro.py diagnose -s "python server.py"
```

Checks include:
- Protocol compliance
- Response format validation
- Performance bottlenecks
- Error handling
- Schema validation

### 💡 Design Philosophy

MCPForge-Pro is built with the following principles:

1. **Zero Dependencies** - No external packages to install or maintain
2. **Protocol Compliance** - Strict adherence to MCP specification
3. **Developer Experience** - Clear output, helpful error messages
4. **Extensibility** - Easy to add new test scenarios
5. **Automation Ready** - JSON output for CI/CD integration

### 📦 Project Structure

```
MCPForge-Pro/
├── mcpforge_pro.py          # Main CLI tool
├── test_mcpforge_pro.py     # Test suite
├── examples/
│   ├── demo_server.py       # Demo MCP server
│   └── trace_operations.json # Sample operations
├── requirements.txt         # Python version requirements
├── LICENSE                  # MIT License
└── README.md               # Documentation
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## <a name="简体中文"></a> 🎉 简体中文

### 项目介绍

**MCPForge-Pro** 是一款专为调试、测试和分析 MCP (Model Context Protocol) 服务器而设计的综合 CLI 工具。它为开发者提供强大的功能，确保 MCP 实现符合协议规范、性能优良且稳定可靠。

### ✨ 核心特性

- 🔍 **服务器发现** - 自动发现并编录服务器能力、工具、资源和提示词
- 🧪 **工具测试** - 使用自定义参数测试单个工具并验证响应
- 📊 **性能基准测试** - 运行全面的基准测试，包含延迟百分位数 (P50, P95, P99)
- 🔍 **调用追踪** - 追踪并记录完整的调用链，用于调试复杂工作流
- 🔧 **智能诊断** - 自动检测协议问题、性能瓶颈和兼容性问题
- 📝 **报告生成** - 导出详细的 JSON 报告以供进一步分析
- 🚀 **零依赖** - 纯 Python 3.8+ 实现，无任何外部依赖

### 🚀 快速开始

#### 环境要求

- Python 3.8 或更高版本
- 一个待测试的 MCP 服务器

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/MCPForge-Pro.git
cd MCPForge-Pro

# 无需安装 - 纯 Python！
python mcpforge_pro.py --help
```

#### 基本用法

```bash
# 发现服务器能力
python mcpforge_pro.py discover --server "python your_mcp_server.py"

# 测试特定工具
python mcpforge_pro.py test --server "python your_mcp_server.py" \
    --tool "search" --params '{"query": "test"}'

# 运行性能基准测试
python mcpforge_pro.py benchmark --server "python your_mcp_server.py" \
    --tool "search" -n 100

# 诊断服务器问题
python mcpforge_pro.py diagnose --server "python your_mcp_server.py"

# 追踪调用链
python mcpforge_pro.py trace --server "python your_mcp_server.py" \
    --operations operations.json
```

### 📖 详细使用指南

#### 1. 服务器发现

发现 MCP 服务器的所有能力：

```bash
python mcpforge_pro.py discover -s "python server.py" -o report.json
```

输出包括：
- 可用工具列表及其 schema
- 可用资源及其 MIME 类型
- 支持的提示词
- 协议能力

#### 2. 工具测试

使用特定参数测试单个工具：

```bash
python mcpforge_pro.py test \
    -s "python server.py" \
    -t "calculate" \
    -p '{"a": 10, "b": 20, "operation": "add"}'
```

#### 3. 性能基准测试

运行全面的性能测试：

```bash
python mcpforge_pro.py benchmark \
    -s "python server.py" \
    -t "search" \
    -n 100 \
    -o benchmark.json
```

收集的指标：
- 平均延迟
- 最小/最大延迟
- P50, P95, P99 百分位数
- 成功率
- 错误详情

#### 4. 调用追踪

追踪完整的调用链以进行调试：

```bash
# 创建操作文件
cat > operations.json << 'EOF'
[
  {"method": "initialize", "params": {...}},
  {"method": "tools/list", "params": {}},
  {"method": "tools/call", "params": {"name": "echo", ...}}
]
EOF

# 运行追踪
python mcpforge_pro.py trace -s "python server.py" -ops operations.json
```

#### 5. 智能诊断

自动检测并报告问题：

```bash
python mcpforge_pro.py diagnose -s "python server.py"
```

检查项包括：
- 协议合规性
- 响应格式验证
- 性能瓶颈
- 错误处理
- Schema 验证

### 💡 设计思路

MCPForge-Pro 遵循以下设计原则：

1. **零依赖** - 无需安装或维护外部包
2. **协议合规** - 严格遵守 MCP 规范
3. **开发者体验** - 清晰的输出，有用的错误信息
4. **可扩展性** - 易于添加新的测试场景
5. **自动化就绪** - JSON 输出便于 CI/CD 集成

### 📦 项目结构

```
MCPForge-Pro/
├── mcpforge_pro.py          # 主 CLI 工具
├── test_mcpforge_pro.py     # 测试套件
├── examples/
│   ├── demo_server.py       # 演示 MCP 服务器
│   └── trace_operations.json # 示例操作
├── requirements.txt         # Python 版本要求
├── LICENSE                  # MIT 许可证
└── README.md               # 文档
```

### 🤝 贡献指南

欢迎贡献！请随时提交 issue 和 pull request。

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 许可证 - 详情请参见 [LICENSE](LICENSE) 文件。

---

## <a name="繁體中文"></a> 🎉 繁體中文

### 專案介紹

**MCPForge-Pro** 是一款專為偵錯、測試和分析 MCP (Model Context Protocol) 伺服器而設計的綜合 CLI 工具。它為開發者提供強大的功能，確保 MCP 實作符合協議規範、效能優良且穩定可靠。

### ✨ 核心特性

- 🔍 **伺服器發現** - 自動發現並編錄伺服器能力、工具、資源和提示詞
- 🧪 **工具測試** - 使用自訂參數測試單個工具並驗證回應
- 📊 **效能基準測試** - 執行全面的基準測試，包含延遲百分位數 (P50, P95, P99)
- 🔍 **呼叫追蹤** - 追蹤並記錄完整的呼叫鏈，用於偵錯複雜工作流程
- 🔧 **智慧診斷** - 自動偵測協議問題、效能瓶頸和相容性問題
- 📝 **報告產生** - 匯出詳細的 JSON 報告以供進一步分析
- 🚀 **零依賴** - 純 Python 3.8+ 實作，無任何外部依賴

### 🚀 快速開始

#### 環境要求

- Python 3.8 或更高版本
- 一個待測試的 MCP 伺服器

#### 安裝

```bash
# 複製儲存庫
git clone https://github.com/gitstq/MCPForge-Pro.git
cd MCPForge-Pro

# 無需安裝 - 純 Python！
python mcpforge_pro.py --help
```

#### 基本用法

```bash
# 發現伺服器能力
python mcpforge_pro.py discover --server "python your_mcp_server.py"

# 測試特定工具
python mcpforge_pro.py test --server "python your_mcp_server.py" \
    --tool "search" --params '{"query": "test"}'

# 執行效能基準測試
python mcpforge_pro.py benchmark --server "python your_mcp_server.py" \
    --tool "search" -n 100

# 診斷伺服器問題
python mcpforge_pro.py diagnose --server "python your_mcp_server.py"

# 追蹤呼叫鏈
python mcpforge_pro.py trace --server "python your_mcp_server.py" \
    --operations operations.json
```

### 📖 詳細使用指南

#### 1. 伺服器發現

發現 MCP 伺服器的所有能力：

```bash
python mcpforge_pro.py discover -s "python server.py" -o report.json
```

輸出包括：
- 可用工具列表及其 schema
- 可用資源及其 MIME 類型
- 支援的提示詞
- 協議能力

#### 2. 工具測試

使用特定參數測試單個工具：

```bash
python mcpforge_pro.py test \
    -s "python server.py" \
    -t "calculate" \
    -p '{"a": 10, "b": 20, "operation": "add"}'
```

#### 3. 效能基準測試

執行全面的效能測試：

```bash
python mcpforge_pro.py benchmark \
    -s "python server.py" \
    -t "search" \
    -n 100 \
    -o benchmark.json
```

收集的指標：
- 平均延遲
- 最小/最大延遲
- P50, P95, P99 百分位數
- 成功率
- 錯誤詳情

#### 4. 呼叫追蹤

追蹤完整的呼叫鏈以進行偵錯：

```bash
# 建立操作檔案
cat > operations.json << 'EOF'
[
  {"method": "initialize", "params": {...}},
  {"method": "tools/list", "params": {}},
  {"method": "tools/call", "params": {"name": "echo", ...}}
]
EOF

# 執行追蹤
python mcpforge_pro.py trace -s "python server.py" -ops operations.json
```

#### 5. 智慧診斷

自動偵測並報告問題：

```bash
python mcpforge_pro.py diagnose -s "python server.py"
```

檢查項目包括：
- 協議合規性
- 回應格式驗證
- 效能瓶頸
- 錯誤處理
- Schema 驗證

### 💡 設計理念

MCPForge-Pro 遵循以下設計原則：

1. **零依賴** - 無需安裝或維護外部套件
2. **協議合規** - 嚴格遵守 MCP 規範
3. **開發者體驗** - 清晰的輸出，有用的錯誤訊息
4. **可擴展性** - 易於新增測試情境
5. **自動化就緒** - JSON 輸出便於 CI/CD 整合

### 📦 專案結構

```
MCPForge-Pro/
├── mcpforge_pro.py          # 主 CLI 工具
├── test_mcpforge_pro.py     # 測試套件
├── examples/
│   ├── demo_server.py       # 演示 MCP 伺服器
│   └── trace_operations.json # 範例操作
├── requirements.txt         # Python 版本要求
├── LICENSE                  # MIT 授權
└── README.md               # 文件
```

### 🤝 貢獻指南

歡迎貢獻！請隨時提交 issue 和 pull request。

1. Fork 本儲存庫
2. 建立功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

### 📄 開源協議

本專案採用 MIT 授權 - 詳情請參見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ by gitstq**

[⭐ Star this repo](https://github.com/gitstq/MCPForge-Pro) | [🐛 Report Issue](https://github.com/gitstq/MCPForge-Pro/issues) | [🤝 Contribute](https://github.com/gitstq/MCPForge-Pro/pulls)

</div>

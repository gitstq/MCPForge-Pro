#!/usr/bin/env python3
"""
MCPForge-Pro 🔧
Advanced MCP Server Debug, Test & Analysis Engine
高级MCP服务器调试测试分析引擎

A comprehensive CLI tool for debugging, testing, and analyzing MCP (Model Context Protocol) servers.
Features: server discovery, capability testing, performance benchmarking, call tracing, and diagnostics.

Author: gitstq
License: MIT
"""

import asyncio
import json
import sys
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
import argparse
import subprocess
import os
import re


class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"


@dataclass
class MCPRequest:
    """MCP协议请求结构"""
    jsonrpc: str = "2.0"
    id: Union[str, int] = field(default_factory=lambda: str(uuid.uuid4())[:8])
    method: str = ""
    params: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "jsonrpc": self.jsonrpc,
            "id": self.id,
            "method": self.method,
            "params": self.params
        }


@dataclass
class MCPResponse:
    """MCP协议响应结构"""
    jsonrpc: str = "2.0"
    id: Union[str, int] = ""
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None
    timestamp: float = field(default_factory=time.time)
    latency_ms: float = 0.0

    @property
    def is_error(self) -> bool:
        return self.error is not None


@dataclass
class ToolInfo:
    """MCP工具信息"""
    name: str = ""
    description: str = ""
    input_schema: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResourceInfo:
    """MCP资源信息"""
    uri: str = ""
    name: str = ""
    mime_type: str = ""
    description: str = ""


@dataclass
class ServerCapabilities:
    """MCP服务器能力"""
    tools: List[ToolInfo] = field(default_factory=list)
    resources: List[ResourceInfo] = field(default_factory=list)
    prompts: List[Dict[str, Any]] = field(default_factory=list)
    supports_streaming: bool = False
    supports_progress: bool = False


@dataclass
class BenchmarkResult:
    """基准测试结果"""
    tool_name: str = ""
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    avg_latency_ms: float = 0.0
    min_latency_ms: float = float('inf')
    max_latency_ms: float = 0.0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    p99_latency_ms: float = 0.0
    errors: List[str] = field(default_factory=list)


@dataclass
class TraceRecord:
    """调用追踪记录"""
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4())[:12])
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    method: str = ""
    params: Dict[str, Any] = field(default_factory=dict)
    response: Dict[str, Any] = field(default_factory=dict)
    latency_ms: float = 0.0
    error: Optional[str] = None
    stack_trace: List[str] = field(default_factory=list)


@dataclass
class DiagnosticIssue:
    """诊断问题"""
    severity: str = ""  # error, warning, info
    category: str = ""  # protocol, performance, security, compatibility
    message: str = ""
    suggestion: str = ""
    code: str = ""


class MCPClient:
    """MCP协议客户端"""

    def __init__(self, server_command: str, timeout: int = 30):
        self.server_command = server_command
        self.timeout = timeout
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 0
        self.capabilities: ServerCapabilities = ServerCapabilities()
        self.trace_log: List[TraceRecord] = []
        self.initialized = False

    async def start(self) -> bool:
        """启动MCP服务器进程"""
        try:
            self.process = subprocess.Popen(
                self.server_command.split(),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            # 等待服务器启动
            await asyncio.sleep(0.5)
            if self.process.poll() is not None:
                return False
            return True
        except Exception as e:
            print(f"❌ 启动服务器失败: {e}")
            return False

    def stop(self):
        """停止MCP服务器进程"""
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()

    async def send_request(self, method: str, params: Dict[str, Any] = None) -> MCPResponse:
        """发送MCP请求"""
        params = params or {}
        self.request_id += 1

        request = MCPRequest(
            id=self.request_id,
            method=method,
            params=params
        )

        start_time = time.time()
        trace = TraceRecord(
            method=method,
            params=params
        )

        try:
            if not self.process or self.process.poll() is not None:
                raise RuntimeError("MCP server process is not running")

            request_json = json.dumps(request.to_dict()) + "\n"
            self.process.stdin.write(request_json)
            self.process.stdin.flush()

            # 读取响应
            response_line = self.process.stdout.readline()
            if not response_line:
                raise RuntimeError("No response from server")

            response_data = json.loads(response_line.strip())
            latency = (time.time() - start_time) * 1000

            response = MCPResponse(
                id=response_data.get("id", ""),
                result=response_data.get("result"),
                error=response_data.get("error"),
                latency_ms=latency
            )

            # 记录追踪
            trace.response = response_data
            trace.latency_ms = latency
            if response.error:
                trace.error = str(response.error)
            self.trace_log.append(trace)

            return response

        except Exception as e:
            latency = (time.time() - start_time) * 1000
            trace.latency_ms = latency
            trace.error = str(e)
            self.trace_log.append(trace)

            return MCPResponse(
                id=self.request_id,
                error={"code": -1, "message": str(e)},
                latency_ms=latency
            )

    async def initialize(self) -> bool:
        """初始化MCP连接"""
        response = await self.send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "mcpforge-pro", "version": "1.0.0"}
        })

        if not response.is_error and response.result:
            self.initialized = True
            # 获取服务器能力
            await self._fetch_capabilities()
            return True
        return False

    async def _fetch_capabilities(self):
        """获取服务器能力列表"""
        # 获取工具列表
        tools_response = await self.send_request("tools/list")
        if not tools_response.is_error and tools_response.result:
            tools_data = tools_response.result.get("tools", [])
            self.capabilities.tools = [
                ToolInfo(
                    name=t.get("name", ""),
                    description=t.get("description", ""),
                    input_schema=t.get("inputSchema", {})
                ) for t in tools_data
            ]

        # 获取资源列表
        resources_response = await self.send_request("resources/list")
        if not resources_response.is_error and resources_response.result:
            resources_data = resources_response.result.get("resources", [])
            self.capabilities.resources = [
                ResourceInfo(
                    uri=r.get("uri", ""),
                    name=r.get("name", ""),
                    mime_type=r.get("mimeType", ""),
                    description=r.get("description", "")
                ) for r in resources_data
            ]

        # 获取prompts列表
        prompts_response = await self.send_request("prompts/list")
        if not prompts_response.is_error and prompts_response.result:
            self.capabilities.prompts = prompts_response.result.get("prompts", [])


class MCPForgePro:
    """MCPForge-Pro主类"""

    def __init__(self):
        self.client: Optional[MCPClient] = None
        self.results: Dict[str, Any] = {}

    def print_banner(self):
        """打印程序横幅"""
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🔧 MCPForge-Pro                                            ║
║   Advanced MCP Server Debug, Test & Analysis Engine          ║
║   高级MCP服务器调试测试分析引擎                                ║
║                                                              ║
║   Version: 1.0.0  |  Author: gitstq  |  License: MIT        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def log(self, message: str, level: LogLevel = LogLevel.INFO):
        """打印日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        icons = {
            LogLevel.DEBUG: "🔍",
            LogLevel.INFO: "ℹ️",
            LogLevel.WARN: "⚠️",
            LogLevel.ERROR: "❌"
        }
        print(f"[{timestamp}] {icons.get(level, '•')} [{level.value}] {message}")

    async def discover(self, server_command: str) -> Dict[str, Any]:
        """发现MCP服务器能力"""
        self.log(f"🔍 正在发现服务器: {server_command}")

        self.client = MCPClient(server_command)

        if not await self.client.start():
            return {"error": "Failed to start MCP server"}

        try:
            if not await self.client.initialize():
                return {"error": "Failed to initialize MCP connection"}

            result = {
                "server_command": server_command,
                "initialized": True,
                "capabilities": {
                    "tools_count": len(self.client.capabilities.tools),
                    "resources_count": len(self.client.capabilities.resources),
                    "prompts_count": len(self.client.capabilities.prompts),
                    "tools": [
                        {
                            "name": t.name,
                            "description": t.description[:100] + "..." if len(t.description) > 100 else t.description,
                            "schema_fields": list(t.input_schema.get("properties", {}).keys())
                        } for t in self.client.capabilities.tools
                    ],
                    "resources": [
                        {
                            "uri": r.uri,
                            "name": r.name,
                            "mime_type": r.mime_type
                        } for r in self.client.capabilities.resources
                    ]
                }
            }

            self.log(f"✅ 发现完成: {result['capabilities']['tools_count']} 个工具, "
                    f"{result['capabilities']['resources_count']} 个资源")

            return result

        finally:
            self.client.stop()

    async def test_tool(self, server_command: str, tool_name: str,
                        params: Dict[str, Any] = None) -> Dict[str, Any]:
        """测试单个工具"""
        self.log(f"🧪 测试工具: {tool_name}")

        self.client = MCPClient(server_command)

        if not await self.client.start():
            return {"error": "Failed to start MCP server"}

        try:
            if not await self.client.initialize():
                return {"error": "Failed to initialize MCP connection"}

            response = await self.client.send_request("tools/call", {
                "name": tool_name,
                "arguments": params or {}
            })

            result = {
                "tool_name": tool_name,
                "params": params,
                "success": not response.is_error,
                "latency_ms": round(response.latency_ms, 2),
                "result": response.result,
                "error": response.error
            }

            if response.is_error:
                self.log(f"❌ 工具调用失败: {response.error}", LogLevel.ERROR)
            else:
                self.log(f"✅ 工具调用成功, 延迟: {response.latency_ms:.2f}ms")

            return result

        finally:
            self.client.stop()

    async def benchmark(self, server_command: str, tool_name: str,
                        params: Dict[str, Any] = None,
                        iterations: int = 10,
                        concurrency: int = 1) -> BenchmarkResult:
        """基准测试工具性能"""
        self.log(f"📊 开始基准测试: {tool_name} ({iterations} 次调用)")

        self.client = MCPClient(server_command)

        if not await self.client.start():
            return BenchmarkResult(tool_name=tool_name, errors=["Failed to start server"])

        try:
            if not await self.client.initialize():
                return BenchmarkResult(tool_name=tool_name, errors=["Failed to initialize"])

            latencies = []
            errors = []
            successful = 0

            for i in range(iterations):
                response = await self.client.send_request("tools/call", {
                    "name": tool_name,
                    "arguments": params or {}
                })

                if response.is_error:
                    errors.append(f"Iteration {i+1}: {response.error}")
                else:
                    successful += 1
                    latencies.append(response.latency_ms)

                if (i + 1) % 10 == 0:
                    self.log(f"  进度: {i+1}/{iterations}")

            if not latencies:
                return BenchmarkResult(
                    tool_name=tool_name,
                    total_calls=iterations,
                    failed_calls=len(errors),
                    errors=errors
                )

            latencies.sort()
            n = len(latencies)

            result = BenchmarkResult(
                tool_name=tool_name,
                total_calls=iterations,
                successful_calls=successful,
                failed_calls=len(errors),
                avg_latency_ms=round(sum(latencies) / n, 2),
                min_latency_ms=round(min(latencies), 2),
                max_latency_ms=round(max(latencies), 2),
                p50_latency_ms=round(latencies[int(n * 0.5)], 2),
                p95_latency_ms=round(latencies[int(n * 0.95)] if n > 1 else latencies[0], 2),
                p99_latency_ms=round(latencies[int(n * 0.99)] if n > 1 else latencies[0], 2),
                errors=errors[:5]  # 只保留前5个错误
            )

            self.log(f"✅ 基准测试完成:")
            self.log(f"   平均延迟: {result.avg_latency_ms}ms")
            self.log(f"   P95延迟: {result.p95_latency_ms}ms")
            self.log(f"   成功率: {successful}/{iterations} ({successful/iterations*100:.1f}%)")

            return result

        finally:
            self.client.stop()

    async def trace(self, server_command: str, operations: List[Dict[str, Any]]) -> List[TraceRecord]:
        """追踪调用链路"""
        self.log(f"🔍 开始调用链路追踪 ({len(operations)} 个操作)")

        self.client = MCPClient(server_command)

        if not await self.client.start():
            return []

        try:
            if not await self.client.initialize():
                return []

            for op in operations:
                method = op.get("method", "")
                params = op.get("params", {})
                await self.client.send_request(method, params)

            traces = self.client.trace_log

            self.log(f"✅ 追踪完成, 记录了 {len(traces)} 条调用")

            return traces

        finally:
            self.client.stop()

    async def diagnose(self, server_command: str) -> List[DiagnosticIssue]:
        """诊断服务器问题"""
        self.log("🔍 开始诊断MCP服务器...")

        issues = []
        self.client = MCPClient(server_command, timeout=10)

        # 测试1: 服务器启动
        if not await self.client.start():
            issues.append(DiagnosticIssue(
                severity="error",
                category="protocol",
                message="无法启动MCP服务器进程",
                suggestion="检查命令是否正确，确保服务器程序存在且可执行",
                code="SERVER_START_FAILED"
            ))
            return issues

        try:
            # 测试2: 初始化
            init_response = await self.client.send_request("initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "mcpforge-pro", "version": "1.0.0"}
            })

            if init_response.is_error:
                issues.append(DiagnosticIssue(
                    severity="error",
                    category="protocol",
                    message=f"初始化失败: {init_response.error}",
                    suggestion="检查服务器是否正确实现了initialize方法",
                    code="INIT_FAILED"
                ))
            elif init_response.latency_ms > 5000:
                issues.append(DiagnosticIssue(
                    severity="warning",
                    category="performance",
                    message=f"初始化响应过慢: {init_response.latency_ms:.0f}ms",
                    suggestion="考虑优化服务器启动性能",
                    code="SLOW_INIT"
                ))

            # 测试3: 获取能力列表
            tools_response = await self.client.send_request("tools/list")
            if tools_response.is_error:
                issues.append(DiagnosticIssue(
                    severity="warning",
                    category="protocol",
                    message="无法获取工具列表",
                    suggestion="检查服务器是否正确实现了tools/list方法",
                    code="TOOLS_LIST_FAILED"
                ))

            # 测试4: 测试每个工具
            if not tools_response.is_error and tools_response.result:
                tools = tools_response.result.get("tools", [])
                for tool in tools[:3]:  # 只测试前3个工具
                    tool_name = tool.get("name", "")
                    schema = tool.get("inputSchema", {})
                    required = schema.get("required", [])
                    properties = schema.get("properties", {})

                    # 构建测试参数
                    test_params = {}
                    for prop_name, prop_info in properties.items():
                        prop_type = prop_info.get("type", "string")
                        if prop_type == "string":
                            test_params[prop_name] = "test"
                        elif prop_type == "number":
                            test_params[prop_name] = 1
                        elif prop_type == "boolean":
                            test_params[prop_name] = True
                        elif prop_type == "array":
                            test_params[prop_name] = []
                        elif prop_type == "object":
                            test_params[prop_name] = {}

                    tool_response = await self.client.send_request("tools/call", {
                        "name": tool_name,
                        "arguments": test_params
                    })

                    if tool_response.is_error:
                        error_msg = str(tool_response.error)
                        if "required" in error_msg.lower():
                            issues.append(DiagnosticIssue(
                                severity="info",
                                category="compatibility",
                                message=f"工具 '{tool_name}' 需要特定参数",
                                suggestion=f"检查工具参数要求: {required}",
                                code="TOOL_REQUIRES_PARAMS"
                            ))

            # 测试5: 检查响应格式
            if init_response.result:
                if "protocolVersion" not in init_response.result:
                    issues.append(DiagnosticIssue(
                        severity="warning",
                        category="protocol",
                        message="初始化响应缺少protocolVersion字段",
                        suggestion="确保响应符合MCP协议规范",
                        code="MISSING_PROTOCOL_VERSION"
                    ))

            # 测试6: 检查错误处理
            error_response = await self.client.send_request("nonexistent_method")
            if not error_response.is_error:
                issues.append(DiagnosticIssue(
                    severity="warning",
                    category="protocol",
                    message="服务器对不存在的方法未返回错误",
                    suggestion="确保服务器正确处理未知方法调用",
                    code="MISSING_ERROR_HANDLING"
                ))

        except Exception as e:
            issues.append(DiagnosticIssue(
                severity="error",
                category="protocol",
                message=f"诊断过程中发生异常: {str(e)}",
                suggestion="检查服务器稳定性",
                code="DIAGNOSIS_EXCEPTION"
            ))

        finally:
            self.client.stop()

        if not issues:
            self.log("✅ 诊断完成: 未发现明显问题")
        else:
            self.log(f"⚠️ 诊断完成: 发现 {len(issues)} 个问题")
            for issue in issues:
                icon = "❌" if issue.severity == "error" else "⚠️" if issue.severity == "warning" else "ℹ️"
                self.log(f"{icon} [{issue.code}] {issue.message}")

        return issues

    def generate_report(self, output_path: str):
        """生成测试报告"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "tool": "MCPForge-Pro",
            "version": "1.0.0",
            "results": self.results
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)

        self.log(f"📄 报告已保存: {output_path}")


async def main():
    parser = argparse.ArgumentParser(
        description="MCPForge-Pro - Advanced MCP Server Debug, Test & Analysis Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 发现服务器能力
  python mcpforge_pro.py discover --server "python server.py"

  # 测试特定工具
  python mcpforge_pro.py test --server "python server.py" --tool "search"

  # 基准测试
  python mcpforge_pro.py benchmark --server "python server.py" --tool "search" -n 50

  # 诊断问题
  python mcpforge_pro.py diagnose --server "python server.py"

  # 追踪调用
  python mcpforge_pro.py trace --server "python server.py" --operations ops.json
        """
    )

    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # discover命令
    discover_parser = subparsers.add_parser("discover", help="发现MCP服务器能力")
    discover_parser.add_argument("--server", "-s", required=True, help="MCP服务器启动命令")
    discover_parser.add_argument("--output", "-o", help="输出JSON文件路径")

    # test命令
    test_parser = subparsers.add_parser("test", help="测试工具调用")
    test_parser.add_argument("--server", "-s", required=True, help="MCP服务器启动命令")
    test_parser.add_argument("--tool", "-t", required=True, help="工具名称")
    test_parser.add_argument("--params", "-p", help="工具参数(JSON格式)")
    test_parser.add_argument("--output", "-o", help="输出JSON文件路径")

    # benchmark命令
    benchmark_parser = subparsers.add_parser("benchmark", help="性能基准测试")
    benchmark_parser.add_argument("--server", "-s", required=True, help="MCP服务器启动命令")
    benchmark_parser.add_argument("--tool", "-t", required=True, help="工具名称")
    benchmark_parser.add_argument("--params", "-p", help="工具参数(JSON格式)")
    benchmark_parser.add_argument("-n", type=int, default=10, help="调用次数 (默认: 10)")
    benchmark_parser.add_argument("--output", "-o", help="输出JSON文件路径")

    # trace命令
    trace_parser = subparsers.add_parser("trace", help="调用链路追踪")
    trace_parser.add_argument("--server", "-s", required=True, help="MCP服务器启动命令")
    trace_parser.add_argument("--operations", "-ops", required=True, help="操作列表JSON文件")
    trace_parser.add_argument("--output", "-o", help="输出JSON文件路径")

    # diagnose命令
    diagnose_parser = subparsers.add_parser("diagnose", help="诊断服务器问题")
    diagnose_parser.add_argument("--server", "-s", required=True, help="MCP服务器启动命令")
    diagnose_parser.add_argument("--output", "-o", help="输出JSON文件路径")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    forge = MCPForgePro()
    forge.print_banner()

    if args.command == "discover":
        result = await forge.discover(args.server)
        forge.results["discover"] = result

        if args.output:
            forge.generate_report(args.output)

    elif args.command == "test":
        params = json.loads(args.params) if args.params else {}
        result = await forge.test_tool(args.server, args.tool, params)
        forge.results["test"] = result

        if args.output:
            forge.generate_report(args.output)

    elif args.command == "benchmark":
        params = json.loads(args.params) if args.params else {}
        result = await forge.benchmark(args.server, args.tool, params, args.n)
        forge.results["benchmark"] = asdict(result)

        if args.output:
            forge.generate_report(args.output)

    elif args.command == "trace":
        with open(args.operations, 'r') as f:
            operations = json.load(f)
        traces = await forge.trace(args.server, operations)
        forge.results["trace"] = [asdict(t) for t in traces]

        if args.output:
            forge.generate_report(args.output)

    elif args.command == "diagnose":
        issues = await forge.diagnose(args.server)
        forge.results["diagnose"] = [asdict(i) for i in issues]

        if args.output:
            forge.generate_report(args.output)


if __name__ == "__main__":
    asyncio.run(main())

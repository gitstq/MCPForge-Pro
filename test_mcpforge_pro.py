#!/usr/bin/env python3
"""
MCPForge-Pro Test Suite
测试套件 - 验证MCPForge-Pro核心功能

运行方式:
    python test_mcpforge_pro.py
"""

import asyncio
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcpforge_pro import (
    MCPForgePro, MCPClient, MCPRequest, MCPResponse,
    ToolInfo, BenchmarkResult, TraceRecord, DiagnosticIssue,
    LogLevel
)


class TestMCPForgePro:
    """测试类"""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.forge = MCPForgePro()

    def assert_true(self, condition: bool, message: str):
        """断言为真"""
        if condition:
            self.passed += 1
            print(f"  ✅ {message}")
        else:
            self.failed += 1
            print(f"  ❌ {message}")

    def assert_equal(self, actual, expected, message: str):
        """断言相等"""
        if actual == expected:
            self.passed += 1
            print(f"  ✅ {message}")
        else:
            self.failed += 1
            print(f"  ❌ {message}")
            print(f"     Expected: {expected}")
            print(f"     Actual: {actual}")

    def test_mcp_request(self):
        """测试MCP请求创建"""
        print("\n🧪 测试 MCPRequest")

        request = MCPRequest(method="test", params={"key": "value"})
        self.assert_equal(request.method, "test", "请求方法正确")
        self.assert_equal(request.params["key"], "value", "请求参数正确")
        self.assert_equal(request.jsonrpc, "2.0", "JSON-RPC版本正确")
        self.assert_true(len(request.id) > 0, "请求ID已生成")

        request_dict = request.to_dict()
        self.assert_equal(request_dict["method"], "test", "to_dict方法正确")

    def test_mcp_response(self):
        """测试MCP响应"""
        print("\n🧪 测试 MCPResponse")

        response = MCPResponse(
            id="123",
            result={"data": "test"},
            latency_ms=100.5
        )
        self.assert_equal(response.id, "123", "响应ID正确")
        self.assert_equal(response.result["data"], "test", "响应结果正确")
        self.assert_equal(response.latency_ms, 100.5, "响应延迟正确")
        self.assert_true(not response.is_error, "成功响应标记正确")

        error_response = MCPResponse(
            id="456",
            error={"code": -1, "message": "error"}
        )
        self.assert_true(error_response.is_error, "错误响应标记正确")

    def test_tool_info(self):
        """测试工具信息"""
        print("\n🧪 测试 ToolInfo")

        tool = ToolInfo(
            name="test_tool",
            description="A test tool",
            input_schema={
                "type": "object",
                "properties": {"input": {"type": "string"}}
            }
        )
        self.assert_equal(tool.name, "test_tool", "工具名称正确")
        self.assert_equal(tool.description, "A test tool", "工具描述正确")
        self.assert_true("properties" in tool.input_schema, "工具schema正确")

    def test_benchmark_result(self):
        """测试基准测试结果"""
        print("\n🧪 测试 BenchmarkResult")

        result = BenchmarkResult(
            tool_name="test",
            total_calls=100,
            successful_calls=95,
            failed_calls=5,
            avg_latency_ms=50.0,
            min_latency_ms=10.0,
            max_latency_ms=100.0,
            p95_latency_ms=80.0
        )
        self.assert_equal(result.tool_name, "test", "工具名称正确")
        self.assert_equal(result.total_calls, 100, "总调用数正确")
        self.assert_equal(result.successful_calls, 95, "成功调用数正确")
        success_rate = (result.successful_calls / result.total_calls) * 100
        self.assert_equal(success_rate, 95.0, "成功率正确")

    def test_trace_record(self):
        """测试追踪记录"""
        print("\n🧪 测试 TraceRecord")

        trace = TraceRecord(
            method="test_method",
            params={"key": "value"},
            latency_ms=25.5
        )
        self.assert_equal(trace.method, "test_method", "追踪方法正确")
        self.assert_equal(trace.latency_ms, 25.5, "追踪延迟正确")
        self.assert_true(len(trace.trace_id) > 0, "追踪ID已生成")
        self.assert_true(len(trace.timestamp) > 0, "时间戳已生成")

    def test_diagnostic_issue(self):
        """测试诊断问题"""
        print("\n🧪 测试 DiagnosticIssue")

        issue = DiagnosticIssue(
            severity="error",
            category="protocol",
            message="Test error",
            suggestion="Fix it",
            code="TEST_ERROR"
        )
        self.assert_equal(issue.severity, "error", "严重级别正确")
        self.assert_equal(issue.category, "protocol", "类别正确")
        self.assert_equal(issue.code, "TEST_ERROR", "错误代码正确")

    def test_log_level(self):
        """测试日志级别"""
        print("\n🧪 测试 LogLevel")

        self.assert_equal(LogLevel.DEBUG.value, "DEBUG", "DEBUG级别正确")
        self.assert_equal(LogLevel.INFO.value, "INFO", "INFO级别正确")
        self.assert_equal(LogLevel.WARN.value, "WARN", "WARN级别正确")
        self.assert_equal(LogLevel.ERROR.value, "ERROR", "ERROR级别正确")

    async def test_client_creation(self):
        """测试客户端创建"""
        print("\n🧪 测试 MCPClient 创建")

        client = MCPClient("echo test", timeout=30)
        self.assert_equal(client.server_command, "echo test", "服务器命令正确")
        self.assert_equal(client.timeout, 30, "超时设置正确")
        self.assert_equal(client.initialized, False, "初始状态正确")

    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*60)
        print("🚀 MCPForge-Pro 测试套件")
        print("="*60)

        # 运行同步测试
        self.test_mcp_request()
        self.test_mcp_response()
        self.test_tool_info()
        self.test_benchmark_result()
        self.test_trace_record()
        self.test_diagnostic_issue()
        self.test_log_level()

        # 运行异步测试
        asyncio.run(self.test_client_creation())

        # 打印结果
        print("\n" + "="*60)
        print("📊 测试结果")
        print("="*60)
        print(f"✅ 通过: {self.passed}")
        print(f"❌ 失败: {self.failed}")
        print(f"📈 总计: {self.passed + self.failed}")

        if self.failed == 0:
            print("\n🎉 所有测试通过!")
            return 0
        else:
            print(f"\n⚠️ {self.failed} 个测试失败")
            return 1


def main():
    """主函数"""
    tester = TestMCPForgePro()
    exit_code = tester.run_all_tests()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

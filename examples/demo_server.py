#!/usr/bin/env python3
"""
MCPForge-Pro Demo Server
演示用MCP服务器 - 用于测试MCPForge-Pro功能

这是一个简单的MCP服务器实现，展示了MCP协议的基本功能。
可用于测试MCPForge-Pro的各种功能。

运行方式:
    python demo_server.py

然后在另一个终端运行:
    python ../mcpforge_pro.py discover --server "python demo_server.py"
"""

import sys
import json


def send_response(response: dict):
    """发送JSON-RPC响应"""
    print(json.dumps(response), flush=True)


def handle_initialize(params: dict) -> dict:
    """处理initialize请求"""
    return {
        "protocolVersion": "2024-11-05",
        "capabilities": {
            "tools": {},
            "resources": {},
            "prompts": {}
        },
        "serverInfo": {
            "name": "demo-server",
            "version": "1.0.0"
        }
    }


def handle_tools_list(params: dict) -> dict:
    """处理tools/list请求"""
    return {
        "tools": [
            {
                "name": "echo",
                "description": "Echo back the input message",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "Message to echo"
                        }
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "calculate",
                "description": "Perform basic arithmetic operations",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "a": {
                            "type": "number",
                            "description": "First operand"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second operand"
                        },
                        "operation": {
                            "type": "string",
                            "enum": ["add", "subtract", "multiply", "divide"],
                            "description": "Operation to perform"
                        }
                    },
                    "required": ["a", "b", "operation"]
                }
            },
            {
                "name": "get_time",
                "description": "Get current server time",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]
    }


def handle_tools_call(params: dict) -> dict:
    """处理tools/call请求"""
    import time
    from datetime import datetime

    tool_name = params.get("name", "")
    arguments = params.get("arguments", {})

    # 模拟处理延迟
    time.sleep(0.05)

    if tool_name == "echo":
        message = arguments.get("message", "")
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Echo: {message}"
                }
            ]
        }

    elif tool_name == "calculate":
        a = arguments.get("a", 0)
        b = arguments.get("b", 0)
        operation = arguments.get("operation", "")

        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                raise ValueError("Cannot divide by zero")
            result = a / b
        else:
            raise ValueError(f"Unknown operation: {operation}")

        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Result: {result}"
                }
            ]
        }

    elif tool_name == "get_time":
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Current time: {datetime.now().isoformat()}"
                }
            ]
        }

    else:
        raise ValueError(f"Unknown tool: {tool_name}")


def handle_resources_list(params: dict) -> dict:
    """处理resources/list请求"""
    return {
        "resources": [
            {
                "uri": "demo://readme",
                "name": "README",
                "mimeType": "text/plain",
                "description": "Demo server readme"
            },
            {
                "uri": "demo://config",
                "name": "Configuration",
                "mimeType": "application/json",
                "description": "Server configuration"
            }
        ]
    }


def handle_prompts_list(params: dict) -> dict:
    """处理prompts/list请求"""
    return {
        "prompts": [
            {
                "name": "greeting",
                "description": "A friendly greeting prompt"
            }
        ]
    }


def main():
    """主循环"""
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            request = json.loads(line.strip())
            request_id = request.get("id")
            method = request.get("method", "")
            params = request.get("params", {})

            try:
                if method == "initialize":
                    result = handle_initialize(params)
                elif method == "tools/list":
                    result = handle_tools_list(params)
                elif method == "tools/call":
                    result = handle_tools_call(params)
                elif method == "resources/list":
                    result = handle_resources_list(params)
                elif method == "prompts/list":
                    result = handle_prompts_list(params)
                else:
                    send_response({
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}"
                        }
                    })
                    continue

                send_response({
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": result
                })

            except Exception as e:
                send_response({
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                })

        except json.JSONDecodeError:
            send_response({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32700,
                    "message": "Parse error"
                }
            })
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()

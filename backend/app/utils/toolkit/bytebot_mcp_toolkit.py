from camel.toolkits import BaseToolkit, FunctionTool, MCPToolkit
from app.component.environment import env
from app.service.task import Agents
from app.utils.toolkit.abstract_toolkit import AbstractToolkit


class BytebotMCPToolkit(BaseToolkit, AbstractToolkit):
    agent_name: str = Agents.developer_agent

    def __init__(self, api_task_id: str, timeout: float | None = None):
        super().__init__(timeout)
        self.api_task_id = api_task_id
        base_url = env("BYTEBOT_BASE_URL", "http://127.0.0.1:9990")
        self._mcp_toolkit = MCPToolkit(
            config_dict={
                "mcpServers": {
                    "bytebot-computer-use": {
                        "type": "sse",
                        "url": f"{base_url}/mcp",
                    }
                }
            },
            timeout=timeout or 180,
        )

    async def connect(self):
        await self._mcp_toolkit.connect()

    async def disconnect(self):
        await self._mcp_toolkit.disconnect()

    def get_tools(self) -> list[FunctionTool]:
        return self._mcp_toolkit.get_tools()

    @classmethod
    async def get_can_use_tools(cls, api_task_id: str) -> list[FunctionTool]:
        if env("BYTEBOT_BASE_URL") is None:
            return []
        toolkit = cls(api_task_id)
        await toolkit.connect()
        tools: list[FunctionTool] = []
        for tool in toolkit.get_tools():
            setattr(tool, "_toolkit_name", cls.__name__)
            tools.append(tool)
        return tools

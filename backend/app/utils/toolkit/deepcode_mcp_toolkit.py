from camel.toolkits import BaseToolkit, FunctionTool, MCPToolkit
from app.component.environment import env
from app.service.task import Agents
from app.utils.toolkit.abstract_toolkit import AbstractToolkit


class DeepCodeMCPToolkit(BaseToolkit, AbstractToolkit):
    agent_name: str = Agents.developer_agent

    def __init__(self, api_task_id: str, timeout: float | None = None):
        super().__init__(timeout)
        self.api_task_id = api_task_id
        server_url = env("DEEPCODE_SERVER_URL")
        if server_url:
            config = {"mcpServers": {"deepcode": {"type": "sse", "url": f"{server_url}"}}}
        else:
            # Fallback: try to launch via command if provided
            cmd = env("DEEPCODE_SERVER_CMD")
            if not cmd:
                config = {"mcpServers": {}}
            else:
                args = cmd.split(" ")
                config = {"mcpServers": {"deepcode": {"command": args[0], "args": args[1:]}}}
        self._mcp_toolkit = MCPToolkit(config_dict=config, timeout=timeout or 180)

    async def connect(self):
        await self._mcp_toolkit.connect()

    async def disconnect(self):
        await self._mcp_toolkit.disconnect()

    def get_tools(self) -> list[FunctionTool]:
        return self._mcp_toolkit.get_tools()

    @classmethod
    async def get_can_use_tools(cls, api_task_id: str) -> list[FunctionTool]:
        toolkit = cls(api_task_id)
        await toolkit.connect()
        tools: list[FunctionTool] = []
        for tool in toolkit.get_tools():
            setattr(tool, "_toolkit_name", cls.__name__)
            tools.append(tool)
        return tools

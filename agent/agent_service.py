from smolagents import ToolCallingAgent, CodeAgent
from agent.model_config import create_model
from instructions import main_instruction
from tools.tool_loader import build_agent_tools


class AgentService:
    def __init__(self, machine_manager):
        self.machine_manager = machine_manager
        self.model = create_model()
        self.agent = None
        self.rebuild_agent()

    def rebuild_agent(self):
        tools = build_agent_tools(self.machine_manager)
        device_names = self.machine_manager.list_names()

        dynamic_instructions = (
            f"{main_instruction}\n\n"
            f"Execution mode: {self.machine_manager.mode}\n"
            f"Configured devices: {', '.join(device_names) if device_names else 'None'}"
        )

        self.agent = ToolCallingAgent(
            tools=tools,
            model=self.model,
            instructions=dynamic_instructions,
            max_steps=8,
        )

        # self.agent = CodeAgent(
        #     tools=tools,
        #     model=self.model,
        #     instructions=dynamic_instructions,
        #     max_steps=8,
        #     verbosity_level=2,
        # )

    def run_prompt(self, prompt: str) -> str:
        if not self.agent:
            self.rebuild_agent()
        answer = self.agent.run(prompt)
        return str(answer)
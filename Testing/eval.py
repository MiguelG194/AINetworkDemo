from smolagents import ToolCallingAgent, LiteLLMModel, tool

from connections.mock_machine import MockMachine
# from connections.ssh_manager import SSHManager

from tools.eval_host_tools import create_host_tools

def main():
    # 1. Configure the model
    model = LiteLLMModel(
        model_id="ollama_chat/qwen2.5-coder:3b",
        api_base="http://localhost:11434",
        temperature=0.1,
        num_ctx=8192,
    )

    # 2. Configure the machine
    machine1 = MockMachine()
    machine2 = MockMachine()

    hosts = {
        "host-a": machine1,
        "host-b": machine2
    }

    # For real SSH testing, use:
    # machine = SSHManager(configs)
    # 3. Load tools
    # tools = create_host_tools(machine, "host-a")

    @tool
    def get_available_hosts() -> list[str]:
        """
        Use this tool to find out what hosts are configured on the network
        """
        res = []
        for host in hosts.keys():
            res.append(host)

        return res

    @tool
    def ping_host(from_host: str, to_host: str) -> str:
        """
        Test network connectivity from one registered host to another.

        Args:
            to_host: Hostname of the destination machine.
            from_host: Hostname of the source machine.

            the names will be in the form: host-x
        """
        if hosts.get(from_host) is None:
            return "This is not a valid source host"

        if hosts.get(to_host) is None:
            return "This is not a valid destination host"

        dest_host_ip = hosts[to_host].get_ip()

        src_machine = hosts[from_host]
        
        result = src_machine.execute_command(from_host, f"ping -c 5 {dest_host_ip}")

        return result["output"]

    # 4. Create the agent
    agent = ToolCallingAgent(
        tools=[get_available_hosts, ping_host],
        model=model,
        instructions="""
        You are a network troubleshooting assistant.

        Use the ReAct approach:
        1. Reason about what information you need.
        2. Use tools to gather that information.
        3. Observe tool results.
        4. Continue investigating until you can answer.

        Always verify hostnames using get_available_hosts.
        Never assume user-provided hostnames or IP addresses are correct.
        Never invent tool results or network configurations.
        Base your conclusions on information returned by tools.

        Provide a concise summary of your investigation and findings.
        """,
        max_steps=10,
    )

    # 5. Ask the agent to use every tool
    task = """
    You are testing your available network troubleshooting tools.

    from host b, ping host a
    """

    result = agent.run(task)

    print("\n========== AGENT FINAL RESPONSE ==========\n")
    print(result)


if __name__ == "__main__":
    main()
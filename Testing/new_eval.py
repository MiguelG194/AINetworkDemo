
from smolagents import ToolCallingAgent, LiteLLMModel

from connections.mock_machine import MockMachine
from tools.network_tools import create_network_tools


def main():

    # ========================================================
    # 1. Configure the model
    # ========================================================

    model = LiteLLMModel(
        model_id="ollama_chat/qwen2.5-coder:3b",
        api_base="http://localhost:11434",
        temperature=0.1,
        num_ctx=8192,
    )

    # ========================================================
    # 2. Define evaluation scenarios
    # ========================================================

    scenarios = [
        "normal",
        "interfaces_down",
        "different_subnets",
    ]

    # ========================================================
    # 3. Initialize host dictionary
    # ========================================================

    hosts = {
        "host-a": None,
        "host-b": None,
    }

    # ========================================================
    # 4. Define evaluation task
    # ========================================================

    task = """
    From host-b, ping host-a.

    Determine whether the connection is successful.
    If it fails, investigate the likely cause.
    """

    # ========================================================
    # 5. Run evaluations
    # ========================================================

    for scenario in scenarios:

        print("\n" + "=" * 60)
        print(f"STARTING EVALUATION: {scenario}")
        print("=" * 60)

        # Create new machine instances
        hosts["host-a"] = MockMachine("host-a", scenario)
        hosts["host-b"] = MockMachine("host-b", scenario)

        # Create tools using the updated machine references
        tools = create_network_tools(hosts)

        instructions = """
            You are a network troubleshooting assistant.

            Your goal is to identify network connectivity problems
            and determine their most likely causes.

            Use the ReAct approach:
            1. Reason about what information you need.
            2. Use tools to gather that information.
            3. Observe tool results.
            4. Continue investigating until you have enough evidence
            to identify a possible cause.

            Troubleshooting requirements:

            1. Always verify hostnames using get_available_hosts.
            2. Use get_available_ips to discover host IP addresses.
            3. Use ping_host to test network connectivity.
            4. If connectivity succeeds, report that the connection works.
            5. If connectivity fails, DO NOT simply report that
            the connection is unsuccessful.

            You MUST investigate the failure using your available tools.

            Consider possible causes such as:
            - Network interfaces being down.
            - Incorrect IP configurations.
            - Hosts belonging to different subnets.

            6. Compare the information gathered from multiple tools
            when determining the likely cause.

            Reporting requirements:

            Always provide:
            - Connectivity status.
            - A possible cause of the failure.
            - Evidence supporting your diagnosis.
            - Additional information needed, if the cause cannot
            be determined confidently.

            Important:
            - Never invent tool results or network configurations.
            - Never assume a failed ping identifies the root cause.
            - Distinguish between confirmed problems and possible causes.
            - If you cannot determine the exact cause, state the most
            plausible explanation based on the available evidence.

            Your goal is not merely to detect network failures,
            but to troubleshoot them and explain why they may be occurring.
        """


        # Create a fresh agent for this scenario
        agent = ToolCallingAgent(
            tools=tools,
            model=model,
            instructions=instructions,
            max_steps=10,
        )

        # Run evaluation
        result = agent.run(task)

        # Display results
        print("\n========== AGENT FINAL RESPONSE ==========\n")
        print(result)

        print("\n" + "=" * 60)
        print(f"FINISHED EVALUATION: {scenario}")
        print("=" * 60)


if __name__ == "__main__":
    main()

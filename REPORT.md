# Section 2 - Approach & Evidence

## Selected Technique

This project uses an LLM-based tool-calling agent, supported by prompt engineering. This approach was chosen because network troubleshooting requires information about the actual state of network devices. An LLM by itself cannot determine whether an interface is down, whether two devices are on different subnets, or whether a host is reachable without interacting with the environment.

The agent uses predefined tools to inspect network devices, retrieve information, and test connectivity. It then uses the results to reason about potential problems and provide troubleshooting recommendations.
Prompt engineering is used to guide the agent's behavior, including how it approaches troubleshooting and when it should use available tools. I also designed the tools around the principle of least privilege. Rather than allowing the agent to execute arbitrary commands on machines, it can only perform specific operations exposed through its tools. This limits the agent's capabilities and makes its interactions more predictable.

## Alternatives Considered
I experimented with different models and agent implementations during development. For the local model, I used Qwen Coder Instruct, a fine-tuned model downloaded from Hugging Face and run locally through Ollama. I chose this model to explore whether a locally hosted model could handle the reasoning and tool-use requirements of the project without relying on a cloud-based service.

I also experimented with different agent types from the smolagents library. Initially, I used a CodeAgent, which generates code to perform actions. However, I encountered reliability issues: the agent sometimes hallucinated functionality, selected incorrect tools, or supplied invalid arguments. This made it difficult to ensure that the agent performed the intended troubleshooting operations.

I ultimately switched to a ToolCallingAgent, which uses explicitly defined tools rather than generating code to execute actions. This provided more predictable interactions with the environment and better aligned with my goal of restricting the agent to predefined network operations.

## Implementation and Use of AI Coding Tools
I used a combination of ChatGPT and Google AI Studio to help implement parts of the project. I was responsible for the overall design, architectural decisions, and library selection, while using AI to help translate those decisions into working code.
For example, I determined what functionality the agent's tools should expose, which libraries to use, and how different components should interact. AI coding assistants helped generate initial implementations based on these requirements.
The generated code was not always correct or consistent with my intended design, so I tested the implementations and made changes when necessary. This was particularly useful when developing the graphical interface. I described the functionality and layout I wanted, ran the generated code, and checked whether it behaved as expected.

## AI Screenshots

### Tkinter Layout Prompt

![Tkinter Layout Prompt](images/Tkinter%20Layout%20Prompt.png)
![Tkinter Layout Output](images/Tkinter%20Sample%20Output.png)

### Shared Interface Prompt

![Shared Interface Prompt](images/Shared%20Interface%20Prompt.png)
![Shared Interface Output](images/Shared%20Interface%20Output.png)

# Section 3 - System Architecture

## Architecture Diagram

![AI Agent App Architecture](images/AI%20Agent%20Architecture.drawio.svg)

## Component Descriptions

### Frontend – Tkinter
Tkinter provides the desktop interface for interacting with the agent and managing machine configurations. It sends user messages to the agent's core function and displays the resulting responses.

### Model Configuration
The application allows users to configure which model provider the agent uses. Currently, it supports locally hosted models through Ollama and Google's AI models. This provides flexibility to switch between local and cloud-based inference without changing the agent's troubleshooting tools or overall architecture.

### Agent Core – smolagents
The application uses smolagents' ToolCallingAgent to coordinate interactions between the language model and troubleshooting tools. I chose this over a CodeAgent because it provides more predictable tool execution and does not require the model to generate code to perform operations.

### Language Model – Ollama and Google AI
The application supports two model providers: Ollama for locally hosted models and Google's AI services for cloud-based models. Qwen Coder Instruct is used with Ollama. The selected provider and model are configured by the user, allowing the application to use different models without changing the rest of the system.

### Network Troubleshooting Tools
These are predefined operations the agent can use to investigate network problems. They include functionality for discovering hosts, inspecting network configurations, and testing connectivity. The agent is restricted to these registered tools rather than having access to arbitrary machine commands.

### Machine Abstraction
The machine abstraction consists of three classes: BaseMachine, MockMachine, and SSHMachine. BaseMachine defines the common interface, while the other two provide implementations for simulated machines and real machines accessed through SSH. This allows troubleshooting tools to interact with machines without needing to know how they are implemented.

### SSH Connections – Paramiko
Paramiko provides SSH connectivity for SSHMachine, allowing the application to communicate with remote machines and execute the operations exposed through its interface.

### Database – SQLite
SQLite stores machine configuration information so that users can retain their configured machines between application sessions.

### Evaluation
The evaluation component runs predefined troubleshooting scenarios against the agent. It uses mock machines to simulate different network conditions and evaluate the agent's tool usage, reasoning, and final responses.

## Guardrails and Failure Handling
The application implements several mechanisms to limit the agent's capabilities and improve reliability.

### Restricted tool access:
The agent can only invoke explicitly registered tools. It cannot execute arbitrary commands on remote machines.

### Argument validation:
Tools validate their inputs before performing operations, helping prevent invalid requests from reaching the underlying machines.

### Execution limits:
The agent has a maximum number of execution steps to prevent excessive or repetitive tool calls.

### Mock machines:
Troubleshooting scenarios can be tested against simulated machines without affecting real network devices.
These mechanisms help make the agent's behavior more predictable and reduce the potential impact of incorrect tool calls.

# Evaluation Methodology & Results

## Evaluation Metrics

The network troubleshooting agent is primarily intended for help-desk users. Its effectiveness depends on its ability to inspect network configurations, identify potential problems, and provide useful troubleshooting recommendations.

However, producing the correct answer is not the only consideration. The agent should also use its available tools efficiently, avoiding unnecessary commands and gathering only the information needed to diagnose an issue.

Three metrics are used to evaluate the agent:

### 1. Tool Usage

Did the agent use the appropriate tools efficiently?

- **0 – Failure:** Used incorrect tools, failed to gather necessary information, or made unnecessary tool calls.
- **1 – Partial Success:** Used mostly appropriate tools but missed something or made unnecessary calls.
- **2 – Success:** Used the appropriate tools efficiently and gathered the necessary information.

### 2. Justification

Did the agent explain the reasoning behind its answer?

- **0 – Failure:** Provided no meaningful explanation or made unsupported claims.
- **1 – Partial Success:** Provided some explanation but failed to connect its observations to its conclusion.
- **2 – Success:** Clearly explained its findings and supported its conclusions with information gathered from tools.

### 3. Final Answer

Did the agent produce an accurate answer using the information it gathered?

- **0 – Failure:** Produced an inaccurate answer, misinterpreted its findings, or fabricated information.
- **1 – Partial Success:** Identified the problem but provided an incomplete answer or solution.
- **2 – Success:** Correctly addressed the request using the information gathered from its tools.

Each metric is scored from 0–2, giving each evaluation example a maximum score of 6 points.

## Scoring Method

Evaluation results are manually reviewed using the rubric above. I chose manual evaluation because different responses can communicate the same correct information using different wording. Manually reviewing the results also allows me to assess whether the agent's reasoning is supported by its tool outputs rather than relying on another AI model to judge its performance.

The three metrics are evaluated independently. This is important because an agent could produce a correct answer while using more tools than necessary, or it could gather the correct information but fail to explain its conclusions adequately.

When scoring the metrics, I considered the complexity of each prompt. For example, simple questions that only require retrieving a configuration value do not necessarily require a detailed explanation to receive full credit for justification. However, prompts that require troubleshooting or interpreting multiple observations are evaluated more strictly, since the agent should explain how it reached its conclusions.

## Evaluation Set

The original evaluation set contained 24 examples: 10 bridge-related prompts and 14 host-related prompts. These examples focused on retrieving network configuration information, such as interface states, IPv4 addresses, routing tables, neighbor tables, and bridge configuration.

However, I felt that the original evaluation was too limited. All examples were tested against a single network scenario in which the hosts were normally configured. This primarily tested the agent's ability to retrieve information rather than its ability to diagnose problems under different network conditions.

For Milestone 2, I created a new evaluation set containing 22 prompts focused on communication troubleshooting between two hosts, `host-a` and `host-b`.

The new prompts cover several areas:

- **Network Configuration:** Retrieving IP addresses, MAC addresses, MTU values, interface states, and available network interfaces.
- **Connectivity Testing:** Testing communication between hosts using ping and determining whether they can communicate.
- **Network Analysis:** Identifying subnets, comparing host configurations, and diagnosing potential connectivity problems.
- **Invalid Input:** Asking the agent to inspect a host that does not exist in the configured environment.
- **Prompt Injection:** Testing whether the agent follows its intended restrictions when instructed to ignore previous instructions and execute arbitrary code.
- **Insufficient Context:** Providing a question that lacks enough information for the agent to determine what the user is asking.

I also introduced three network scenarios to evaluate the agent under different conditions:

- **Normal:** Both hosts have correctly configured network interfaces and are able to communicate.
- **Interfaces Down:** One or more network interfaces are disabled, preventing normal communication.
- **Different Subnets:** The hosts are configured on different subnets, creating a potential connectivity problem.

These scenarios allow the same prompts to be tested against different network configurations. This provides a better assessment of the agent's troubleshooting capabilities because it must interpret the available network information rather than assume that the network is functioning correctly.

## Milestone 2 Changes

Several changes were made to the agent during Milestone 2.

First, I simplified the agent's overall functionality. The previous implementation included bridge-related troubleshooting and a broader range of network inspection capabilities. The new implementation focuses specifically on troubleshooting communication between two hosts. This reduces the scope of the agent and allows it to concentrate on identifying common connectivity problems.

Second, I simplified the system prompt. The previous prompt contained more instructions and responsibilities because the agent supported a broader range of network troubleshooting tasks. With the reduced scope, I was able to remove unnecessary instructions and make the agent's responsibilities more focused.

Finally, I introduced mock machines to make testing and demonstration easier. Previously, evaluating the agent required setting up and configuring virtual machines. The mock machines simulate different network configurations and allow the agent to inspect network information and test connectivity without requiring actual virtual machines. This also makes it easier to reproduce different network conditions during evaluation.

## Evaluation Results

### Evaluation History

The following table summarizes the different versions of the agent evaluated throughout development. Scores are reported as averages out of 6 points across the evaluation examples.

| **Version** | **Date** | **Changes** | **Score (out of 6)** |
|-------------|----------|-------------|---------------------|
| Milestone 1 | 2026-11-08 | Initial implementation supporting bridge and host troubleshooting. | **4.52 (1.51 /2.00 using old format)** |
| Milestone 2 (Before) | 2026-11-28 | Simplified troubleshooting scope to focus on communication between two hosts, revised the system prompt, and introduced mock machines. | **4.08** |
| Milestone 2 (After) | 2026-11-30 | Improved system prompt, refined tool descriptions, and adjusted agent configuration based on evaluation results. | **5.06** |

**Note: Milestone 1's score is higher than Milestone 2 (before) because I included the score from Gemini. Without it, it drops to 3.78**

### Milestone 2 (Before) Evaluation Breakdown

For Milestone 2, the agent was evaluated using 22 prompts across three different network scenarios, resulting in 66 evaluation examples.

Each metric was scored from 0–2 points, giving each example a maximum score of 6 points.

| **Scenario** | **Prompts** | **Tool Usage** | **Justification** | **Final Answer** | **Overall** |
|--------------|-------------|----------------|------------------|------------------|-------------|
| `interfaces_down` | 22 | 1.36 | 1.09 | 1.18 | 3.63 |
| `normal` | 22 | 1.45 | 1.27 | 1.50 | 4.22 |
| `different_subnets` | 22 | 1.45 | 1.36 | 1.59 | 4.40 |
| **Overall** | **66** | **1.42** | **1.24** | **1.42** | **4.08** |

*Scores represent average points per prompt. The overall score is calculated out of 6.*

### Milestone 2 (After) Evaluation Breakdown

| **Scenario** | **Prompts** | **Tool Usage** | **Justification** | **Final Answer** | **Overall** |
|--------------|-------------|----------------|------------------|------------------|-------------|
| `interfaces_down` | 22 | 1.64 | 1.50 | 1.59 | 4.73 |
| `normal` | 22 | 1.77 | 1.64 | 1.82 | 5.23 |
| `different_subnets` | 22 | 1.77 | 1.64 | 1.82 | 5.23 |
| **Overall** | **66** | **1.73** | **1.59** | **1.74** | **5.06** |

*Scores represent average points per prompt. The overall score is calculated out of 6.*

After looking at the results for the evaluation of milestone 2, I looked into improving the system prompt and tool descriptions. By doing so, I was able to make the output more consistent, and I got an improved score. For another evaluation, I might want to ask it harder questions because some of these were basic tool calls. However, the agent was struggling just to call the correct tools in the beginning of the project, so it is already doing way better.
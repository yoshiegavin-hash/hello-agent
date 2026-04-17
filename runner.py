import re
from agent.assistant import TravelAssistant
from tools import available_tools
from prompts import AGENT_SYSTEM_PROMPT


def run_assistant(user_input, max_iterations=5, display=True):
    """
    运行旅行助手的主函数

    Args:
        user_input: 用户输入的问题
        max_iterations: 最大循环次数
        display: 是否显示对话历史

    Returns:
        tuple: (最终答案, 完整的对话历史)
    """
    from agent.parser import parse_action

    assistant = TravelAssistant()
    assistant.add_user_message(user_input)

    if display:
        print(f"👤 用户输入: {user_input}")
        print("="*50)

    for i in range(max_iterations):
        if display:
            print(f"\n🔄 循环 {i+1}/{max_iterations}")

        full_prompt = "\n".join(assistant.prompt_history)
        llm_output = assistant.llm.generate(full_prompt, AGENT_SYSTEM_PROMPT)

        match = re.search(
            r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)',
            llm_output, re.DOTALL
        )
        if match:
            truncated = match.group(1).strip()
            if truncated != llm_output.strip():
                llm_output = truncated
                print("⚠️ 已截断多余的 Thought-Action 对")

        assistant.add_assistant_message(llm_output)

        if display:
            print(f"🤖 模型输出:\n{llm_output}")

        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            observation = "错误: 未能解析到 Action 字段。请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
            observation_str = f"Observation: {observation}"
            print(f"{observation_str}\n" + "="*40)
            assistant.prompt_history.append(observation_str)
            continue

        action_str = action_match.group(1).strip()
        tool_name, kwargs = parse_action(action_str)

        if tool_name == "finish":
            final_answer = kwargs.get("answer", "任务完成")
            if display:
                print(f"🎉 任务完成!")
                print(f"📋 最终答案: {final_answer}")
            return final_answer, assistant.prompt_history

        if tool_name in available_tools:
            if display:
                print(f"🛠️  调用工具: {tool_name}({kwargs})")
            observation = available_tools[tool_name](**kwargs)
        else:
            observation = f"错误：未定义的工具 '{tool_name}'"

        if display:
            print(f"📊 观察结果: {observation}")
            print("="*50)

        assistant.add_observation(observation)

    timeout_answer = "抱歉，经过多次尝试仍未完成您的请求。请尝试简化您的问题或稍后重试。"
    if display:
        print(f"⏰ 达到最大循环次数: {timeout_answer}")

    return timeout_answer, assistant.prompt_history

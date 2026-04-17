from llm_client import OpenAICompatibleClient
from config import ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, ANTHROPIC_MODEL


class TravelAssistant:
    """
    智能旅行助手类
    """
    def __init__(self):
        self.llm = OpenAICompatibleClient(
            model=ANTHROPIC_MODEL,
            api_key=ANTHROPIC_API_KEY,
            base_url=ANTHROPIC_BASE_URL
        )
        self.prompt_history = []

    def reset(self):
        """重置对话历史"""
        self.prompt_history = []

    def add_user_message(self, message: str):
        """添加用户消息到历史"""
        self.prompt_history.append(f"用户请求: {message}")

    def add_assistant_message(self, message: str):
        """添加助手消息到历史"""
        self.prompt_history.append(message)

    def add_observation(self, observation: str):
        """添加观察结果到历史"""
        self.prompt_history.append(f"Observation: {observation}")


print("[OK] Assistant class defined!")

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from runner import run_assistant
from agent.display import display_conversation


def test_basic_example():
    """测试北京天气+景点推荐的示例"""
    print("🚀 开始测试北京天气+景点推荐示例")
    user_input = "你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。"

    final_answer, history = run_assistant(user_input, display=True)

    print("\n" + "="*60)
    print("📊 测试完成!")
    print("="*60)
    print(f"最终答案: {final_answer}")

    display_conversation(history)

    return final_answer, history


if __name__ == "__main__":
    final_answer, history = test_basic_example()

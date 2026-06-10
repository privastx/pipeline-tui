import re

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from tools import TOOLS
from config import LLM_ENDPOINT


def strip_thinking(content: str) -> str:
    """Remove <think>...</think> blocks from model output."""
    if not content:
        return content
    cleaned = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
    cleaned = re.sub(r'<thinking>.*?</thinking>', '', content, flags=re.DOTALL)
    return cleaned.strip()


def create_llm():
    return ChatOpenAI(
        model="planner",
        api_key="not-needed",
        base_url=LLM_ENDPOINT,
        temperature=0,
    )


def ask(question: str) -> str:
    llm = create_llm()
    messages = [HumanMessage(content=question)]

    for _ in range(5):
        response = llm.bind_tools(TOOLS).invoke(messages)

        if response.tool_calls:
            call = response.tool_calls[0]
            tool_name = call["name"]
            tool_args = call["args"]

            # Execute the tool
            tool_map = {t.name: t for t in TOOLS}
            tool_instance = tool_map.get(tool_name)
            if tool_instance:
                result = tool_instance.invoke(tool_args)
                messages.append(response)
                messages.append(ToolMessage(content=result, tool_call_id=call["id"]))
            else:
                messages.append(response)
                messages.append(ToolMessage(
                    content=f"Unknown tool: {tool_name}",
                    tool_call_id=call["id"],
                ))
        else:
            return strip_thinking(response.content)

    return "Sorry, I couldn't find an answer after multiple attempts."
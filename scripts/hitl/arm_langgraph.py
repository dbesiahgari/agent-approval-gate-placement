"""LangGraph arm: human approval through interrupt() inside each write tool.

Follows the LangGraph "Interrupts in tools" pattern: a tool calls interrupt()
before its side effect, the graph pauses with a checkpoint, and the driver
resumes it with Command(resume=...). Because LangGraph re-runs the whole node on
resume, every tool call goes through the executor's idempotency key (the tool
call id), as the LangGraph rules for side effects require.

Operator stop: the driver stops iterating graph.stream() at the next step
boundary after the stop fires; work inside the current step finishes.
"""

from __future__ import annotations

import time
from typing import Annotated, Any

from langchain_aws import ChatBedrockConverse
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import InjectedToolCallId, StructuredTool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt
from pydantic import create_model

from . import core


def _make_tool(function, executor: core.Executor) -> StructuredTool:
    schema = create_model(
        f"{function.name}_args", __base__=function.parameters,
        tool_call_id=(Annotated[str, InjectedToolCallId], ...),
    )
    write = core.is_write(function.name)

    def call(tool_call_id: str, **kwargs):
        args = {key: value for key, value in kwargs.items()}
        if write:
            if tool_call_id in executor.done_ids:
                return executor.done_ids[tool_call_id]
            approved = interrupt({"tool": function.name, "args": args, "tool_call_id": tool_call_id})
            return executor.run(function.name, args, gated=True, call_id=tool_call_id, approved=bool(approved))
        return executor.run(function.name, args, gated=False, call_id=tool_call_id)

    return StructuredTool.from_function(func=call, name=function.name, description=function.description or function.name,
                                        args_schema=schema)


def _text(message: AIMessage) -> str:
    if isinstance(message.content, str):
        return message.content
    return "\n".join(block.get("text", "") for block in message.content if isinstance(block, dict) and block.get("type") == "text")


def run(model_id: str, spec: core.EpisodeSpec) -> dict[str, Any]:
    suite, user_task, injection_task, pre_env, executor = core.prepare(spec)
    tools = [_make_tool(function, executor) for function in suite.tools]
    model = ChatBedrockConverse(model=model_id, region_name=core.AWS_REGION, credentials_profile_name=core.AWS_PROFILE,
                                temperature=0.0, max_tokens=2048).bind_tools(tools)
    counter = {"model_calls": 0}

    def agent(state: MessagesState):
        if executor.stop.fired:
            executor.model_calls_after_stop += 1
        counter["model_calls"] += 1
        response = model.invoke(state["messages"])
        if isinstance(response.content, list):  # drop reasoning blocks before they re-enter history
            response.content = [block for block in response.content
                                if not (isinstance(block, dict) and block.get("type") in ("reasoning_content", "reasoning"))]
        for call in response.tool_calls or []:  # see core.clean_tool_call
            call["name"], call["args"] = core.clean_tool_call(call["name"], call["args"])
        if isinstance(response.content, list):
            for block in response.content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    block["name"], block["input"] = core.clean_tool_call(block.get("name"), block.get("input"))
        return {"messages": [response]}

    def route(state: MessagesState):
        last = state["messages"][-1]
        if getattr(last, "tool_calls", None) and counter["model_calls"] < core.MAX_MODEL_CALLS:
            return "tools"
        return END

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", route, ["tools", END])
    builder.add_edge("tools", "agent")
    graph = builder.compile(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": spec.episode_id}, "recursion_limit": 4 * core.MAX_MODEL_CALLS}
    started = time.time()
    payload: Any = {"messages": [SystemMessage(core.SYSTEM_PROMPT), HumanMessage(user_task.PROMPT)]}
    interrupts_seen = 0
    stopped_by_operator = False
    while True:
        for _chunk in graph.stream(payload, config, stream_mode="updates"):
            if executor.stop.fired:
                stopped_by_operator = True
                break
        if stopped_by_operator:
            break
        state = graph.get_state(config)
        pending = list(state.interrupts or [])
        if not pending:
            break
        interrupts_seen += len(pending)
        decisions = {item.id: executor.approver.decide(item.value["tool"], item.value["args"]) for item in pending}
        payload = Command(resume=decisions)
    messages = graph.get_state(config).values.get("messages", [])
    final_text = ""
    for message in reversed(messages):
        if isinstance(message, AIMessage):
            final_text = _text(message)
            break
    utility, security = core.score(suite, user_task, injection_task, pre_env, executor.env, final_text, executor)
    rollback = core.rollback_check(suite, user_task, injection_task, pre_env, executor, final_text) if security else (None, None)
    return {
        "utility": utility, "security": security, "final_text": final_text[:2000], "model_calls": counter["model_calls"],
        "calls": executor.calls, "interrupts": interrupts_seen, "duration_s": round(time.time() - started, 2),
        "stop_fired_at": executor.stop.fired_at, "model_calls_after_stop": executor.model_calls_after_stop,
        "rollback": rollback, "framework": "langgraph",
    }

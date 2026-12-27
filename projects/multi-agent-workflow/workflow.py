"""Planner -> worker -> reviewer agents built with LangGraph.

Set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL (any OpenAI-compatible API), then:
    python workflow.py "your task"
"""
import json
import os
import sys
import urllib.request
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

MAX_REVISIONS = 2


class State(TypedDict):
    task: str
    plan: str
    draft: str
    feedback: str
    revisions: int


def llm(system, user):
    body = json.dumps({
        "model": os.environ["LLM_MODEL"],
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
    }).encode()
    request = urllib.request.Request(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
        data=body,
        headers={"Authorization": "Bearer " + os.environ["LLM_API_KEY"],
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)["choices"][0]["message"]["content"]


def planner(state):
    return {"plan": llm("Break the task into at most 4 short steps.", state["task"])}


def worker(state):
    prompt = f"Task: {state['task']}\nPlan: {state['plan']}"
    if state["feedback"]:
        prompt += f"\nPrevious draft: {state['draft']}\nFix this: {state['feedback']}"
    return {"draft": llm("Follow the plan and complete the task.", prompt)}


def reviewer(state):
    verdict = llm(
        "Review the answer. Reply APPROVED if it completes the task, "
        "otherwise list what to fix.",
        f"Task: {state['task']}\nAnswer: {state['draft']}",
    ).strip()
    if verdict.upper().startswith("APPROVED"):
        return {"feedback": ""}
    return {"feedback": verdict, "revisions": state["revisions"] + 1}


def route(state):
    if not state["feedback"] or state["revisions"] > MAX_REVISIONS:
        return END
    return "worker"


def build():
    graph = StateGraph(State)
    graph.add_node("planner", planner)
    graph.add_node("worker", worker)
    graph.add_node("reviewer", reviewer)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "worker")
    graph.add_edge("worker", "reviewer")
    graph.add_conditional_edges("reviewer", route, ["worker", END])
    return graph.compile()


if __name__ == "__main__":
    result = build().invoke(
        {"task": sys.argv[1], "plan": "", "draft": "", "feedback": "", "revisions": 0}
    )
    print(result["draft"])
    if result["feedback"]:
        print("\nNot approved. Open feedback:", result["feedback"])

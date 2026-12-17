# 1. fastapi.py와 gradio 수정
# 2. gradio에서 3번 탭 생성 후 전체 파이프라인 생성 <- 탭1, 2에 쓰였던 걸 한 화면에 만듦
# 3. post /pipeline 탭3 데이터를 받아서 4_graph.py로 보내기
# 4. 4_graph 작성 -> LangGraph 예제: 주간 회의 도우미
# 5. 노드 만들기(입력 검증, 회의 정보/문구 생성 > 회의록 요약 > 규칙 > 최종 Markdown 조합) 


# from typing import TypedDict
# from langgraph.graph import END, START, StateGraph
# from db import save_meeting


# class MeetingState(TypedDict):
#     title: str
#     people: str
#     notes: str
#     error: str
#     meeting_info: str
#     summary: str
#     actions: str
#     result: str

# def validate_input(state: MeetingState) -> MeetingState:
#     title = (state.get("title") or "").strip()
#     notes = (state.get("notes") or "").strip()
#     if not title:
#         return {**state, "error": "제목을 입력하세요."}
#     if not notes:
#         return {**state, "error": "회의록이 비어 있습니다."}
#     return {**state, "error": ""}

# def create_meeting(state: MeetingState) -> MeetingState:
#     title = state["title"].strip()
#     names = [p.strip() for p in (state.get("people") or "").split(",") if p.strip()]
#     meeting_info = (f"### 회의 생성됨\n"
#             f"- 제목: {title}\n"
#             f"- 참가자: {','.join(names) or '(없음)'}")
#     return {**state, "meeting_info": meeting_info}

# def summarize_notes(state: MeetingState) -> MeetingState:
#     lines = [ln.strip() for ln in state["notes"].splitlines() if ln.strip()]
#     summary = f"발화 {len(lines)}줄 / 앞부분: {lines[0][:50] if lines else ''}"
#     return {**state, "summary": summary}

# def extract_actions(state: MeetingState) -> MeetingState:
#     keywords = ("예정", "할", "todo", "해야", "담당")
#     found = []
#     for line in state["notes"].splitlines():
#         text = line.strip()
#         if text and any(k in text.lower() for k in keywords):
#             found.append(f"- {text}")
#     actions = "\n".join(found) if found else "- (추출된 액션 없음)"
#     return {**state, "actions": actions}

# def compose_result(state: MeetingState) -> MeetingState:
#     if state.get("error"):
#         return {**state, "result": f"### 오류\n{state['error']}"}
#     result = (
#         "### 회의 파이프라인 결과\n\n"
#         f"1. 회의 정보\n{state['meeting_info']}\n\n"
#         f"2. 요약\n{state['summary']}\n\n"
#         f"3. 액션 아이템\n{state['actions']}"
#     )
#     return {**state, "result": result}

# def route_after_validation(state: MeetingState) -> str:
#     return "error" if state.get("error") else "ok"

# def route_after_compose(state: MeetingState) -> str:
#     return "error" if state.get("error") else "save"

# def save_to_db(state: MeetingState) -> MeetingState:
#     meeting_id = save_meeting(
#         title = state["title"].strip(),
#         people = (state.get("people") or "").strip(),
#         notes = state["notes"],
#         summary= state["summary"],
#         actions = state["actions"],
#         result = state["result"]
#     )
#     result = state["result"] + f"\n\nDB 저장됨 - meeting_id: {meeting_id}"
#     return {**state, "result": result}

# def build_meeting_graph():
#     graph = StateGraph(MeetingState)

# meeting_app = build_meeting_graph()

# def run_meeting_pipeline(title: str, people: str, notes: str) -> str:
#     final_state = meeting_app.invoke(

#     )







# 11/12 코드
# LangGraph 예제: 주가 회의 도우미
# Node1: 입력 검증
# Node2: 회의 정보 / 문구 생성
# Node3: 회의록 요약
# Node4: 규칙
# Node5: 최종 Markdown 조합
from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from db import save_meeting
from asr import transcribe_file


class MeetingState(TypedDict):
    title: str
    people: str
    notes: str
    error: str
    meeting_info: str
    summary: str
    actions: str
    result: str
    meeting_id: int
    audio_path: str
    audio_rms: float
    audio_peak: float
    asr_mode: str
    transcript: str
    asr_detail: str



def _inital_state(title:str, people:str, notes:str="", audio_path:str="") -> MeetingState:
    return{
        "title": title,
        "people":people,
        "notes": notes,
        "error": "",
        "meeting_info": "",
        "summary": "",
        "actions": "",
        "result": "",
        "meeting_id": 0,
        "audio_path": audio_path or "",
        "audio_rms": 0.0,
        "audio_peak": 0.0,
        "asr_mode": "",
        "transcript": "",
        "asr_detail": ""
    }


def validate_input(state: MeetingState) -> MeetingState:
    title = (state.get("title") or "").strip()
    notes = (state.get("notes") or "").strip()
    if not title:
        return {**state, "error": "제목을 입력하세요."}
    if not notes:
        return {**state, "error": "회의록이 비어 있습니다."}
    return {**state, "error": ""}


def create_meeting(state: MeetingState) -> MeetingState:
    title = state["title"].strip()
    names = [p.strip() for p in (state.get("people") or "").split(",") if p.strip()]
    meeting_info = (f"### 회의 생성됨\n"
                    f"- 제목: {title}\n"
                    f"- 참가자: {','.join(names) or '(없음)'}")
    return {**state, "meeting_info": meeting_info}


def summarize_notes(state: MeetingState) -> MeetingState:
    lines = [ln.strip() for ln in state["notes"].splitlines() if ln.strip()]
    summary = f"발화 {len(lines)}줄 / 앞부분: {lines[0][:50] if lines else ''}"
    return {**state, "summary": summary}

def extract_actions(state: MeetingState) -> MeetingState:
    keywords = ("예정", "할", "todo", "해야", "담당")
    found = []
    for line in state["notes"].splitlines():
        text = line.strip()
        if text and any(k in text.lower() for k in keywords):
            found.append(f"- {text}")
    actions = "\n".join(found) if found else "- (추출된 액션 없음)"
    return {**state, "actions": actions}

def compose_result(state: MeetingState) -> MeetingState:
    if state.get("error"):
        return {**state, "result": f"### 오류\n{state['error']}"}
    result = (
        "### 회의 파이프라인 결과\n\n"
        f"1. 회의 정보\n{state['meeting_info']}\n\n"
        f"2. 요약\n{state['summary']}\n\n"
        f"3. 액션 아이템\n{state['actions']}"
    )
    return {**state, "result": result}


def route_after_validate(state: MeetingState) -> str:
    return "error" if state.get("error") else "ok"


def route_after_compose(state: MeetingState) -> str:
    return "error" if state.get("error") else "save"


def save_to_db(state: MeetingState) -> MeetingState:
    meeting_id = save_meeting(
        title = state["title"],
        people = (state.get("people") or "").strip(),
        notes = state["notes"],
        summary = state["summary"],
        actions = state["actions"],
        result = state["result"]
    )
    result = state["result"] + f"\n\nDB 저장됨 - meetings.id = {meeting_id}"
    return {**state, "meeting_id": meeting_id, "result": result}

def build_meeting_graph():
    graph = StateGraph(MeetingState)
    graph.add_node("validate", validate_input)
    graph.add_node("create_meeting", create_meeting)
    graph.add_node("summarize", summarize_notes)
    graph.add_node("extract_actions", extract_actions)
    graph.add_node("compose", compose_result)
    graph.add_node("save_to_db", save_to_db)
    
    graph.add_edge(START, "validate")
    graph.add_conditional_edges(
        "validate", route_after_validate, {"ok": "create_meeting", "error": "compose"}
    )
    graph.add_edge("create_meeting", "summarize")
    graph.add_edge("summarize", "extract_actions")
    graph.add_edge("extract_actions", "compose")
    graph.add_conditional_edges("compose", route_after_compose, {"save": "save_to_db", "error": END})
    graph.add_edge("compose", END)
    return graph.compile()

    
meeting_app = build_meeting_graph()


def run_meeting_pipeline(title: str, people: str, notes: str = "", audio_path: str = "") -> dict:
    final_state = meeting_app.invoke(_inital_state(title=title, people=people, notes=notes, audio_path=audio_path))
    return {
        "result": final_state["result"],
        "meeting_id": final_state.get("meeting_id") or 0,
        "asr_mode": final_state.get("asr_mode") or "",
        "transcript": final_state.get("transcript") or "",
        "notes": final_state.get("notes") or "",
        "audio_rms": final_state.get("audio_rms") or 0.0,
    }

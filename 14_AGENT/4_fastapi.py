# 4_gradio에서 내용 입력 -> 생성 버튼 누르면 입력한 것을 받아서 JSON으로 출력하기

# /meeting
# /summarize

# uvicorn 4_fastapi:app --reload --port 8000





# 내가 짠 코드(주석)
# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# class Meeting(BaseModel):
#     title: str
#     participants: list[str]

# class Summary(BaseModel):
#     text: str

# @app.post("/meeting")
# def create_meeting(meeting: Meeting):
#     return {"title": meeting.title, "participants": meeting.participants}

# @app.post("/summarize")
# def summarize(summary: Summary):
#     return {"text": summary.text}



# 수업 시간 코드
# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI(title="회의 관리 API")

# class MeetingRequest(BaseModel):
#     title: str
#     people: str

# class Summaryrequest(BaseModel):
#     text: str

# def make_meeting(title: str, people: str) -> str:
#     title = (title or "").strip()
#     if not title:
#         return "제목을 입력하세요"
#     names = [p.strip() for p in (people or "").split(",") if p.strip()]
#     return (f"### 회의 생성됨\n"
#             f"- 제목: {title}\n"
#             f"- 참가자: {','.join(names) or '(없음)'}")

# def summarize(text: str) -> str:
#     text = (text or "").strip()
#     if not text:
#         return "회의록이 비어 있습니다."
#     lines = [ln for ln in text.splitlines() if ln.strip()]
#     return f"발화 {len(lines)}줄 / 앞부분: {lines[0][:50] if lines else ''}"

# @app.post("/meeting")
# def create_meeting(request: MeetingRequest):
#     return {"result": make_meeting(request.title, request.people)}

# @app.post("/summarize")
# def summarize_meeting(request: Summaryrequest):
#     return {"result": summarize(request.text)}



# 최종 fastapi.py 코드 -> langgraph 예제를 만들기 위함
# from fastapi import FastAPI
# from pydantic import BaseModel
# from contextlib import asynccontextmanager
# from graph import run_meeting_pipeline
# from db import init_db

# # fastapi를 처리하기 전에 먼저 처리됨
# @asynccontextmanager
# async def lifespan(_app: FastAPI):
#     # 데이터베이스 처리
#     init_db()
#     yield


# app = FastAPI(title="회의 관리 API", lifespan=lifespan)

# class MeetingRequest(BaseModel):
#     title: str
#     people: str

# class Summaryrequest(BaseModel):
#     text: str
    
# class PipelineRequest(BaseModel):
#     title: str
#     people: str
#     notes: str
    
    

# def make_meeting(title: str, people: str) -> str:
#     title = (title or "").strip()
#     if not title:
#         return "제목을 입력하세요"
#     names = [p.strip() for p in (people or "").split(",") if p.strip()]
#     return (f"### 회의 생성됨\n"
#             f"- 제목: {title}\n"
#             f"- 참가자: {','.join(names) or '(없음)'}")

# def summarize(text: str) -> str:
#     text = (text or "").strip()
#     if not text:
#         return "회의록이 비어 있습니다."
#     lines = [ln for ln in text.splitlines() if ln.strip()]
#     return f"발화 {len(lines)}줄 / 앞부분: {lines[0][:50] if lines else ''}"

# @app.post("/meeting")
# def create_meeting(request: MeetingRequest):
#     return {"result": make_meeting(request.title, request.people)}

# @app.post("/summarize")
# def summarize_meeting(request: Summaryrequest):
#     return {"result": summarize(request.text)}

# @app.post("/pipeline")
# def run_pipeline(request: PipelineRequest):
#     return {}


# 11/12 코드
# 회의 제목, 참가자 작성 후 생성 버튼 누르면 json으로 출력
# /meeting
# /summarize
# uvicorn 4_fastapi:app -- reload --port 8000
# post /pipeline: Tab3에서 데이터를 받음 > 4_graph.py

import uuid
import shutil
from pathlib import Path
import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from importlib import import_module
from graph import run_meeting_pipeline
from db import (init_db, list_meetings, format_meetings_markdown, get_meeting)
from asr import asr_status, transcribe_file


UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    # yield: 값을 반환한 뒤 함수의 상태를 보존한 채 실행을 잠시 멈춤
    yield

app = FastAPI(title="회의 관리 API", lifespan=lifespan)

class MeetingRequest(BaseModel):
    title: str
    people: str 
    
class SummaryRequest(BaseModel):
    text: str
        
class PipelineRequest(BaseModel):
    title: str
    people: str
    notes: str
    
def make_meeting(title: str, people: str) -> str:
    title = (title or "").strip()
    if not title:
        return "제목을 입력하세요."
    names = [p.strip() for p in (people or "").split(",") if p.strip()]
    return (f"### 회의 생성됨\n"
            f"- 제목: {title}\n"
            f"- 참가자: {','.join(names) or '(없음)'}")

def summarize(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return "회의록이 비어 있습니다."
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return f"발화 {len(lines)}줄 / 앞부분: {lines[0][:50] if lines else ''}"

def _save_upload(file: UploadFile) -> Path:
    suffix = Path(file.filename or "audio.wav").suffix or ".wav"
    # uuid: 데이터를 서로 구분하기 위해 사용하는 고유 식별자
    dest = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    return dest



@app.post("/meeting")
def create_meeting(request:MeetingRequest):
    return {"result": make_meeting(request.title, request.people)}

@app.post("/summarize")
def summarize_meeting(request: SummaryRequest):
    return {"result": summarize(request.text)}   

@app.post("/pipeline")
def run_pipeline(request: PipelineRequest):
    return run_meeting_pipeline(
        title=request.title,
        people=request.people,
        notes=request.notes
    )
    
@app.get("/meetings")
def meetings_list(limit: int=20):
    rows = list_meetings(limit=limit)
    return {
        "items": rows,
        "markdown": format_meetings_markdown(rows),
        "result": format_meetings_markdown(rows)
    }
    
@app.get("/meetings/{meeting_id}")
def meetings_detail(meeting_id: int):
    row = get_meeting(meeting_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"회의 #{meeting_id} 없음")
    detail = format_meetings_markdown(row)
    return {"item": row, "markdown": detail, "result": detail}

@app.get("/asr/status")
def get_asr_status():
    return asr_status()

@app.post("/transcribe")
async def transcribe_only(file: UploadFile = File(...)):
    path = _save_upload(file)
    try:
        tr = transcribe_file(path)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(e)) from e
    return {
        "text": tr.text,
        "mode": tr.mode,
        "rms": tr.rms,
        "peak": tr.peak,
        "skipped_silence": tr.skipped_silence,
        "detail": tr.detail,
        "result": (
            f"### 전사 결과\n\n"
            f"- 모드: `{tr.mode}`\n"
            f"- RMS: `{tr.rms:.4f}` / peak: `{tr.peak:.4f}`\n"
            f"- {tr.detail}\n\n"
            f"```\n{tr.text or '(빈 결과)'}\n```"
        ),
        "markdown": (
            f"### 전사 결과\n\n"
            f"- 모드: `{tr.mode}`\n"
            f"- RMS: `{tr.rms:.4f}` / peak: `{tr.peak:.4f}`\n"
            f"- {tr.detail}\n\n"
            f"```\n{tr.text or '(빈 결과)'}\n```"
        ),
    }

@app.post("/pipeline_audio")
async def run_pipeline_audio(
    title: str = Form(...),
    people: str = Form(""),
    file: UploadFile = File(...)
):
    path = _save_upload(file)
    try:
        tr = transcribe_file(path)
        if not tr.text.strip():
            raise HTTPException(
                status_code=400, detail="음성 인식 결과없음"
            )
        result = run_meeting_pipeline(
            title=title,
            people=people,
            notes=tr.text,
            audio_path=str(path)
        )
        result["transcript"] = tr.text
        result["asr_mode"] = tr.mode
        result["audio_rms"] = tr.rms
        result["audio_peak"] = tr.peak 

        return result
    except Exception:
        raise HTTPException(
            status_code=500, detail="음성 파이프라인 처리 오류"
        )

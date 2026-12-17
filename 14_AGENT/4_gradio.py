# 내가 짠 코드(주석 부분)
# import gradio as gr

# def handle_input(text):
#     return text

# def main():
#     with gr.Blocks() as demo:
#         gr.Markdown("# Gradio Tabs 미니 예제")
#         gr.Markdown("본편의 탭 UI를 아주 작게 축소한 버전입니다.")
        
#         with gr.Tabs():
#             with gr.Tab("1. 회의 생성"):
#                 title = gr.Textbox(label="제목")
#                 participants = gr.Textbox(label="참가자(쉼표로 구분)")
#                 generate_btn = gr.Button("생성")
                
#             with gr.Tab("2. 간단 요약"):
#                 title = gr.Textbox(label="회의록", placeholder="입력하세요.", lines=5)
#                 generate_btn = gr.Button("요약")
                
#     demo.launch()
    
# if __name__ == '__main__':
#     main()




# 수업 시간에 나간 코드
# from turtle import title

# import gradio as gr
# import requests

# API_URL = "http://127.0.0.1:8000"


# with gr.Blocks(title="Gradio Tabs 예제") as demo:
#     gr.Markdown("# Gradio + FastAPI 예제\nFastAPI 서버와 통신하는 Gradio UI입니다.")
    
#     with gr.Tab("1. 회의 생성"):
#         title = gr.Textbox(label="제목", value="주간 회의")
#         people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
#         btn1 = gr.Button("생성", variant="primary")
#         out1 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn1.click()
    
#     with gr.Tab("2. 간단 요약"):
#         raw = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
#         btn2 = gr.Button("요약")
#         out2 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn2.click()

# if __name__ == "__main__":
#     demo.launch(server_name="127.0.0.1", server_port=9999)
    
    

# Gradio와 FastAPI 연결하기 내가 작성한 코드(주석)
# import gradio as gr
# import requests

# API_URL = "http://127.0.0.1:8000"


# def create_meeting(title, people):
#     data = {
#         "title": title,
#         "participants": [p.strip() for p in people.split(",") if p.strip()]
#     }

#     response = requests.post(f"{API_URL}/meeting", json=data, timeout=30)
#     response.raise_for_status()

#     return response.json()

# def summarize_meeting(raw):
#     data = {"text": raw}

#     response = requests.post(f"{API_URL}/summarize", json=data, timeout=30)
#     response.raise_for_status()

#     return response.json()


# with gr.Blocks(title="Gradio Tabs 예제") as demo:
#     gr.Markdown("# Gradio + FastAPI 예제\nFastAPI 서버와 통신하는 Gradio UI입니다.")

#     with gr.Tab("1. 회의 생성"):
#         title = gr.Textbox(label="제목", value="주간 회의")
#         people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
#         btn1 = gr.Button("생성", variant="primary")
#         out1 = gr.JSON(label="회의 생성 결과")

#         btn1.click(fn=create_meeting, inputs=[title, people], outputs=out1)

#     with gr.Tab("2. 간단 요약"):
#         raw = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
#         btn2 = gr.Button("요약")
#         out2 = gr.JSON(label="회의 요약 결과")

#         btn2.click(fn=summarize_meeting, inputs=raw, outputs=out2)


# if __name__ == "__main__":
#     demo.launch(server_name="127.0.0.1", server_port=9999)
    
    
    
    

#  Gradio와 FastAPI 연결하기 수업시간에 나간 코드
# from turtle import title
# from urllib import response

# import gradio as gr
# import requests

# API_URL = "http://127.0.0.1:8000"

# def make_meeting(title: str, people: str) -> str:
#     try:
#         response = requests.post(f"{API_URL}/meeting", json={"title": title, "people": people})
#         response.raise_for_status()
#         return response.json()["result"]
#     except(requests.RequestException, ValueError, KeyError) as e:
#         return f"서버 통신 오류: {e}"
    
# def summarize(text: str) -> str:
#     try:
#         response = requests.post(f"{API_URL}/summarize", json={"text": text})
#         response.raise_for_status()
#         return response.json()["result"]
#     except(requests.RequestException, ValueError, KeyError) as e:
#             return f"서버 통신 오류: {e}"


# with gr.Blocks(title="Gradio Tabs 예제") as demo:
#     gr.Markdown("# Gradio + FastAPI 예제\nFastAPI 서버와 통신하는 Gradio UI입니다.")
    
#     with gr.Tab("1. 회의 생성"):
#         title = gr.Textbox(label="제목", value="주간 회의")
#         people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
#         btn1 = gr.Button("생성", variant="primary")
#         out1 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn1.click(make_meeting, inputs=[title, people], outputs=out1)
    
#     with gr.Tab("2. 간단 요약"):
#         raw = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
#         btn2 = gr.Button("요약")
#         out2 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn2.click(summarize, inputs=raw, outputs=out2)

# if __name__ == "__main__":
#     demo.launch(server_name="127.0.0.1", server_port=9999)
    


# 최종 gradio.py 코드 -> langgraph 예제를 만들기 위함(API 호출하는 함수 작성, 3번 탭에서 전체 파이프라인 실행)
# from turtle import title
# from urllib import response

# import gradio as gr
# import requests

# API_URL = "http://127.0.0.1:8000"


# # API 호출하는 함수
# def call_api(path: str, payload: dict) -> str:
#     try:
#         response = requests.post(f"{API_URL}/{path}", json=payload, timeout=10)
#         response.raise_for_status()
#         return response.json()["result"]
#     except(requests.RequestException, ValueError, KeyError) as e:
#         return f"서버 통신 오류: {e}"

# def make_meeting(title: str, people: str) -> str:
#     return call_api("meeting", {"title": title, "people": people})
    
# def summarize(text: str) -> str:
#     return call_api("summarize", {"text": text})

# def run_pipeline(title: str, people: str, notes: str) -> str:
#     return call_api("pipeline", {"title": title, "people": people, "notes": notes})



# with gr.Blocks(title="Gradio Tabs 예제") as demo:
#     gr.Markdown("# Gradio + FastAPI 예제\nFastAPI 서버와 통신하는 Gradio UI입니다.")
    
#     with gr.Tab("1. 회의 생성"):
#         title = gr.Textbox(label="제목", value="주간 회의")
#         people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
#         btn1 = gr.Button("생성", variant="primary")
#         out1 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn1.click(make_meeting, inputs=[title, people], outputs=out1)
    
#     with gr.Tab("2. 간단 요약"):
#         raw = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
#         btn2 = gr.Button("요약")
#         out2 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
#         btn2.click(summarize, inputs=raw, outputs=out2)
        
#     with gr.Tab("3. 전체 파이프라인"):
#         gr.Markdown("한 번에 검증 > 회의생성 > 요약 > 액션추출 > 결과조합을 실행")
#         p_title = gr.Textbox(label="제목", value="주간 회의")
#         p_people = gr.Textbox(label="참가자(쉼표)", value="김사과,이메론")
#         p_notes = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료예정")
#         btn3 = gr.Button("파이프라인 실행", variant="primary")
#         out3 = gr.Markdown()
#         btn3.click(run_pipeline, inputs=[p_title, p_people, p_notes], outputs=out3)
        
#     with gr.Tab("4. 저장된 회의"):
#         gr.Markdown("저장된 결과를 조회합니다.")
#         btn4 = gr.Button("목록 새로고침")
#         out4 = gr.Markdown()
#         # btn4.click(show_meetings, outputs=out4)

#         mid = gr.Number(label="회의 id", value=1, precision=0)
#         btn5 = gr.Button("상세 조회")
#         out5 = gr.Markdown()
#         # btn5.click(show_meeting_detail, inputs=mid, outputs=out5)   

# if __name__ == "__main__":
#     demo.launch(server_name="127.0.0.1", server_port=9999)







# 11/12-13 코드
# Tab3: 전체 파이프라인(Tab1, Tab2)
# Tab4: 음성

import os
from pathlib import Path

# Gradio가 사용할 임시 폴더를 프로젝트 내부에 생성
GRADIO_TEMP_DIR = Path(__file__).resolve().parent / "gradio_temp"
GRADIO_TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Gradio가 사용할 임시 폴더 지정
os.environ["GRADIO_TEMP_DIR"] = str(GRADIO_TEMP_DIR)

import gradio as gr
import requests


# def handle_input(text):
#     return text

# def main():
#     with gr.Blocks() as demo:
#         gr.Markdown("# Gradio Tabs 미니 예제")
#         gr.Markdown("### 본편의 탭 UI를 아주 작체 축소한 버전입니다.")
#         with gr.Tab("1. 회의생성"):
#             text_input_1 = gr.Textbox(label="제목", lines=1)
#             text_input_2 = gr.Textbox(label="참가자(쉼표)", lines=1)
#             button_1 = gr.Button("생성")
#         with gr.Tab("2. 간단 요약"):
#             text_input_3 = gr.Textbox(label="회의록", lines=5)
#             button_2 = gr.Button("요약")
#     demo.launch()    

# if __name__ == '__main__':
#     main()

API_URL = "http://127.0.0.1:8000"

def call_api(path: str, payload: dict | None = None, method: str = "POST") -> str:
    try:
        url = f"{API_URL}{path}"
        if method == "GET":
            response = requests.get(url, timeout=200)
        else:
            response = requests.post(f"{API_URL}{path}", json=payload, timeout=200)
        response.raise_for_status()
        data = response.json()
        if "markdown" in data:
            return data["markdown"]
        if "result" in data:
            text = data["result"]
            meeting_id = data.get("meeting_id") or 0
            if meeting_id:
                text += f"\n\n_(응답 meeting_id={meeting_id})_"
            return text
        return str(data)
    except(requests.RequestException, ValueError, KeyError) as e:
        return f"서버 통신 오류: {e}"

def make_meeting(title: str, people: str) -> str:
    return call_api("/meeting", {"title": title, "people": people})

def summarize(text:str) -> str:
    return call_api("/summarize", {"text": text})

def run_pipeline(title: str, people: str, notes: str) -> str:
    return call_api("/pipeline", {"title": title, "people": people, "notes": notes})

def show_meetings() -> str:
    return call_api("/meetings", method="GET")

def show_asr_status() -> str:
    return call_api("/asr/status", method="GET")

def show_meeting_detail(meeting_id: float | str) -> str:
    try:
        mid = int(meeting_id)
    except(TypeError, ValueError):
        return "조회할 회의 id를 숫자로 입력하세요."
    if mid <= 0:
        return "1 이상의 회의 id를 입력하세요."
    return call_api(f"/meetings/{mid}", method="GET")

def _audio_to_path(audio) -> str | None:
    if audio is None:
        return None
    # isinstance: 객체 확인
    if isinstance(audio, str) and audio:
        return audio
    if isinstance(audio, dict):
        for key in ("path", "name"):
            if audio.get(key):
                return str(audio[key])
    if isinstance(audio, (list, tuple)) and audio and isinstance(audio[0], str):
        return audio[0]
    return None

def transcribe_audio(audio) -> str:
    path = _audio_to_path(audio)
    if not path or not Path(path).is_file():
        return "음성 파일/마이크 녹음을 먼저 입력하세요."
    try:
        # r: read
        # b: binary
        with open(path, "rb") as f:
            response = requests.post(
                # API 설정
                f"{API_URL}/transcribe",
                files={"file": (Path(path).name, f, "application/octet-stream")},
                timeout=600
            )
        response.raise_for_status()
        data = response.json()
        return data.get("markdown") or data.get("result") or str(data)
    except(requests.RequestException, ValueError, KeyError) as e:
            return f"서버 통신 오류: {e}"

def run_audio_pipeline(title: str, people: str, audio) -> str:
    path = _audio_to_path(audio)
    if not path or not Path(path).is_file():
        return "음성 파일/마이크 녹음을 먼저 입력하세요."
    if not (title or "").strip():
        return "제목을 입력하세요"
    try:
        with open(path, "rb") as f:
            response = requests.post(
                # API 설정
                f"{API_URL}/pipeline_audio",
                data= {"title": title, "people": people or ""},
                files={"file": (Path(path).name, f, "application/octet-stream")},
                timeout=600
            )
        response.raise_for_status()
        data = response.json()
        text = data.get("result") or str(data)
        meeting_id = data.get("meeting_id") or 0
        if meeting_id:
            # 앞뒤 하이픈: 마크다운에서 글자를 기울임꼴(이탤릭체)로 표시하기 위한 문법
            text += f"\n\n_(응답 meeting_id={meeting_id})_"
        return text
    except(requests.RequestException, ValueError, KeyError) as e:
        return f"서버 통신 오류: {e}"


with gr.Blocks(title="Gradio Tabs 예제") as demo:
    gr.Markdown("# Gradio + FastAPI 예제\nFastAPI 서버와 통신하는 Gradio UI입니다.")
    
    with gr.Tab("1. 회의 생성"):
        title = gr.Textbox(label="제목", value="주간 회의")
        people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
        btn1 = gr.Button("생성", variant="primary")
        out1 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
        btn1.click(
            fn=make_meeting,
            inputs=[title, people],
            outputs=out1
        )
    
    with gr.Tab("2. 간단 요약"):
        raw = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
        btn2 = gr.Button("요약")
        out2 = gr.Markdown()  # 회의 생성 결과를 표시할 공간
        btn2.click(
            fn=summarize,
            inputs=[raw],
            outputs=out2
        )
        
    with gr.Tab("3. 전체 파이프라인"):
        gr.Markdown("한 번에 검증 > 회의생성 > 요약 > 액션추출 > 결과조합을 실행")
        p_title = gr.Textbox(label="제목", value="주간 회의")
        p_people = gr.Textbox(label="참가자(쉼표)", value="김사과, 이메론")
        p_notes = gr.Textbox(label="회의록", lines=6, value="김사과: 목표 공유\n이메론: API 완료 예정")
        btn3 = gr.Button("파이프라인 실행", variant="primary")
        out3 = gr.Markdown()
        btn3.click(run_pipeline, inputs=[p_title, p_people, p_notes], outputs=out3)
    
    with gr.Tab("4. 저장된 회의"):
        gr.Markdown("저장된 결과를 조회합니다.")
        btn4 = gr.Button("목록 새로고침")
        out4 = gr.Markdown()
        btn4.click(show_meetings, outputs=out4)

        mid = gr.Number(label="회의 id", value=1, precision=0)
        btn5 = gr.Button("상세 조회")
        out5 = gr.Markdown()
        btn5.click(show_meeting_detail, inputs=mid, outputs=out5)      

    with gr.Tab("5. 음성 회의"):
        gr.Markdown(
            "마이크 녹음 또는 wav 업로드 > 전처리 > 전사 > 기존 LangGraph 회의 파이프라인 > DB 저장"
        )
        btn_status = gr.Button("ASR 상태 보기")
        out_status = gr.Markdown()
        btn_status.click(show_asr_status, outputs=out_status)

        audio = gr.Audio(
            label="마이크 녹음 또는 파일",
            sources=["microphone", "upload"],
            type="filepath"
        )
        a_title = gr.Textbox(label="제목", value="음성 주간 회의")
        a_people = gr.Textbox(label="참가자(쉼표)", value="김사과,이메론")
        btn_tr = gr.Button("전사만 실행 (/transcribe)")
        out_tr = gr.Markdown()
        btn_tr.click(transcribe_audio, inputs=audio, outputs=out_tr)

        btn_pipe = gr.Button("음성 파이프라인 실행", variant="primary")
        out_pipe = gr.Markdown()
        btn_pipe.click(
            run_audio_pipeline, inputs=[a_title, a_people, audio], outputs=out_pipe
        )
        
if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=9999)
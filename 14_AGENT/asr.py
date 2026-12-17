# 모델 파일

import os
import torch
from pathlib import Path
from qwen_asr import Qwen3ASRModel

# 관련 정보를 하나의 객체로 묶어 관리할 수 있도록 사용하는 데코레이터
from dataclasses import dataclass

import numpy as np
from dotenv import load_dotenv

load_dotenv()

# 음성 데이터의 목표 샘플링 레이트 (1초당 16,000개의 샘플)
TARGET_SR = 16000
# 음성 인식 실행 모드 설정
# 환경변수 ASR_MODE를 가져오고, 없으면 "auto" 사용
ASR_MODE_ENV = os.getenv("ASR_MODE", "auto").strip().lower()
# 사용할 음성 인식 모델의 경로 설정
# 환경변수가 없으면 Qwen3-ASR-1.7B 모델 사용
ASR_MODEL_PATH = os.getenv("ASR_MODEL_PATH", "Qwen/Qwen3-ASR-1.7B")
# 음성 인식에 사용할 언어 설정 (기본값: 한국어)
ASR_LANGUAGE = os.getenv("ASR_LANGUAGE", "Korean")
# 음성 처리 최대 길이 설정 (기본값: 20초)
# float(): 환경변수에서 가져온 문자열을 실수로 변환
MAX_SECONDS = float(os.getenv("ASR_MAX_SECONDS", 20))
# 무음 판단을 위한 RMS 임계값 설정 (기본값: 0.01)
# 실제 RMS가 이 값보다 작으면 무음으로 판단하는 기준으로 사용할 수 있음
SILENCE_RMS = float(os.getenv("ASR_SILENCE_RMS", 0.01))


# MOCK 모드에서 사용할 가짜 음성 인식 결과
# 실제 음성 인식 모델을 실행하지 않고 테스트할 때 사용하는 문자열
MOCK_TRANSCRIPT = (
    "김사과: 이번 주 목표 공유\n"
    "이메론: API 완료 예정\n"
    "김사과: 문서화는 반하나가 담당\n"
    "반하나: 그럼 김사과가 README 작성 해야 함"
)


# 음성 인식 모델 객체를 저장할 변수
# 처음에는 모델을 불러오지 않은 상태이므로 None으로 초기화
_model = None





# 형식 지정하기 위함
# 전처리된 음성 데이터와 음성 특징 정보를 저장하는 클래스
@dataclass
class AudioFeatures:
    # 음성 파일을 음성 샘플 배열로 바꿔 저장하는 np.array 배열
    wav: np.ndarray
    # 샘플링 레이트(1초당 샘플 개수)
    sample_rate: int
    # 음성 신호의 평균적인 크기 (음량 수준). 정규화된 음성 샘플을 기준으로 비교
    # rms 사용 이유: 음성의 진폭이 달라질 수 있기 때문에 소리의 전체적인 크기를 측정하기 위함
    # 녹음 전체의 소리가 너무 작지 않은지 확인. 무음에 가까운 파일이면 ASR 실행을 건너뛰는 기준으로 사용
    rms: float
    # 음성 신호의 최대 진폭 (가장 큰 신호 값)
    # 녹음 중 순간적으로 소리가 너무 커지지 않았는지 확인
    # rms와 peak을 같이 사용하면 음성 데이터의 상태를 확인하는 데 도움이 됨
    peak: float
    # 무음으로 판단하여 음성 인식을 건너뛰었는지 여부를 저장 (True/False)
    skipped_silence: bool
    # 음성 파일의 경로
    path: str


@dataclass
class TranscriptResult:
    # 음성을 텍스트로 변환한 결과
    text: str
    # 사용한 인식 방식. mock 데이터를 사용할지, 실제 데이터를 사용할지.
    mode: str
    # 입력 음성의 rms
    rms: float
    # 입력 음성의 peak
    peak: float
    # 무음으로 인한 인식 생략 여부
    skipped_silence: bool
    # 음성 인식 처리 과정의 상세 정보(처리 상태 메시지/추가 설명)
    detail: str


# 음성 파일을 불러와 모노(단일 채널)로 변환하고, 샘플링 레이트를 16,000Hz로 통일
# 반환값: 음성 샘플 배열, 샘플링 레이트
def load_audio_file(path: str | Path) -> tuple[np.ndarray, int]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"음성 파일 없음: {path}")
    try:
        import soundfile as sf
    except ImportError as e:
        raise ImportError("soundfile 모듈 에러!") from e
    # wav: 음성 샘플 배열 / sr: 기존 샘플링 레이트
    # always_2d=True: 모노, 스테레오와 관계없이 스테레오(2차원 배열)로 반환
    # ex) 5초짜리 44100hz가 있다면 채널당 220500 샘플이 있음(5 x 44100)
    wav, sr = sf.read(str(path), dtype="float32", always_2d=True)
    # 채널별 평균을 계산하여 모노(단일 채널)로 변환
    wav = wav.mean(axis=1)
    # 기존 샘플링 레이트가 목표값(TARGET_SR, 16000Hz)과 다르면 리샘플링
    if sr != TARGET_SR:
        # duration: 전체 음성 길이 계산 (1초 단위)
        # len(wav): 음성 샘플 수
        duration = len(wav) / sr
        # 목표 샘플링 레이트에 맞는 샘플 개수 계산 (최소 1개 <- (round(duration * TARGET_SR))의 최대값을 사용하지만 1보다 작을 시 1 사용)
        new_len = max(1, int(round(duration * TARGET_SR)))
        # interp: 1차원 선형 보간. 기존에 측정한 샘플 사이의 값을 직선으로 연결하여 새로운 위치의 값을 추정
        # 보간(Interpolation): 이미 알고 있는 데이터 사이에서 모르는 값을 추정하는 것
        # 1차원 선형 보간법인 이유: 시간(x축)에 따른 음성 진폭 추정 / 음성의 시간이라는 하나의 독립 변수를 기준으로 값을 측정하기 때문
        # interp(새롭게 값을 구하려는 위치, 기존 데이터의 위치, 기존 위치에 해당하는 실제 값)
        # linspace: 지정한 구간에 일정한 간격으로 숫자를 생성 -> ex) linspace(0, 1, 4)라면 [0, 0.25, 0.5, 0.75]가 생성됨
        # endpoint=False: 마지막 값 생략. 마지막 값: linspace() 두 번째에 오는 값(위 예제라면 0, 1, 4 중 1이 마지막 값임)
        # => 기존 시간과 진폭을 참고하여 새로운 시간 좌표에서 진폭을 계산
        wav = np.interp(
            # 새로운 음성 샘플의 시간 위치
            np.linspace(0, duration, new_len, endpoint=False),
            # 기존 음성 샘플의 시간 위치
            np.arange(len(wav)) / sr,
            # 기존 음성 샘플 값
            wav
        ).astype(np.float32)
        sr = TARGET_SR
    # 최대 음성 처리 시간이 0보다 큰 경우에만 길이 제한
    if MAX_SECONDS > 0:
        # 최대 처리 시간에 해당하는 샘플 개수만큼 음성 데이터 자르기
        wav = wav[: int(MAX_SECONDS * TARGET_SR)]
    # 음성 데이터를 float32 자료형으로 변환하고 샘플링 레이트와 함께 반환
    return wav.astype(np.float32), sr

# 음성 데이터의 RMS(전체적인 신호 크기)를 계산하는 함수
def compute_rms(wav: np.ndarray) -> float:
    # 음성 배열이 비어 있으면 0.0 반환
    if wav.size == 0:
        return 0.0
    # 음성 진폭 제곱 → 평균 계산 → 제곱근 계산(음성 진폭에는 양.음수가 모두 존재하기 때문) → 실수형 변환
    return float(np.sqrt(np.mean(wav**2)))
    
# RMS: 음성 신호의 평균적인 크기를 측정
# Peak: 음성 신호에서 가장 큰 진폭을 측정
# Peak Normalization: 가장 큰 진폭을 기준으로 음성 전체의 크기를 조절
# 음성 정규화를 하는 이유: 같은 사람이 같은 문장을 녹음하더라도 녹음 환경에 따라서 음성 신호의 크기가 달라지기 때문

# 음성의 최대 진폭을 기준으로 정규화하는 함수
# target: 목표 최대 진폭 (기본값 0.9)
def peak_normalize(wav: np.ndarray, target: float = 0.9) -> np.ndarray:
    # 음성 진폭의 절댓값 중 가장 큰 값 계산 (빈 배열이면 0.0)
    peak = float(np.max(np.abs(wav))) if wav.size else 0.0
    # 최대 진폭이 0.000001 이상이고 목표 진폭보다 작으면 정규화
    if 1e-6 <= peak < target:
        # 모든 음성 진폭에 동일한 비율을 곱해 크기를 조절
        return (wav * (target / peak)).astype(np.float32)
    # 조건에 해당하지 않으면 기존 음성 데이터 반환
    return wav.astype(np.float32)

# 음성 파일의 전체 전처리를 수행하는 함수
def preprocess_audio_file(path: str | Path) -> AudioFeatures:
    # 음성 파일 불러오기 (모노 변환, 리샘플링, 길이 제한)
    wav, sr = load_audio_file(path)
    # 전체적인 음성 신호 크기 계산
    rms = compute_rms(wav)
    # 음성 신호의 최대 진폭 계산
    peak = float(np.max(np.abs(wav))) if wav.size else 0.0
    # RMS가 무음 임계값보다 작으면 True (무음으로 판단)
    skipped = rms < SILENCE_RMS
    # 무음이 아닌 경우에만 정규화 진행
    if not skipped:
        wav = peak_normalize(wav)
        # 정규화 이후 변경된 최대 진폭 다시 계산
        peak = float(np.max(np.abs(wav))) if wav.size else 0.0
        # 정규화 이후 변경된 RMS 다시 계산
        rms = compute_rms(wav)
    # 전처리 결과를 AudioFeatures 객체에 담아 반환
    return AudioFeatures(
        wav=wav,                 # 전처리된 음성 배열
        sample_rate=sr,          # 샘플링 레이트
        rms=rms,                 # 전체적인 신호 크기
        peak=peak,               # 최대 진폭
        skipped_silence=skipped, # 무음 판단 여부
        path=str(path)           # 음성 파일 경로
    )


# Qwen 음성 인식 모델을 불러오는 함수
def _get_qwen_model():
    # 함수 외부에 선언한 전역 변수 _MODEL 사용
    global _model
    # 이미 모델을 불러온 상태라면 기존 모델 재사용 (중복 로딩 방지)
    if _model is not None:
        return _model
    # CPU 환경에서 사용할 데이터 자료형을 32비트 실수형으로 설정
    dtype = torch.float32
    # 사전 학습된 Qwen 음성 인식 모델 불러오기
    _model = Qwen3ASRModel.from_pretrained(
        ASR_MODEL_PATH,              # 불러올 모델의 경로 또는 이름
        dtype=dtype,                 # 모델에서 사용할 데이터 자료형
        device_map="cpu",            # GPU가 아닌 CPU에서 모델 실행
        max_inference_batch_size=1,  # 한 번에 처리할 음성 데이터 개수를 1개로 제한
        max_new_tokens=256           # 음성 인식 결과의 최대 생성 토큰 수
    )
    # 불러온 모델 반환
    return _model


# 전처리된 음성 데이터를 텍스트로 변환하는 함수
# mode를 지정하지 않으면 자동으로 ASR 모드 결정
def transcribe_features(features: AudioFeatures, mode: str | None = None) -> TranscriptResult:
    mode = mode or resolve_asr_mode()
    # 전처리 과정에서 무음으로 판단된 경우 음성 인식 생략
    if features.skipped_silence:
        return TranscriptResult(
            text="",                     # 전사하지 않았으므로 빈 문자열
            mode=mode,                   # 선택된 ASR 모드
            rms=features.rms,            # 전체적인 음성 신호 크기
            peak=features.peak,          # 최대 진폭
            skipped_silence=True,        # 무음으로 인해 전사 생략
            detail=f"무음으로 건너뜀 (RMS={features.rms:.4f} < {SILENCE_RMS})"
        )
    # Qwen 모드인 경우 실제 음성 인식 수행
    if mode == "qwen":
        # Qwen 모델 불러오기 (이미 로딩된 경우 재사용)
        model = _get_qwen_model()
        # 음성 데이터, 샘플링 레이트, 언어를 전달하여 음성을 텍스트로 변환
        result = model.transcribe(audio=(features.wav, features.sample_rate), language=ASR_LANGUAGE)
        # 첫 번째 전사 결과에서 text 속성을 가져오고 앞뒤 공백 제거
        text = (getattr(result[0], "text", "") or "").strip() if result else ""
        return TranscriptResult(
            text=text,                   # 실제 음성 인식 결과
            mode="qwen",                 # Qwen 모델 사용
            rms=features.rms,
            peak=features.peak,
            skipped_silence=False,       # 무음으로 인한 생략 없음
            detail="Qwen3-ASR 실전사"
        )
    # Mock 모드인 경우 실제 모델 대신 미리 정의한 테스트 데이터 반환
    return TranscriptResult(
        text=MOCK_TRANSCRIPT,
        mode="mock",
        rms=features.rms,
        peak=features.peak,
        skipped_silence=False,           # 무음으로 인한 생략 없음
        detail="Mock 전사"
    )

# 사용할 음성 인식 모드 결정
def resolve_asr_mode() -> str:
    if ASR_MODE_ENV in {"qwen", "mock"}:
        return ASR_MODE_ENV

    try:
        # Qwen ASR 라이브러리 사용 가능 여부 확인
        from qwen_asr import Qwen3ASRModel
        return "qwen"
    except ImportError:
        return "mock"


# 현재 음성 인식 환경 및 설정 확인
def asr_status() -> dict:
    mode = resolve_asr_mode()
    qwen = False

    try:
        from qwen_asr import Qwen3ASRModel
        qwen = True
    except ImportError:
        qwen = False

    return {
        "mode": mode,
        "requested": ASR_MODE_ENV,
        "device": "cpu",                 # Windows CPU 환경
        "qwen_asr_installed": qwen,      # Qwen 라이브러리 사용 가능 여부
        "model_path": ASR_MODEL_PATH,
        "silence_rms": SILENCE_RMS,
        "max_seconds": MAX_SECONDS,
        "markdown": (
            f"### ASR 상태\n\n"
            f"- 사용 모드: {mode}\n"
            f"- 요청 모드: {ASR_MODE_ENV}\n"
            f"- 장치: CPU\n"
            f"- qwen_asr: {qwen}\n"
            f"- 모델: {ASR_MODEL_PATH}\n"
            f"- 무음 RMS 임계값: {SILENCE_RMS}\n\n"
        )
    }



def transcribe_file(path: str | Path) -> TranscriptResult:
    features = preprocess_audio_file(path)
    return transcribe_features(features)
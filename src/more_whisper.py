import tempfile
from pathlib import Path
import os
import gradio as gr
import whisper
import torch
from transformers import pipeline
from TTS.api import TTS

device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)

# Whisper 모델 로드
model = whisper.load_model("turbo").to(device)  # base, small or medium

# 감정 분석 모델 로드 (영어)
sentiment = pipeline("sentiment-analysis")

# TTS 모델 로드 (Coqui TTS: 영어 고품질 음성)
tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")


def full_pipeline(audio_path):
    """종합 처리 함수"""
    if not audio_path:
        raise gr.Error("Please record audio before submitting.")

    if not Path(audio_path).is_file() or Path(audio_path).stat().st_size == 0:
        raise gr.Error("The audio file is missing or empty.")

    # 1. Whisper로 번역된 텍스트 추출 (영어로 자동 번역)
    result = model.transcribe(str(audio_path), language="ko", task="translate")
    translated_text = result["text"].strip()

    if not translated_text:
        raise gr.Error("No speech was recognized.")

    # 2. 감정 분석
    sentiment_result = sentiment(translated_text)[0]
    label = sentiment_result["label"]
    score = round(sentiment_result["score"], 2)

    # 3. TTS 음성 합성
    fd, tts_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)

    try:
        tts.tts_to_file(translated_text, file_path=tts_path)
    except Exception:
        Path(tts_path).unlink(missing_ok=True)
        raise

    # 출력
    analysis = f"번역된 문장: {translated_text}\n 감정: {label} (score: {score})"
    return analysis, tts_path


app = gr.Interface(
    fn=full_pipeline,
    inputs=gr.Audio(sources=["microphone"], type="filepath", label="한국어로 말하세요"),
    outputs=[
        gr.Textbox(label="분석 결과 (번역 + 감정 분석)"),
        gr.Audio(label="영어 음성 재생", autoplay=True),
    ],
    title="자동 번역 + 감정 분석 + 고급 음성합성",
    description="Whisper로 한국어를 영어로 번역하고, 감정 분석 후 고급 TTS로 음성 출력까지 해 주는 AI 파이프라인입니다.",
)

app.launch()

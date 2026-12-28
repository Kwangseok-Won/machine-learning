import os
import tempfile
import torch
import gradio as gr
import whisper
from gtts import gTTS


device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)


# 모델 로드 (base or small or medium)
model = whisper.load_model("base").to(device)


def transcribe_and_tts(audio_path):
    """STT -> TTS 함수 정의"""
    print("audio_path:", repr(audio_path), type(audio_path))

    if audio_path is None:
        raise gr.Error("녹음한 뒤 제출해 주세요. 오디오 입력이 비어 있습니다.")

    if not isinstance(audio_path, (str, os.PathLike)):
        raise gr.Error(f"파일 경로가 아닙니다: {type(audio_path).__name__}")

    audio_path = os.fspath(audio_path)
    if not os.path.isfile(audio_path) or os.path.getsize(audio_path) == 0:
        raise gr.Error("오디오 파일을 찾을 수 없거나 비어 있습니다.")

    # Whisper로 STT 수행
    result = model.transcribe(audio_path)
    transcript = result["text"]

    # gTTS로 음성 생성
    tts = gTTS(text=transcript, lang="ko")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tts_path = f.name

    tts.save(tts_path)
    return transcript, tts_path


app = gr.Interface(
    fn=transcribe_and_tts,
    inputs=gr.Audio(sources=["microphone"], type="filepath", label="말해보세요"),
    outputs=[
        gr.Textbox(label="인식된 텍스트"),
        gr.Audio(label="다시 음성으로", autoplay=True),
    ],
    title="Whisper + gTTS 무료 음성 인터페이스",
    description="마이크로 말하면 텍스트로 인식하고 다시 음성으로 들려줍니다. (self-hosted, no additional cost)",
)

app.launch()

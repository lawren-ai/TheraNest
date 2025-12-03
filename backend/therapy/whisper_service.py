from openai import OpenAI
from django.conf import settings

class WhisperService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def transcribe_audio(self, audio_file):
        try:
            # Convert the Django InMemoryUploadedFile → (filename, bytes, mimetype)
            audio_tuple = (
                audio_file.name,
                audio_file.read(),
                audio_file.content_type
            )

            transcription = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_tuple,
                language="en",
                response_format="text"
            )

            return transcription.strip()

        except Exception as e:
            print(f"Whisper transcription error: {str(e)}")
            raise Exception(f"Could not transcribe audio: {str(e)}")

    def transcribe_audio_detailed(self, audio_file):
        try:
            audio_tuple = (
                audio_file.name,
                audio_file.read(),
                audio_file.content_type
            )

            transcription = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_tuple,
                language="en",
                response_format="verbose_json"
            )

            return {
                "text": transcription.get("text", ""),
                "language": transcription.get("language", ""),
                "duration": transcription.get("duration", ""),
                "segments": transcription.get("segments", []),
            }

        except Exception as e:
            print(f"Whisper transcription error: {str(e)}")
            raise Exception(f"Could not transcribe audio: {str(e)}")

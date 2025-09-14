import os
import tempfile
import uuid
from pathlib import Path
import whisper
from gtts import gTTS
from fastapi import UploadFile, HTTPException
from config import AUDIO_DIR

class AudioProcessor:
    """Handles audio transcription and text-to-speech conversion"""
    
    def __init__(self):
        # Initialize Whisper model
        self.whisper_model = whisper.load_model("base")
        print("Whisper model loaded successfully")
    
    async def transcribe_audio(self, audio_file: UploadFile) -> str:
        """
        Transcribe audio file to text using Whisper
        """
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith(('audio/', 'video/')):
            raise HTTPException(status_code=400, detail="File must be an audio file (.wav, .mp3, etc.)")
        
        temp_file_path = None
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(audio_file.filename).suffix) as temp_file:
                content = await audio_file.read()
                temp_file.write(content)
                temp_file_path = temp_file.name
            
            # Transcribe audio using Whisper
            result = self.whisper_model.transcribe(temp_file_path)
            transcription = result["text"].strip()
            
            if not transcription:
                raise HTTPException(status_code=400, detail="Could not transcribe audio. Please ensure audio is clear.")
            
            return transcription
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Transcription error: {str(e)}")
        finally:
            # Clean up temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except:
                    pass
    
    def generate_audio_response(self, text: str) -> str:
        """
        Convert text to speech using gTTS and return the audio file URL
        """
        try:
            # Convert response to speech using gTTS
            tts = gTTS(text=text, lang='en', slow=False)
            
            # Generate unique filename for the audio response
            audio_filename = f"response_{uuid.uuid4()}.mp3"        
            audio_path = AUDIO_DIR / audio_filename
            
            tts.save(str(audio_path))
            
            return f"/audio/{audio_filename}"
            
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
    
    def validate_audio_file(self, audio_file: UploadFile) -> bool:
        """Validate if the uploaded file is a valid audio file"""
        return (audio_file.content_type and 
                audio_file.content_type.startswith(('audio/', 'video/')))

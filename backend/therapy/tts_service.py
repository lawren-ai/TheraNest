
import requests
from django.conf import settings
import base64


class YarnGPTService:

    VOICES = {
        'Idera': {
            'id': 'Idera',
            'name': 'Idera',
            'description': 'Melodic, gentle',
            'gender': 'female',
        },
        'Emma': {
            'id': 'Emma',
            'name': 'Emma',
            'description': 'Authoritative, deep',
            'gender': 'male',
        },
        'Zainab': {
            'id': 'Zainab',
            'name': 'Zainab',
            'description': 'Soothing, gentle',
            'gender': 'female',
        },
        'Osagie': {
            'id': 'Osagie',
            'name': 'Osagie',
            'description': 'Smooth, calm',
            'gender': 'male',
        },
        'Wura': {
            'id': 'Wura',
            'name': 'Wura',
            'description': 'Young, sweet',
            'gender': 'female',
        },
        'Jude': {
            'id': 'Jude',
            'name': 'Jude',
            'description': 'Warm, confident',
            'gender': 'male',
        },
        'Chinenye': {
            'id': 'Chinenye',
            'name': 'Chinenye',
            'description': 'Engaging, warm',
            'gender': 'female',
        },
        'Tayo': {
            'id': 'Tayo',
            'name': 'Tayo',
            'description': 'Upbeat, energetic',
            'gender': 'male',
        },
        'Regina': {
            'id': 'Regina',
            'name': 'Regina',
            'description': 'Mature, warm',
            'gender': 'female',
        },
        'Femi': {
            'id': 'Femi',
            'name': 'Femi',
            'description': 'Rich, reassuring',
            'gender': 'male',
        },
        'Adaora': {
            'id': 'Adaora',
            'name': 'Adaora',
            'description': 'Warm, engaging',
            'gender': 'female',
        },
        'Umar': {
            'id': 'Umar',
            'name': 'Umar',
            'description': 'Calm, smooth',
            'gender': 'male',
        },
        'Mary': {
            'id': 'Mary',
            'name': 'Mary',
            'description': 'Energetic, youthful',
            'gender': 'female',
        },
        'Nonso': {
            'id': 'Nonso',
            'name': 'Nonso',
            'description': 'Bold, resonant',
            'gender': 'male',
        },
        'Remi': {
            'id': 'Remi',
            'name': 'Remi',
            'description': 'Melodious, warm',
            'gender': 'female',
        },
        'Adam': {
            'id': 'Adam',
            'name': 'Adam',
            'description': 'Deep, clear',
            'gender': 'male',
        },
    }
    
    def __init__(self, voice_id='Idera'):
        self.api_key = settings.YARNGPT_API_KEY
        self.api_url = 'https://yarngpt.ai/api/v1/tts'
        self.voice_id = voice_id
        
        if not self.api_key:
            print("WARNING: YarnGPT API key not configured")
    
    def text_to_speech(self, text, voice_id=None, response_format='mp3'):
        """
        Convert text to speech with Nigerian accent using YarnGPT
        
        Args:
            text: Text to convert to speech (max 2000 characters)
            voice_id: One of the 16 preset voices (default: Idera)
            response_format: Audio format - mp3, wav, opus, or flac (default: mp3)
            
        Returns:
            bytes: Audio data
        """
        voice = voice_id or self.voice_id
        
        # Validate voice (case-sensitive)
        if voice not in self.VOICES:
            print(f"Invalid voice '{voice}', using default 'Idera'")
            voice = 'Idera'
        
        # Validate text length
        if len(text) > 2000:
            print(f"Text too long ({len(text)} chars), truncating to 2000 characters")
            text = text[:2000]
        
        # Check if API key is configured
        if not self.api_key or self.api_key == 'your_yarngpt_key_here':
            print("YarnGPT API key not configured, using mock audio")
            return self._generate_mock_audio()
        
        # Try up to 2 times with increasing timeout
        max_retries = 2
        timeouts = [45, 60]  # Increased timeouts
        
        for attempt in range(max_retries):
            try:
                timeout = timeouts[attempt]
                
                # Call YarnGPT API exactly as per documentation
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "text": text,
                    "voice": voice,
                    "response_format": response_format
                }
                
                print(f"Calling YarnGPT TTS (attempt {attempt + 1}/{max_retries}) - Voice: {voice}, Text length: {len(text)}, Timeout: {timeout}s")
                
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    stream=True,
                    timeout=timeout
                )
                
                if response.status_code == 200:
                    # Collect all chunks
                    audio_data = b''
                    for chunk in response.iter_content(chunk_size=8192):
                        audio_data += chunk
                    
                    print(f"✅ Audio generated successfully: {len(audio_data)} bytes")
                    return audio_data
                else:
                    print(f"❌ YarnGPT TTS error: {response.status_code}")
                    try:
                        error_detail = response.json()
                        print(f"Error detail: {error_detail}")
                    except:
                        print(f"Error text: {response.text}")
                    
                    # Don't retry on 4xx errors (client errors)
                    if 400 <= response.status_code < 500:
                        break
                    
            except requests.exceptions.Timeout as e:
                print(f"⏱️  Timeout on attempt {attempt + 1}: {str(e)}")
                if attempt < max_retries - 1:
                    print("Retrying with longer timeout...")
                    continue
                else:
                    print("Max retries reached")
                    
            except requests.exceptions.RequestException as e:
                print(f"❌ YarnGPT TTS request error: {str(e)}")
                if attempt < max_retries - 1:
                    print("Retrying...")
                    continue
                else:
                    print("Max retries reached")
        
        # Fall back to mock audio after all retries
        print("Falling back to mock audio")
        return self._generate_mock_audio()
    
    def _generate_mock_audio(self):
        """
        Generate a small mock MP3 file for testing when API isn't available
        This is just a silent audio file for development
        """
        # Minimal valid MP3 file (silence)
        mock_mp3 = b'\xff\xfb\x90\x00' + (b'\x00' * 100)
        print("⚠️  WARNING: Using mock audio - YarnGPT API not available")
        return mock_mp3
    
    def text_to_speech_base64(self, text, voice_id=None, response_format='mp3'):
        """
        Convert text to speech and return as base64 string
        
        Returns:
            str: Base64 encoded audio
        """
        audio_bytes = self.text_to_speech(text, voice_id, response_format)
        return base64.b64encode(audio_bytes).decode('utf-8')
    
    @classmethod
    def get_available_voices(cls):
        """
        Get list of YarnGPT's 16 preset voices
        
        Returns:
            dict: Dictionary of available voices
        """
        return cls.VOICES
    
    @classmethod
    def get_voice_info(cls, voice_id):
        """
        Get information about a specific voice
        
        Returns:
            dict: Voice information or None
        """
        return cls.VOICES.get(voice_id)
    
    @classmethod
    def get_voices_by_gender(cls, gender):
        """
        Get voices filtered by gender
        
        Args:
            gender: 'male' or 'female'
            
        Returns:
            dict: Filtered voices
        """
        return {
            voice_id: voice_data 
            for voice_id, voice_data in cls.VOICES.items() 
            if voice_data['gender'] == gender
        }
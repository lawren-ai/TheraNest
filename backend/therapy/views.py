"""
API Views - Handle HTTP requests
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from .models import Session, Message, UserProfile, MoodLog, InjuryProfile
from .serializers import (
    SessionSerializer, SessionListSerializer, MessageSerializer,
    ChatMessageSerializer, UserProfileSerializer, MoodLogSerializer,
    InjuryProfileSerializer
)
from .services import SportsTherapyAI
from .whisper_service import WhisperService
from .tts_service import YarnGPTService
from django.http import HttpResponse

@api_view(['POST'])
@permission_classes([AllowAny])
def chat(request):
    """
    Main chat endpoint - accepts message, returns AI response
    
    POST /api/chat/
    {
        "message": "I get match tomorrow, I dey nervous",
        "session_id": 123  // optional, creates new session if not provided
    }
    """
    serializer = ChatMessageSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    user_message = serializer.validated_data['message']
    session_id = serializer.validated_data.get('session_id')
    
    # For now, we'll use a default user (in Phase 6 we'll add proper auth)
    # Get or create a default user
    user, created = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    # Get or create session
    if session_id:
        try:
            session = Session.objects.get(id=session_id, user=user)
        except Session.DoesNotExist:
            return Response(
                {'error': 'Session not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        # Create new session
        session = Session.objects.create(
            user=user,
            title='New Conversation'  # Set default title
        )
    
    # Initialize AI service
    ai_service = SportsTherapyAI(user)
    
    # Check if this is the first message BEFORE saving anything
    is_first_message = session.message.count() == 0
    
    # Detect emotion and scenario for user message
    detected_emotion = ai_service.detect_emotion(user_message)
    detected_scenario = ai_service.detect_scenario(user_message)
    
    # Save user message WITH detected fields
    user_msg = Message.objects.create(
        session=session,
        role='user',
        content=user_message,
        detected_emotion=detected_emotion,
        detected_scenario=detected_scenario
    )
    
    # Generate AI response
    ai_response = ai_service.generate_response(user_message, session)
    
    # Also detect emotion/scenario for AI response
    ai_emotion = ai_service.detect_emotion(ai_response)
    ai_scenario = ai_service.detect_scenario(ai_response)
    
    # Save AI response WITH detected fields
    ai_msg = Message.objects.create(
        session=session,
        role='assistant',
        content=ai_response,
        detected_emotion=ai_emotion,
        detected_scenario=ai_scenario
    )
    
    # Generate session title if this is the first message
    if is_first_message:
        title = ai_service.generate_session_title(user_message)
        session.title = title
        session.session_type = ai_service.detect_session_type(user_message)
        session.save()
    
    # Refresh session to get the latest data
    session.refresh_from_db()
    
    # Return response
    return Response({
        'session_id': session.id,
        'session_type': session.session_type,
        'session_title': session.title or 'New Conversation',
        'user_message': MessageSerializer(user_msg).data,
        'ai_response': MessageSerializer(ai_msg).data,
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_session(request, session_id):
    """
    Get a specific session with all its messages
    
    GET /api/sessions/123/
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    try:
        session = Session.objects.get(id=session_id, user=user)
    except Session.DoesNotExist:
        return Response(
            {'error': 'Session not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = SessionSerializer(session)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_sessions(request):
    """
    List all sessions for the user
    
    GET /api/sessions/
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    sessions = Session.objects.filter(user=user).order_by('-created_at')
    serializer = SessionListSerializer(sessions, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_session(request):
    """
    Create a new conversation session
    
    POST /api/sessions/create/
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    session = Session.objects.create(user=user)
    serializer = SessionSerializer(session)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_session(request, session_id):
    """
    Delete a session
    
    DELETE /api/sessions/123/
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    try:
        session = Session.objects.get(id=session_id, user=user)
        session.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Session.DoesNotExist:
        return Response(
            {'error': 'Session not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def user_profile(request):
    """
    Get or update user profile
    
    GET /api/profile/
    PUT /api/profile/
    {
        "primary_sport": "football",
        "competition_level": "intermediate"
    }
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    profile, _ = UserProfile.objects.get_or_create(user=user)
    
    if request.method == 'GET':
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def log_mood(request):
    """
    Log daily mood
    
    POST /api/mood/log/
    {
        "mood_score": 7,
        "notes": "Training was tough but I pushed through",
        "training_intensity": 8
    }
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    serializer = MoodLogSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_mood_history(request):
    """
    Get mood history
    
    GET /api/mood/history/?days=30
    """
    user, _ = User.objects.get_or_create(
        username='default_user',
        defaults={'email': 'default@example.com'}
    )
    
    days = int(request.GET.get('days', 30))
    
    from datetime import timedelta
    from django.utils import timezone
    
    start_date = timezone.now() - timedelta(days=days)
    mood_logs = MoodLog.objects.filter(
        user=user,
        created_at__gte=start_date
    ).order_by('-created_at')
    
    serializer = MoodLogSerializer(mood_logs, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def transcribe_audio(request):
    if 'audio' not in request.FILES:
        return Response(
            {'error': 'No audio file provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    audio_file = request.FILES['audio']

    if audio_file.size > 25 * 1024 * 1024:
        return Response(
            {'error': 'Audio file too large. Maximum size is 25MB.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        whisper_service = WhisperService()
        transcription = whisper_service.transcribe_audio(audio_file)

        return Response({
            'transcription': transcription,
            'success': True,
        }, status=status.HTTP_200_OK)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
@api_view(['POST'])
@permission_classes([AllowAny])
def text_to_speech(request):
    """
    Convert text to speech using YarnGPT
    
    POST /api/tts/
    {
        "text": "E no easy o! That pre-match jitters na normal thing",
        "voice_id": "encouraging_elder"
    }
    
    Returns audio file (MP3)
    """
    text = request.data.get('text')
    voice_id = request.data.get('voice_id', 'encouraging_elder')
    
    if not text:
        return Response(
            {'error': 'No text provided'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Limit text length to avoid very long audio
    if len(text) > 1000:
        return Response(
            {'error': 'Text too long. Maximum 1000 characters.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        print(f"Generating speech for: {text[:50]}... with voice: {voice_id}")
        
        # Generate speech
        tts_service = YarnGPTService(voice_id=voice_id)
        audio_data = tts_service.text_to_speech(text, voice_id)
        
        print(f"Audio generated successfully, size: {len(audio_data)} bytes")
        
        # Return audio file
        response = HttpResponse(audio_data, content_type='audio/mpeg')
        response['Content-Disposition'] = 'inline; filename="speech.mp3"'
        return response
        
    except Exception as e:
        print(f"Error in text_to_speech view: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return Response(
            {'error': str(e), 'success': False},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def list_voices(request):
    """
    List available voices
    
    GET /api/voices/
    """
    voices = YarnGPTService.get_available_voices()
    return Response({'voices': voices})
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Session, Message, MoodLog, InjuryProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['user', 'primary_sport', 'competition_level', 'preferred_voice', 'created_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'role', 'content', 'detected_emotion', 'detected_scenario', 'created_at']
        read_only_fields = ['id', 'created_at']

class SessionSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Session
        fields = ['id', 'session_type', 'title', 'messages', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class SessionListSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = ['id', 'session_type', 'title', 'message_count', 'last_message', 'created_at']

    def get_message_count(self, obj):
        return obj.message.count()
    
    def get_last_message(self, obj):
        last_msg = obj.message.last()
        if last_msg:
            return {
                'content': last_msg.content[:100],
                'created_at': last_msg.created_at
            }
        return None
    
class ChatMessageSerializer(serializers.Serializer):
    message = serializers.CharField(required=True)
    session_id = serializers.IntegerField(required=False, allow_null=True)

class MoodLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodLog
        fields = ['id', 'mood_score', 'notes', 'training_intensity', 'created_at']
        read_only_fields = ['id', 'created_at']

class InjuryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = InjuryProfile
        fields = [
            'id', 'injury_type', 'injury_description', 'injury_date',
        'expected_recovery_date', 'recovery_stage', 'is_active',
        'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    
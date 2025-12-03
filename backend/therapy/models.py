from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):
    """User profile with sports-specific information."""
    SPORT_CHOICES = {
        ('football', 'Football'),
        ('basketball', 'Basketball'),
        ('running', 'Tennis'),
        ('volleyball', 'Volleyball'),
        ('swimming', 'Swimming'),
        ('boxing', 'Boxing'),
        ('gym', 'Gym/Fitness'),
        ('other', 'Other')
    }

    LEVEL_CHOICES = {
        ('beginner', 'Beginner/Recreational'),
        ('intermediate', 'Intermediate/Club'),
        ('advanced', 'Advanced/Competitive'),
        ('professional', 'Professional')
    }

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    primary_sport = models.CharField(max_length=50, choices=SPORT_CHOICES, default='football')
    competition_level = models.CharField(max_length=50, choices=LEVEL_CHOICES, default='beginner')
    preferred_voice = models.CharField(max_length=50, default='encouraging_elder')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile - {self.primary_sport}"
    
    class Meta:
        db_table = 'user_profiles'

class Session(models.Model):
    """conversation session between user and AI companion"""
    SESSION_TYPE_CHOICES = [
        ('general', 'General Support'),
        ('pre_game', 'Pre-Game/Competition'),
        ('post_game', 'Post-Game/Competition'),
        ('injury', 'Injury Recovery'),
        ('burnout', 'Burnout/Overtraining'),
        ('anxiety', 'Performance Anxiety'),
        ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_type = models.CharField(max_length=50, choices=SESSION_TYPE_CHOICES, default='general')
    title = models.CharField(max_length=200, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Session {self.id} - {self.user.username} - {self.session_type}"
    
    class Meta:
        db_table = 'sessions'
        ordering = ['-created_at']

class Message(models.Model):
    """Individual messages within a session"""
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'AI Assistant')
    ]

    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='message')
    role =  models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()

    detected_emotion = models.CharField(max_length=50, blank=True, null=True)
    detected_scenario = models.CharField(max_length=50, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"{self.role}: {preview}"
    
    class Meta:
        db_table="messsages"
        ordering=['created_at']

class MoodLog(models.Model):
    """Daily mood tracking for the user"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mood_logs')
    mood_score = models.IntegerField()

    notes = models.TextField(blank=True)
    training_intensity = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Mood: {self.mood_score}/10 - {self.created_at.date()}"
    
    class Meta:
        db_table = 'mood_logs'
        ordering = ['-created_at']

class InjuryProfile(models.Model):
    """Track injuries and recovery proress"""
    INJURY_CHOICES = [
        ('acl', 'ACL Tear'),
        ('ankle_sprain', 'Anke Sprain'),
        ('hamstring', 'Hamstring Strain'),
        ('knee', 'Knee Injury (General)'),
        ('shoulder', 'Shoulder Injury'),
        ('back', 'Back Injury'),
        ('concussion', 'Concussion'),
        ('fracture', 'Fracture'),
        ('other', 'Other')
    ] 

    RECOVERY_STAGE_CHOICES = [
        ('acute', 'Acute (Just Happened)'),
        ('early', 'Early Recovery'),
        ('mid', 'Mid Recovery'),
        ('late', 'Late Recovery'),
        ('return_to_play', 'Return to Play Phase'),
        ('recovered', 'Fully Recovered')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='injuries')
    injury_type = models.CharField(max_length=50, choices=INJURY_CHOICES)
    injury_description = models.TextField()

    injury_date = models.DateField()
    expected_recovery_date = models.DateField(null=True, blank=True)
    recovery_stage = models.CharField(max_length=50, choices=RECOVERY_STAGE_CHOICES, default='acute')

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        status = "Active" if self.is_active else "Recovered"
        return f"{self.user.username} - {self.injury_type} ({status})"

    class Meta:
        db_table = "injury_profiles"
        ordering = ['-created_at']
    
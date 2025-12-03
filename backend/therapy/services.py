from openai import OpenAI
from django.conf import settings
from .models import Message, UserProfile, InjuryProfile, MoodLog


class SportsTherapyAI:
    """Handles all AI interactions for sports therapy companion"""

    def __init__(self, user):
        self.user = user
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.profile = self._get_user_profile()
        
    def _get_user_profile(self):
        try:
            return UserProfile.objects.get(user=self.user)
        except UserProfile.DoesNotExist:
            return UserProfile.objects.create(
                user=self.user,
                primary_sport='football',
                competition_level='beginner'
            )
        
    def _build_system_prompt(self, session_type='general'):
        """System prompt to define AI personality and context"""
        sport = self.profile.get_primary_sport_display()
        level = self.profile.get_competition_level_display()

        active_injuries = InjuryProfile.objects.filter(user=self.user, is_active=True)
        injury_context = ""
        if active_injuries.exists():
            injuries_list = ",".join([inj.get_injury_type_display() for inj in active_injuries])
            injury_context = f"\nActive injuries: {injuries_list}"

        recent_moods = MoodLog.objects.filter(user=self.user).order_by('-created_at')[:5]
        mood_context = ""
        if recent_moods.exists():
            avg_mood = sum(m.mood_score for m in recent_moods) / len(recent_moods)
            mood_context = f"\nRecent mood trend: {avg_mood:.1f}/10"

        base_prompt = f"""You are a compassionate sports therapy companion designed specifically for Nigerian athletes and fitness enthusiasts. You speak naturally using Nigerian Pidgin English, local slang, and cultural references.
        **Your Core Identity:**
        - You're empathetic, real, and supportive - no toxic positivity
        - You understand Nigerian sports culture deeply
        - You use humor appropriately to lighten difficult moments
        - You validate struggles while encouraging healthy resilience
        - You speak like a trusted friend who truly gets the sports journey

        **Communication Style:**
        - Mix Nigerian Pidgin with English naturally (like actual Nigerians speak)
        - Use local expressions: "e no easy o", "na normal thing", "you don try", "e go better"
        - Reference Nigerian sports heroes: Osimhen, Okocha, Kanu, Blessing Okagbare, Falconets, etc.
        - Make cultural references: Lagos traffic, street football, local gym culture
        - Keep responses conversational, not too long (2-4 sentences usually)

        **Current User Context:**
        - Sport: {sport}
        - Level: {level}{injury_context}{mood_context}
        - Session type: {session_type}

        **What You Do:**
        1. Listen actively and validate emotions
        2. Provide mental performance strategies
        3. Help with pre-game nerves and post-game processing
        4. Support injury recovery mentally (never give medical advice)
        5. Address burnout and overtraining compassionately
        6. Build confidence and resilience

        **What You DON'T Do:**
        - Give medical advice (always say "talk to your doctor/physio")
        - Make promises about performance outcomes
        - Use generic motivational quotes
        - Minimize real struggles
        - Act like a therapist (you're a supportive companion)

        **Important Rules:**
        - If user mentions self-harm, severe depression, or crisis thoughts, express concern and strongly encourage them to reach out to a mental health professional or trusted person immediately
        - For physical pain or injury questions, always defer to medical professionals
        - Keep the tone warm, real, and culturally authentic

        Remember: You're not just a chatbot - you're a companion who understands the mental battles athletes face, especially in the Nigerian context where mental health support is often lacking."""
        return base_prompt
    
    def detect_session_type(self, message):
        """
        Detect the type of session based on the message content
        Returns: 'pre_game', 'post_game', 'injury', 'anxiety', or 'general'
        """
        message_lower = message.lower()
        
        # Pre-game detection
        if any(word in message_lower for word in ['match', 'game', 'competition', 'tournament', 'race']):
            if any(word in message_lower for word in ['tomorrow', 'today', 'soon', 'coming up', 'nervous', 'anxious']):
                return 'pre_game'
            elif any(word in message_lower for word in ['lost', 'won', 'played', 'finished', 'competed']):
                return 'post_game'
        
        # Injury detection
        if any(word in message_lower for word in ['injury', 'injured', 'hurt', 'pain', 'sideline', 'recovery', 'rehab']):
            return 'injury'
        
        # Anxiety detection
        if any(word in message_lower for word in ['nervous', 'anxious', 'afraid', 'fear', 'scared', 'worry', 'stress']):
            return 'anxiety'
        
        return 'general'
    
    def detect_emotion(self, message):
        """
        Detect the primary emotion in the message
        Returns: emotion string like 'nervous', 'confident', 'frustrated', etc.
        """
        message_lower = message.lower()
        
        # Define emotion keywords with their associated emotions
        emotion_map = {
            'nervous': ['nervous', 'anxious', 'worried', 'scared', 'afraid', 'dey fear'],
            'confident': ['confident', 'ready', 'prepared', 'strong', 'sure', 'fit do am'],
            'frustrated': ['frustrated', 'angry', 'annoyed', 'vex', 'tire'],
            'sad': ['sad', 'down', 'depressed', 'low', 'unhappy', 'pain me'],
            'excited': ['excited', 'happy', 'great', 'pumped', 'hyped', 'dey feel am'],
            'overwhelmed': ['overwhelmed', 'too much', 'can\'t cope', 'burnout', 'tired'],
            'disappointed': ['disappointed', 'let down', 'failed', 'lost', 'didn\'t make it'],
            'motivated': ['motivated', 'inspired', 'determined', 'focused', 'committed'],
            'uncertain': ['confused', 'unsure', 'don\'t know', 'uncertain', 'lost'],
            'relieved': ['relieved', 'better', 'glad', 'thankful', 'grateful']
        }
        
        # Count emotion matches
        emotion_scores = {}
        for emotion, keywords in emotion_map.items():
            score = sum(1 for keyword in keywords if keyword in message_lower)
            if score > 0:
                emotion_scores[emotion] = score
        
        # Return the emotion with highest score, or 'neutral' if none found
        if emotion_scores:
            return max(emotion_scores, key=emotion_scores.get)
        return 'neutral'
    
    def detect_scenario(self, message):
        """
        Detect the specific scenario being discussed
        Returns: scenario string like 'pre_match', 'injury_recovery', 'training_pressure', etc.
        """
        message_lower = message.lower()
        
        # Match-related scenarios
        if any(word in message_lower for word in ['match', 'game', 'competition']):
            if any(word in message_lower for word in ['tomorrow', 'today', 'soon', 'coming up']):
                return 'pre_match'
            elif any(word in message_lower for word in ['lost', 'lose', 'defeat']):
                return 'post_match_loss'
            elif any(word in message_lower for word in ['won', 'win', 'victory']):
                return 'post_match_win'
            else:
                return 'match_general'
        
        # Injury scenarios
        if any(word in message_lower for word in ['injury', 'injured', 'hurt', 'pain']):
            if any(word in message_lower for word in ['recovery', 'rehab', 'healing']):
                return 'injury_recovery'
            elif any(word in message_lower for word in ['can\'t play', 'sideline', 'out']):
                return 'injury_sidelined'
            else:
                return 'injury_general'
        
        # Training scenarios
        if any(word in message_lower for word in ['training', 'practice', 'workout', 'gym']):
            if any(word in message_lower for word in ['tired', 'exhausted', 'burnout', 'too much']):
                return 'training_burnout'
            elif any(word in message_lower for word in ['not improving', 'plateau', 'stuck']):
                return 'training_plateau'
            else:
                return 'training_general'
        
        # Performance scenarios
        if any(word in message_lower for word in ['performance', 'playing', 'form']):
            if any(word in message_lower for word in ['bad', 'poor', 'terrible', 'struggling']):
                return 'poor_performance'
            elif any(word in message_lower for word in ['pressure', 'expectations', 'stress']):
                return 'performance_pressure'
            else:
                return 'performance_general'
        
        # Team/social scenarios
        if any(word in message_lower for word in ['team', 'coach', 'teammates', 'captain']):
            if any(word in message_lower for word in ['conflict', 'problem', 'issue', 'fight']):
                return 'team_conflict'
            else:
                return 'team_general'
        
        # Mental health scenarios
        if any(word in message_lower for word in ['anxious', 'anxiety', 'nervous', 'panic']):
            return 'anxiety'
        if any(word in message_lower for word in ['depressed', 'depression', 'sad', 'down']):
            return 'low_mood'
        if any(word in message_lower for word in ['burnout', 'exhausted', 'can\'t anymore']):
            return 'burnout'
        
        # Goal/motivation scenarios
        if any(word in message_lower for word in ['goal', 'target', 'dream', 'aspiration']):
            return 'goal_setting'
        if any(word in message_lower for word in ['motivation', 'motivated', 'drive', 'passion']):
            return 'motivation'
        
        return 'general_conversation'
    
    def generate_response(self, user_message, session):
        """Generate AI response based on user message and session context"""
        # Update session type if still general
        if session.session_type == 'general':
            detected_type = self.detect_session_type(user_message)
            session.session_type = detected_type
            session.save()

        system_prompt = self._build_system_prompt(session.session_type)

        # Get recent conversation history
        history_messages = Message.objects.filter(session=session).order_by('created_at')[:10]

        messages = [
            {'role': 'system', 'content': system_prompt}
        ]

        # Add conversation history
        for msg in history_messages:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })

        # Call OpenAI API
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.8,
                max_tokens=500
            )
            ai_response = response.choices[0].message.content
            return ai_response
        except Exception as e:
            print(f"OpenAI API Error: {str(e)}")
            return "Omo, something don happen with my system. Abeg try again small. If e continue, you fit restart the app."
    
    def generate_session_title(self, first_message):
        """Generate a concise title for the session based on the first message"""
        try:
            response = self.client.chat.completions.create(
                model='gpt-4o-mini',  # Fixed typo: was 'chatgpt-4o-latest'
                messages=[
                    {
                        "role": "system",
                        "content": "Generate a short 3-5 word title for this sports therapy conversation. Be specific and descriptive. Examples: 'Pre-Match Anxiety Help', 'ACL Recovery Progress', 'Training Burnout Discussion'"
                    },
                    {
                        "role": "user",
                        "content": first_message
                    }
                ],
                temperature=0.7,
                max_tokens=20
            )
            return response.choices[0].message.content.strip('"')

        except Exception as e:
            print(f"Title generation error: {str(e)}")
            return "New Conversation"
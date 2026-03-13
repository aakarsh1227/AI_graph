from django.db import models

class ChatMessage(models.Model):
    user_message = models.TextField()
    ai_response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __clstr__(self):
        return f"Chat at {self.timestamp}"
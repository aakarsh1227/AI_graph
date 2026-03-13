from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .ai_graph import ai_app
from .models import ChatMessage 

# This is the 'index' function the error is complaining about!
def index(request):
    """Serves the basic frontend HTML."""
    return render(request, 'index.html')

class ChatView(APIView):
    def post(self, request):
        user_message = request.data.get('message')
        if not user_message:
            return Response({"error": "No message"}, status=400)

        try:
            # 1. Run LangGraph logic
            inputs = {"question": user_message, "category": "", "final_answer": ""}
            result = ai_app.invoke(inputs)
            ai_reply = result["final_answer"]

            # 2. SAVE TO DATABASE (The part we added for your resume)
            ChatMessage.objects.create(
                user_message=user_message,
                ai_response=ai_reply
            )

            return Response({"reply": ai_reply})
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
    def get(self, request):
        """Fetch the last 10 messages for the frontend history"""
        history = ChatMessage.objects.all().order_by('-timestamp')[:10]
        data = [{"user": c.user_message, "ai": c.ai_response} for c in reversed(history)]
        return Response(data)
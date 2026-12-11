
import json

from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count

from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.contrib.admin.views.decorators import staff_member_required

from .models import FAQ, ChatHistory
from .ml_matcher import find_best_faq


# ==========================================
# STUDENT CHATBOT HOMEPAGE
# ==========================================

def home(request):

    return render(request, 'chatbot/index.html')


# ==========================================
# CHATBOT API - ML POWERED
# ==========================================

@require_POST
@csrf_protect
def chat_api(request):

    try:
        data = json.loads(request.body)

        user_message = data.get('message', '').strip()

        if not isinstance(user_message, str) or not user_message:
            return JsonResponse({
                'success': False,
                'answer': 'Please enter a question.'
            }, status=400)

        original_message = user_message
        message_lower = user_message.lower().strip()

        # Create or retrieve student session
        if not request.session.session_key:
            request.session.create()

        session_key = request.session.session_key

        # Retrieve previous 5 conversations
        previous_chats = list(
            ChatHistory.objects.filter(
                session_key=session_key
            ).order_by('-created_at')[:5]
        )

        # ==================================
        # GREETING RECOGNITION
        # ==================================

        greetings = [
            'hi',
            'hello',
            'hey',
            'good morning',
            'good afternoon',
            'good evening'
        ]

        if message_lower in greetings:

            answer = (
                "Hello! Welcome to Sharnbasva University. "
                "I'm your university AI Assistant. "
                "How can I help you today? "
                "You can ask me about admissions, courses, "
                "fees, scholarships and campus facilities."
            )

            category = "Greeting"
            matched_question = ""
            confidence = 1.0

        else:

            # ==================================
            # FOLLOW-UP QUESTION DETECTION
            # ==================================

            contextual_message = message_lower

            followup_words = [
                'what about',
                'how about',
                'tell me more',
                'and what',
                'their',
                'them',
                'those',
                'these',
                'that',
                'it'
            ]

            is_followup = any(
                word in message_lower
                for word in followup_words
            )

            # Use previous question for short
            # context-dependent follow-up queries
            if is_followup and previous_chats:

                previous_question = previous_chats[0].question

                contextual_message = (
                    previous_question + " " + message_lower
                )

            # ==================================
            # ML FAQ MATCHING
            # ==================================

            best_match, best_score = find_best_faq(
                contextual_message
            )

            confidence = round(best_score, 3)

            if best_match and best_score >= 0.20:

                answer = best_match.answer
                category = best_match.category
                matched_question = best_match.question

            else:

                answer = (
                    "Thank you for contacting Sharnbasva University. "
                    "I couldn't find a sufficiently matching answer "
                    "in my university FAQ database. "
                    "Please try asking about admissions, courses, "
                    "eligibility, fees, scholarships or hostel facilities. "
                    "For other information, please contact the "
                    "university administration."
                )

                category = "General"
                matched_question = ""

        # ==================================
        # SAVE CHAT HISTORY
        # ==================================

        ChatHistory.objects.create(
            session_key=session_key,
            question=original_message,
            answer=answer
        )

        # ==================================
        # JSON RESPONSE
        # ==================================

        return JsonResponse({
            'success': True,
            'answer': answer,
            'category': category,
            'matched_question': matched_question,
            'confidence': confidence
        })

    except json.JSONDecodeError:

        return JsonResponse({
            'success': False,
            'answer': 'Invalid JSON request.'
        }, status=400)

    except Exception as error:

        print("CHATBOT ERROR:", error)

        return JsonResponse({
            'success': False,
            'answer': 'Something went wrong. Please try again.'
        }, status=500)


# ==========================================
# STUDENT CHAT HISTORY API
# ==========================================

def chat_history_api(request):

    if not request.session.session_key:
        return JsonResponse({
            'success': True,
            'history': []
        })

    session_key = request.session.session_key

    chats = ChatHistory.objects.filter(
        session_key=session_key
    ).order_by('-created_at')[:50]

    history = []

    for chat in chats:

        history.append({
            'question': chat.question,
            'answer': chat.answer,
            'created_at': chat.created_at.strftime(
                '%d-%m-%Y %I:%M %p'
            )
        })

    return JsonResponse({
        'success': True,
        'history': history
    })


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@staff_member_required(login_url='login')
def dashboard(request):

    # Total FAQs

    total_faqs = FAQ.objects.count()

    # Total conversations

    total_conversations = ChatHistory.objects.count()

    # Recent conversations

    recent_chats = ChatHistory.objects.order_by('-id')[:10]

    # Frequently asked questions

    question_stats = list(

        ChatHistory.objects

        .values('question')

        .annotate(total=Count('id'))

        .order_by('-total')[:5]

    )

    # Chart labels

    chart_labels = [

        item['question']

        for item in question_stats

    ]

    # Chart values

    chart_values = [

        item['total']

        for item in question_stats

    ]

    context = {

        'total_faqs': total_faqs,

        'total_conversations': total_conversations,

        'recent_chats': recent_chats,

        'question_stats': question_stats,

        'chart_labels': chart_labels,

        'chart_values': chart_values,

    }

    return render(

        request,

        'chatbot/dashboard.html',

        context

    )


# ==========================================
# START NEW CHAT SESSION
# ==========================================

@require_POST
@csrf_protect
def new_chat_api(request):

    # End the current session
    # Previous ChatHistory records remain saved

    request.session.flush()

    return JsonResponse({
        'success': True,
        'message': 'New conversation started.'
    })


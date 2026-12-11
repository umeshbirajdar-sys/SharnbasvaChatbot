
from django.contrib import admin
from .models import FAQ, ChatHistory


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):

    list_display = (
        'question',
        'category',
        'is_active',
        'created_at'
    )

    list_filter = ('category', 'is_active')

    search_fields = ('question', 'answer', 'keywords')


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):

    list_display = (
        'question',
        'answer_preview',
        'created_at'
    )

    search_fields = ('question', 'answer')

    list_filter = ('created_at',)

    readonly_fields = (
        'question',
        'answer',
        'created_at'
    )

    def answer_preview(self, obj):
        return obj.answer[:80]

    answer_preview.short_description = 'Chatbot Answer'


from django.db import models


class FAQ(models.Model):

    CATEGORY_CHOICES = [
        ('University', 'University'),
        ('Admission', 'Admission'),
        ('Courses', 'Courses'),
        ('Eligibility', 'Eligibility'),
        ('Fees', 'Fees'),
        ('Scholarship', 'Scholarship'),
        ('Hostel', 'Hostel'),
        ('Placement', 'Placement'),
        ('Facilities', 'Facilities'),
        ('Contact', 'Contact'),
    ]

    question = models.CharField(max_length=500)

    answer = models.TextField()

    category = models.CharField(
        max_length=100,
        choices=CATEGORY_CHOICES,
        default='University'
    )

    keywords = models.CharField(
        max_length=500,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question

    class Meta:
        verbose_name = "Chatbot FAQ"
        verbose_name_plural = "Chatbot FAQs"
        ordering = ['category', 'question']



class ChatHistory(models.Model):

    session_key = models.CharField(
        max_length=40,
        db_index=True,
        blank=True
    )

    question = models.TextField()

    answer = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question[:50]

    class Meta:
        verbose_name = "Chat History"
        verbose_name_plural = "Chat Histories"
        ordering = ['-created_at']


import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import FAQ


# ==========================================
# TEXT PREPROCESSING
# ==========================================

def preprocess_text(text):

    text = str(text or "").lower()

    # Remove special characters
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ==========================================
# ML-BASED FAQ MATCHING
# ==========================================

def find_best_faq(user_message):

    faqs = list(
        FAQ.objects.filter(is_active=True)
    )

    if not faqs:
        return None, 0.0

    user_message = preprocess_text(user_message)

    if not user_message:
        return None, 0.0

    documents = []

    for faq in faqs:

        question = preprocess_text(faq.question)
        keywords = preprocess_text(faq.keywords)

        # Give more importance to FAQ questions
        document = f"{question} {question} {keywords}"

        documents.append(document)

    try:

        # ==================================
        # WORD-BASED TF-IDF
        # ==================================

        word_vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w+\b"
        )

        faq_word_vectors = word_vectorizer.fit_transform(
            documents
        )

        user_word_vector = word_vectorizer.transform([
            user_message
        ])

        word_scores = cosine_similarity(
            user_word_vector,
            faq_word_vectors
        ).flatten()

        # ==================================
        # CHARACTER-BASED TF-IDF
        # ==================================

        char_vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            sublinear_tf=True
        )

        faq_char_vectors = char_vectorizer.fit_transform(
            documents
        )

        user_char_vector = char_vectorizer.transform([
            user_message
        ])

        char_scores = cosine_similarity(
            user_char_vector,
            faq_char_vectors
        ).flatten()

        # ==================================
        # COMBINE SIMILARITY SCORES
        # ==================================

        final_scores = (
            0.75 * word_scores +
            0.25 * char_scores
        )

        # ==================================
        # FIND BEST FAQ
        # ==================================

        best_index = final_scores.argmax()

        best_score = float(
            final_scores[best_index]
        )

        best_faq = faqs[best_index]

        return best_faq, best_score

    except ValueError:

        return None, 0.0

from src.faq_suggester import SuggestRequest, choose_suggestion


def test_deadline_question_selects_the_related_faq_and_rejects_weak_matches():
    request = SuggestRequest(question="How do I follow up on a deadline?", matter_type="intake", deadline_days=2)
    candidates = [
        {"question": "How do I follow up on a deadline?", "answer": "Set a reminder and contact the matter owner."},
        {"question": "Where is the signed document?", "answer": "Use the signed delivery link."},
    ]
    selected = choose_suggestion(request, candidates, [{"index": 0, "relevance_score": 0.91}])
    assert selected is not None
    assert selected.answer == "Set a reminder and contact the matter owner."
    assert choose_suggestion(request, candidates, [{"index": 1, "relevance_score": 0.40}]) is None

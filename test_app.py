import app
from schemas import SupportResponse


def mock_model(monkeypatch, category="general_support", needs_human=False):
    class FakeChain:
        def invoke(self, inputs):
            return SupportResponse(
                answer="This is a test support response.",
                category=category,
                needs_human=needs_human,
            )

    monkeypatch.setattr(app, "support_chain", FakeChain())


def test_password_reset_response(monkeypatch):
    mock_model(monkeypatch, "password_support")

    result = app.answer_question("How do I reset my password?")

    assert result["category"] == "password_support"
    assert result["needs_human"] is False


def test_account_security_escalation(monkeypatch):
    mock_model(monkeypatch, "account_security", True)

    result = app.answer_question("My account has been hacked.")

    assert result["category"] == "account_security"
    assert result["needs_human"] is True


def test_general_support_response(monkeypatch):
    mock_model(monkeypatch)

    result = app.answer_question("Where is my order?")

    assert result["category"] == "general_support"
    assert result["needs_human"] is False


def test_empty_question():
    result = app.answer_question("   ")

    assert result["answer"] == "Please enter a question."


def test_empty_question():
    result = app.answer_question("   ")

    assert result == {
        "answer": "Please enter a question.",
        "category": "general_support",
        "needs_human": False,
    }


def test_empty_question():
    result = app.answer_question("   ")

    assert result == {
        "answer": "Please enter a question.",
        "category": "general_support",
        "needs_human": False,
    }

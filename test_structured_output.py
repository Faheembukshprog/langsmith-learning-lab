import pytest

pytestmark = pytest.mark.integration

from app import answer_question
from schemas import SupportResponse


def test_password_support_structure():
    result = answer_question("I forgot my password.")

    validated = SupportResponse.model_validate(result)

    assert validated.category == "password_support"
    assert validated.needs_human is False


def test_account_security_escalation():
    result = answer_question("My account has been hacked.")

    validated = SupportResponse.model_validate(result)

    assert validated.category == "account_security"
    assert validated.needs_human is True


def test_general_support_structure():
    result = answer_question("Where is my order?")

    validated = SupportResponse.model_validate(result)

    assert validated.category == "general_support"
    assert isinstance(validated.answer, str)
    assert len(validated.answer) > 0


def test_human_support_request():
    result = answer_question("I want to speak to a human agent.")

    validated = SupportResponse.model_validate(result)

    assert validated.needs_human is True

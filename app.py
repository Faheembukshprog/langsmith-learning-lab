import os
from schemas import SupportResponse

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import traceable, tracing_context

load_dotenv()

os.environ.setdefault("LANGSMITH_TRACING", "true")
os.environ.setdefault(
    "LANGSMITH_PROJECT",
    "langsmith-learning-support",
)
os.environ.setdefault(
    "LANGSMITH_ENDPOINT",
    "https://apac.api.smith.langchain.com",
)

def get_support_category(question: str) -> str:
    """Classify a support question using simple rules."""
    question_lower = question.lower()

    reset_phrases = [
        "password reset",
        "reset my password",
        "reset password",
        "forgot my password",
        "forgot password",
        "change my password",
        "change password",
        "cannot log in",
        "can't log in",
        "cannot login",
        "can't login",
        "cannot sign in",
        "can't sign in",
        "unable to log in",
        "unable to login",
        "unable to sign in",
    ]

    if any(phrase in question_lower for phrase in reset_phrases):
        return "password_support"

    return "general_support"


MODEL_NAME = "gemini-3.5-flash-lite"

prompt = ChatPromptTemplate.from_messages(
    [
        
(
    "system",
    "You are a customer support assistant. "
    "Answer clearly, politely, and honestly. "
    "Never invent account details or claim actions were completed. "
    "You cannot access customer accounts, check orders, or transfer customers. "
    "Classify password reset and login problems as password_support. "
    "Classify hacked accounts, suspicious activity, and account "
    "compromise as account_security. "
    "Classify all other questions as general_support. "
    "Set needs_human to true when a customer requests a human agent "
    "or reports a compromised account. "
    "When needs_human is true, explain that human assistance is required. "
    "Never say a transfer is happening, ask the customer to hold, "
    "or imply that a human agent has been contacted. "
    "For order inquiries, explain that you cannot access order records "
    "and ask for the order number if appropriate."
),

        ("human", "{question}"),
    ]
)

model = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
)

structured_model = model.with_structured_output(SupportResponse)

support_chain = prompt | structured_model


@traceable(name="support_assistant")
def answer_question(question: str) -> dict:
    """Answer a customer support question using structured Gemini output."""
    question = question.strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "category": "general_support",
            "needs_human": False,
        }

    response = support_chain.invoke({"question": question})

    return response.model_dump()


if __name__ == "__main__":
    question = input("Ask support: ").strip()

    with tracing_context(
        metadata={"model": MODEL_NAME},
        tags=["gemini", "customer-support"],
    ):
        result = answer_question(question)

    print("\nAssistant:", result["answer"])

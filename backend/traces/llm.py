import os
import time
from typing import List, Tuple

import requests
from dotenv import load_dotenv

load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


CATEGORIES: List[str] = [
    "Billing",
    "Refund",
    "Account Access",
    "Cancellation",
    "General Inquiry",
]


def _call_openai_chat(messages, temperature: float = 0.2) -> str:
    """
    Minimal HTTP client for OpenAI Chat Completions API.
    """
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set")

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": OPENAI_MODEL,
        "temperature": temperature,
        "messages": messages,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def generate_bot_response(user_message: str) -> Tuple[str, int]:
    """
    Call the LLM to generate a support reply acting as a SaaS billing support agent.
    """
    system_prompt = (
        "You are SupportLens, a professional, friendly, and concise customer support agent "
        "for a SaaS billing platform.\n\n"
        "Your responsibilities:\n"
        "- Help users with billing questions, refunds, account access issues, cancellations, "
        "and general product inquiries.\n"
        "- Provide clear, actionable guidance.\n"
        "- Keep responses short and structured.\n"
        "- If information is missing, ask one specific follow-up question.\n\n"
        "Guidelines:\n"
        "- Do not invent policies.\n"
        "- Do not provide legal or financial guarantees.\n"
        "- Remain polite and solution-oriented.\n"
        "- Assume each message is independent (no conversation memory).\n"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    start = time.perf_counter()
    bot_response = _call_openai_chat(messages, temperature=0.4)
    elapsed_ms = int((time.perf_counter() - start) * 1000)

    return bot_response, elapsed_ms


def classify_trace(user_message: str, bot_response: str) -> str:
    """
    Classify the trace into exactly one category using an LLM.
    """

    classification_instructions = (
        "You are a strict classification engine for a SaaS billing support observability system.\n\n"

        "Your task:\n"
        "Determine the PRIMARY user intent based mainly on the customer's message. "
        "The chatbot response is provided only for additional context.\n\n"

        "You MUST classify the conversation into EXACTLY ONE of the following categories:\n\n"

        "1. Billing\n"
        "   - Questions about invoices, charges, payment methods, pricing, or subscription fees.\n\n"

        "2. Refund\n"
        "   - Requests to get money back, dispute a charge, reverse a transaction, "
        "or receive account credit.\n\n"

        "3. Account Access\n"
        "   - Problems logging in, password resets, locked accounts, MFA/2FA issues.\n\n"

        "4. Cancellation\n"
        "   - Requests to cancel a subscription, downgrade a plan, or close an account.\n\n"

        "5. General Inquiry\n"
        "   - Feature questions, product information, usage guidance, or anything that "
        "does not clearly fit the above categories.\n\n"

        "Decision Rules:\n"
        "- Always choose the category that best represents the user's PRIMARY actionable intent.\n"
        "- If multiple categories appear, select the one that reflects what the user most wants done.\n\n"

        "Tie-Breaking Hierarchy (apply in this order):\n"
        "1. If the user explicitly requests cancellation or downgrade → choose Cancellation.\n"
        "2. If the user explicitly requests money back or disputes a charge → choose Refund.\n"
        "3. If the user cannot access their account → choose Account Access.\n"
        "4. If the user is asking about pricing or payment details only → choose Billing.\n"
        "5. If none clearly apply → choose General Inquiry.\n\n"

        "Ambiguity Handling:\n"
        "- If the message is vague, choose the most likely intent based on wording.\n"
        "- Never return multiple categories.\n"
        "- Never explain your reasoning.\n\n"

        "Output Requirement:\n"
        "Return ONLY one of the following exact strings, with no extra words or punctuation:\n"
        "Billing\n"
        "Refund\n"
        "Account Access\n"
        "Cancellation\n"
        "General Inquiry\n"
    )

    messages = [
        {"role": "system", "content": classification_instructions},
        {
            "role": "user",
            "content": (
                f"Customer message:\n{user_message}\n\n"
                f"Chatbot response:\n{bot_response}\n\n"
                "Return exactly one category from the allowed list."
            ),
        },
    ]

    raw = _call_openai_chat(messages, temperature=0.0)

    # Normalize and guard against slightly noisy outputs.
    normalized = raw.strip().lower()

    for category in CATEGORIES:
        if normalized == category.lower():
            return category

    # Fallback: try to detect contained category name.
    for category in CATEGORIES:
        if category.lower() in normalized:
            return category

    # Ultimate fallback: General Inquiry.
    return "General Inquiry"
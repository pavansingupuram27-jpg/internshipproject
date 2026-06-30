import os
import re
from typing import Any

from dotenv import load_dotenv

load_dotenv()


class ChatbotService:
    """A lightweight FAQ-aware chatbot with optional Hugging Face model support."""

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or os.getenv("MODEL_NAME", "microsoft/DialoGPT-small")
        self.context_history: list[dict[str, str]] = []
        self.model_ready = False
        self.model_error = ""
        self.tokenizer: Any = None
        self.model: Any = None
        self._load_model()

    def _load_model(self) -> None:
        """Try to load a lightweight conversational model from Hugging Face."""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer

            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_name)

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            self.model_ready = True
            self.model_error = ""
        except Exception as exc:  # pragma: no cover - depends on runtime environment
            self.model_ready = False
            self.model_error = str(exc)

    def add_exchange(self, user_message: str, bot_response: str) -> None:
        """Store a recent conversation pair for simple context maintenance."""
        self.context_history.append({"user": user_message, "bot": bot_response})
        if len(self.context_history) > 8:
            self.context_history = self.context_history[-8:]

    def clear_context(self) -> None:
        """Reset conversation context."""
        self.context_history.clear()

    def generate_reply(self, user_message: str) -> str:
        """Generate a response from FAQ rules, context, or transformer model."""
        normalized_message = user_message.strip()
        if not normalized_message:
            return "Please enter a question so I can help you."

        faq_reply = self._handle_faq(normalized_message)
        if faq_reply:
            return faq_reply

        greeting_reply = self._handle_greeting(normalized_message)
        if greeting_reply:
            return greeting_reply

        if self.model_ready:
            try:
                generated = self._generate_with_model(normalized_message)
                if generated:
                    return generated
            except Exception:
                pass

        return self._fallback_response(normalized_message)

    def _handle_faq(self, message: str) -> str | None:
        """Handle common FAQ questions using keyword detection."""
        lowered = message.lower()

        if any(term in lowered for term in ["working hour", "working hours", "open", "closed", "office hour"]):
            return "Our support team is available Monday to Friday from 9:00 AM to 6:00 PM."

        if any(term in lowered for term in ["contact support", "reach support", "support team", "help"]):
            return "You can reach support at support@ai-chatbot.example or call +1-800-555-0199."

        if any(term in lowered for term in ["where are you located", "location", "address", "office"]):
            return "We are located at 123 Innovation Avenue, Seattle, WA 98101."

        if any(term in lowered for term in ["reset password", "forgot password", "password"]):
            return "To reset your password, click 'Forgot Password' on the sign-in page and follow the email instructions."

        if any(term in lowered for term in ["track my order", "tracking", "order status"]):
            return "You can track your order from the Orders section in your account dashboard or by using the tracking link sent by email."

        if any(term in lowered for term in ["refund", "refund policy", "money back"]):
            return "Refunds are available within 30 days of purchase for unused products in their original condition."

        if any(term in lowered for term in ["shipping", "delivery", "ship"]):
            return "Standard shipping usually takes 3-5 business days, while expedited shipping takes 1-2 business days."

        return None

    def _handle_greeting(self, message: str) -> str | None:
        """Respond politely to greetings and common social phrases."""
        lowered = message.lower()
        if any(term in lowered for term in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]):
            return "Hello! I’m here to help with support questions, FAQs, and account assistance."
        if any(term in lowered for term in ["thank you", "thanks", "appreciate"]):
            return "You’re very welcome. Please let me know if you need anything else."
        if any(term in lowered for term in ["bye", "goodbye", "see you"]):
            return "Goodbye! Feel free to come back anytime if you need more help."
        return None

    def _generate_with_model(self, user_message: str) -> str:
        """Use the transformer model to generate a response based on recent context."""
        history_prompt = ""
        for exchange in self.context_history[-4:]:
            history_prompt += f"User: {exchange['user']}\nBot: {exchange['bot']}\n"

        prompt = f"{history_prompt}User: {user_message}\nBot:"
        inputs = self.tokenizer(prompt, return_tensors="pt")
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=60,
            temperature=0.8,
            top_p=0.95,
            do_sample=True,
            pad_token_id=self.tokenizer.eos_token_id,
        )

        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = generated_text.split("Bot:")[-1].strip()
        response = re.sub(r"\s+", " ", response).strip()
        if response and response.lower() not in {"user:", "bot:"}:
            return response
        return ""

    def _fallback_response(self, message: str) -> str:
        """Return a friendly fallback message when no FAQ or model response is available."""
        if self.model_error:
            return (
                "I’m here to assist with common support questions. "
                "You can ask about working hours, support contact, refunds, shipping, or order tracking."
            )
        return (
            f"Thanks for asking about '{message}'. "
            "I can help with support hours, account recovery, refunds, shipping, or order tracking."
        )

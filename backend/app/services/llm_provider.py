"""Provider-agnostic LLM abstraction (Groq / OpenAI-compatible / clearly labeled Demo Mode)."""
from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional, Tuple

import httpx

from ..config import get_settings


class LLMProvider:
    def __init__(self):
        self.settings = get_settings()

    @property
    def mode(self) -> str:
        return self.settings.effective_provider

    @property
    def is_simulated(self) -> bool:
        return self.mode == "demo"

    def estimate_cost(self, prompt_chars: int, output_chars: int) -> Tuple[int, float]:
        est_in = max(1, prompt_chars // 4)
        est_out = max(1, output_chars // 4)
        if self.is_simulated:
            return (est_in + est_out, 0.0)
        cost = (
            (est_in / 1_000_000) * self.settings.est_input_cost_per_1m
            + (est_out / 1_000_000) * self.settings.est_output_cost_per_1m
        )
        return (est_in + est_out, round(cost, 6))

    async def generate_grounded_reply(
        self,
        user_message: str,
        language: str,
        profile_summary: Dict[str, Any],
        citations: List[Dict[str, Any]],
        next_question: Optional[str],
        deterministic_reply: str,
    ) -> Tuple[str, str, int, float, float]:
        """Returns (reply_text, provider_used, est_tokens, est_cost_usd, latency_ms)."""
        start = time.perf_counter()

        if self.mode in ("groq", "openai"):
            api_key = self.settings.groq_api_key if self.mode == "groq" else self.settings.openai_api_key
            base_url = self.settings.groq_base_url if self.mode == "groq" else self.settings.openai_base_url
            model = self.settings.groq_model if self.mode == "groq" else self.settings.openai_model

            evidence_block = "\n".join(
                f"[{c['source_code']}] {c['title']} ({c['official_url']}): {c['excerpt']}"
                for c in citations
            ) or "NO VERIFIED EVIDENCE FOUND FOR THIS QUERY."

            lang_instruction = {
                "en": "Respond clearly in simple English.",
                "hi": "Respond clearly in simple Hindi (Devanagari script). Keep official URLs and acronyms (MSME, PAN, GSTIN, OTP) in English.",
                "hinglish": "Respond clearly in friendly, respectful Hinglish (Roman Hindi + English).",
            }.get(language, "Respond clearly in simple English.")

            system_prompt = (
                "You are MSME Saathi AI, a government-interface navigator for Indian MSMEs. "
                "STRICT RULES: "
                "1. Rely ONLY on the VERIFIED EVIDENCE provided below. Never invent fees, deadlines, phone numbers, emails, or mandatory document uploads. "
                "2. Never claim an application has been officially submitted or approved. "
                "3. Cite source codes like [SRC-UDYAM-01] when stating rules. "
                "4. If evidence is missing, explicitly state uncertainty and refer to official portal/DIC/CHAMPIONS. "
                "5. End by asking the NEXT_QUESTION verbatim if provided. "
                f"6. {lang_instruction}"
            )
            user_prompt = (
                f"USER MESSAGE: {user_message}\n\n"
                f"CURRENT STRUCTURED PROFILE: {json.dumps(profile_summary, ensure_ascii=False)}\n\n"
                f"VERIFIED EVIDENCE:\n{evidence_block}\n\n"
                f"SUGGESTED GROUNDED FACTS:\n{deterministic_reply}\n\n"
                f"NEXT_QUESTION: {next_question or 'None — proceed to checklist / mock application preview.'}"
            )

            try:
                async with httpx.AsyncClient(timeout=18.0) as client:
                    resp = await client.post(
                        f"{base_url}/chat/completions",
                        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "temperature": 0.15,
                            "max_tokens": 550,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    text = data["choices"][0]["message"]["content"].strip()
                    elapsed_ms = (time.perf_counter() - start) * 1000
                    usage = data.get("usage") or {}
                    total_tokens = int(usage.get("total_tokens", 0))
                    if total_tokens == 0:
                        total_tokens, cost = self.estimate_cost(len(system_prompt) + len(user_prompt), len(text))
                    else:
                        in_tok = int(usage.get("prompt_tokens", total_tokens // 2))
                        out_tok = int(usage.get("completion_tokens", total_tokens - in_tok))
                        cost = round(
                            (in_tok / 1_000_000) * self.settings.est_input_cost_per_1m
                            + (out_tok / 1_000_000) * self.settings.est_output_cost_per_1m,
                            6,
                        )
                    return text, self.mode, total_tokens, cost, round(elapsed_ms, 2)
            except Exception:
                # Safe graceful fallback to deterministic grounded engine
                elapsed_ms = (time.perf_counter() - start) * 1000
                tokens, _ = self.estimate_cost(len(user_message), len(deterministic_reply))
                fallback_note = (
                    "\n\n*(Note: Live LLM provider could not be reached; showing verified deterministic Demo Mode response.)*"
                )
                return deterministic_reply + fallback_note, "demo_fallback", tokens, 0.0, round(elapsed_ms, 2)

        elapsed_ms = (time.perf_counter() - start) * 1000
        tokens, cost = self.estimate_cost(len(user_message), len(deterministic_reply))
        return deterministic_reply, "demo", tokens, cost, round(elapsed_ms, 2)


def get_llm_provider() -> LLMProvider:
    return LLMProvider()

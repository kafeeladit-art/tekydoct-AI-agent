"""
TekydoCT AI Content Agent — Content generation using Google Gemini (google-genai).
"""

import json
import os
from pathlib import Path
from google import genai
from google.genai import types
from datetime import datetime


def load_brand_memory() -> dict:
    memory_path = Path(__file__).parent / "brand_memory.json"
    with open(memory_path, "r") as f:
        return json.load(f)


def build_system_prompt(memory: dict) -> str:
    company = memory["company"]
    tone = memory["tone_of_voice"]
    audience = memory["target_audience"]
    services = memory["services"]
    differentiators = memory["key_differentiators"]
    do_not = memory["do_not"]
    return f"""You are the AI content strategist for {company['name']}.

COMPANY: {company['description']}
Owner: {company['owner']} | Website: {company['website']}

SERVICES: {', '.join(services)}

TARGET AUDIENCE:
Primary: {', '.join(audience['primary'])}
Secondary: {', '.join(audience['secondary'])}

TONE:
- Overall: {tone['overall']}
- LinkedIn: {tone['linkedin']}
- Email: {tone['email']}
- Tender: {tone['tender_letters']}
- Follow-up: {tone['follow_up']}

DIFFERENTIATORS: {', '.join(differentiators)}
VALUES: {', '.join(memory['brand_values'])}

NEVER: {', '.join(do_not)}

Always write as {company['name']} using "we/our". Ground everything in Brunei government and Malaysian SME context."""


CONTENT_FORMATS = {
    "linkedin_short": {
        "label": "LinkedIn Post (Short)",
        "description": "150-250 word LinkedIn post. Strong hook in line 1, value in middle, CTA or question at end. 3-5 hashtags.",
        "platform": "LinkedIn"
    },
    "linkedin_long": {
        "label": "LinkedIn Article (Long)",
        "description": "600-900 word LinkedIn article. Compelling headline, structured sections, concrete examples, clear conclusion. 4-5 hashtags.",
        "platform": "LinkedIn"
    },
    "email_campaign": {
        "label": "Email Campaign",
        "description": "Subject line (max 60 chars) + preview text (max 100 chars) + body (200-300 words). One clear CTA.\nFormat:\nSUBJECT: ...\nPREVIEW: ...\n---\n[body]",
        "platform": "Email"
    },
    "tender_intro": {
        "label": "Tender Intro Letter",
        "description": "Formal 300-400 word tender introduction. Show understanding of client need first, position capabilities, close with value statement.",
        "platform": "Tender / Proposal"
    },
    "follow_up": {
        "label": "Follow-up Message",
        "description": "80-120 word follow-up after meeting or proposal. Warm, professional, action-oriented.",
        "platform": "Email / LinkedIn DM"
    },
    "cold_outreach": {
        "label": "Cold Outreach Message",
        "description": "100-150 word cold outreach. Relevant opening insight, clear value prop, low-friction CTA.",
        "platform": "Email / LinkedIn DM"
    }
}


class TekydoCTAgent:
    def __init__(self):
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        self.model = "gemini-2.0-flash"
        self.memory = load_brand_memory()
        self.system_prompt = build_system_prompt(self.memory)

    def _call(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                max_output_tokens=1500,
                temperature=0.75
            )
        )
        return response.text.strip()

    def generate_content(self, format_key: str, topic: str,
                         additional_context: str = "",
                         avoid_topics: list = None) -> dict:
        fmt = CONTENT_FORMATS[format_key]
        avoid_str = f"\nAvoid these recent topics: {', '.join(avoid_topics)}" if avoid_topics else ""
        prompt = f"""Generate a {fmt['label']} about:

TOPIC: {topic}
FORMAT: {fmt['description']}
PLATFORM: {fmt['platform']}
{f'CONTEXT: {additional_context}' if additional_context else ''}
{avoid_str}

Output content only — no meta-commentary."""

        return {
            "content": self._call(prompt),
            "format": format_key,
            "format_label": fmt["label"],
            "platform": fmt["platform"],
            "topic": topic,
            "additional_context": additional_context,
            "timestamp": datetime.now().isoformat(),
            "status": "pending_approval",
            "model": self.model,
            "tokens_used": 0
        }

    def regenerate_content(self, original: dict, feedback: str) -> dict:
        fmt = CONTENT_FORMATS[original["format"]]
        prompt = f"""Rewrite this {fmt['label']}:

---
{original['content']}
---

FEEDBACK: {feedback}

Apply the feedback and output revised content only."""
        updated = original.copy()
        updated["content"] = self._call(prompt)
        updated["status"] = "pending_approval"
        updated["regenerated"] = True
        updated["feedback_applied"] = feedback
        updated["timestamp"] = datetime.now().isoformat()
        return updated

    def suggest_topics(self, count: int = 5, recent_topics: list = None) -> list:
        avoid_str = f"Already covered (avoid): {', '.join(recent_topics)}" if recent_topics else ""
        themes = self.memory["content_themes"]
        prompt = f"""Suggest {count} specific content topics for TekydoCT (LinkedIn/email).

Themes: {', '.join(themes)}
{avoid_str}

Requirements: specific, actionable, relevant to Brunei govt or Malaysian SMEs.
Return ONLY a numbered list. No extra text."""

        raw = self._call(prompt)
        topics = []
        for line in raw.split("\n"):
            cleaned = line.strip().lstrip("0123456789.-) ").strip()
            if cleaned:
                topics.append(cleaned)
        return topics[:count]


_agent_instance = None

def get_agent() -> TekydoCTAgent:
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = TekydoCTAgent()
    return _agent_instance

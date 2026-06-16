"""
AI service — uses the Emergent Universal LLM key + emergentintegrations to call
Claude Sonnet 4.5. Flask routes are sync, so we wrap the async call with
asyncio.run().

Install:
    pip install emergentintegrations --extra-index-url https://d33sy5i8bnduwe.cloudfront.net/simple/
"""

import asyncio
import json
import os
import uuid

from emergentintegrations.llm.chat import LlmChat, UserMessage


SYSTEM_PROMPT = (
    "You are an experienced career counsellor for university students in tech & "
    "business fields. Given a student's profile (skills, interests, academics), "
    "you produce actionable, friendly, structured guidance. Always respond in "
    "the EXACT JSON schema requested by the user — no prose outside the JSON."
)


def _build_prompt(profile: dict, assessment: dict | None = None) -> str:
    payload = {
        "name": profile.get("name"),
        "degree": profile.get("degree"),
        "branch": profile.get("branch"),
        "year_of_study": profile.get("year_of_study"),
        "cgpa": profile.get("cgpa"),
        "skills": profile.get("skills"),
        "interests": profile.get("interests"),
        "bio": profile.get("bio"),
        "self_rated_skills": assessment or {},
    }
    return (
        "Analyse this student profile and return a JSON object with the schema:\n"
        "{\n"
        '  "top_careers": [ {"title": str, "fit_score": 0-100, "why": str} ],   // 4 items\n'
        '  "skill_gaps": [ {"skill": str, "current_level": "none|basic|intermediate|advanced", "target_level": str, "priority": "high|medium|low"} ],\n'
        '  "learning_path": [ {"step": int, "focus": str, "resources": [ {"title": str, "provider": str, "url": str} ]} ],\n'
        '  "summary": str  // 2-3 sentence encouragement\n'
        "}\n\n"
        "STUDENT PROFILE:\n"
        f"{json.dumps(payload, indent=2)}\n\n"
        "Return ONLY valid JSON. No markdown fences."
    )


async def _call_claude(api_key: str, prompt: str) -> str:
    chat = LlmChat(
        api_key=api_key,
        session_id=f"career-{uuid.uuid4()}",
        system_message=SYSTEM_PROMPT,
    ).with_model("anthropic", "claude-sonnet-4-5-20250929")

    resp = await chat.send_message(UserMessage(text=prompt))
    return resp if isinstance(resp, str) else str(resp)


def generate_career_recommendation(profile: dict, assessment: dict | None = None) -> dict:
    """
    Sync wrapper for Flask routes.
    Returns a dict like:
        { "ok": True, "data": {...parsed json...}, "raw": "..." }
        { "ok": False, "error": "...", "raw": "..." }
    """
    api_key = os.environ.get("EMERGENT_LLM_KEY", "")
    if not api_key:
        return {"ok": False, "error": "EMERGENT_LLM_KEY not configured in .env"}

    prompt = _build_prompt(profile, assessment)

    try:
        raw = asyncio.run(_call_claude(api_key, prompt))
    except Exception as e:
        return {"ok": False, "error": f"LLM call failed: {e}"}

    # Try to extract JSON
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        # remove possible "json\n" prefix
        if text.lower().startswith("json"):
            text = text[4:].lstrip()
    try:
        data = json.loads(text)
        return {"ok": True, "data": data, "raw": raw}
    except json.JSONDecodeError:
        return {"ok": False, "error": "Could not parse LLM JSON response", "raw": raw}

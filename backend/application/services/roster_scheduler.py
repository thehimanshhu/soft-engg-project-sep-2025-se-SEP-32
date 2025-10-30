import os
import json
from typing import Dict, Any, List
from datetime import datetime
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint


load_dotenv()


def _iso(dt: str) -> str:
    # normalize to ISO string; accept already-ISO
    try:
        return datetime.fromisoformat(dt.replace("Z", "+00:00")).isoformat()
    except Exception:
        return dt


class RosterSchedulerService:
    """Create and reschedule interview rosters using LLM with safe fallback."""

    def __init__(self):
        api_key = os.environ.get("HUGGINGFACE_API_KEY") or os.environ.get("HF_API_TOKEN")
        if not api_key:
            raise ValueError(
                "HUGGINGFACE_API_KEY (or HF_API_TOKEN) not found in environment variables. "
                "Please set your Hugging Face API key in the .env file."
            )

        hf_llm = HuggingFaceEndpoint(
            repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
            task="text-generation",
            huggingfacehub_api_token=api_key,
            max_new_tokens=900,
            temperature=0.2,
        )
        self.llm = ChatHuggingFace(llm=hf_llm)

        self.schedule_prompt = ChatPromptTemplate.from_template(
            (
                "You are an expert scheduling assistant. Create an interview roster assigning candidates to time slots and interviewers.\n"
                "Constraints:\n"
                "- Respect interviewer availability.\n- Avoid double-booking interviewers.\n- Use provided slot duration.\n"
                "- Prefer balancing interviewer load.\n- If unassignable, list under unassigned.\n\n"
                "Return ONLY a single valid JSON object with keys: {\"assignments\": [ {\"slot\": \"ISO_START/ISO_END\", \"candidate\": \"name\", \"interviewers\": [\"name\"] } ], \"unassigned\": [\"candidate\"] }.\n\n"
                "Inputs:\nCandidates: {candidates}\nInterviewers(with availability ISO ranges): {interviewers}\nTime slots (ISO ranges): {time_slots}\nDuration minutes: {duration}\nNotes: {notes}\n"
            )
        )

    def _fallback_schedule(self, candidates: List[Dict[str, Any]], interviewers: List[Dict[str, Any]], time_slots: List[str]) -> Dict[str, Any]:
        # Simple greedy: iterate slots, assign next unassigned candidate and first available interviewer
        unassigned = [c.get("name") or str(c) for c in candidates]
        assignments = []
        interviewer_next_free: Dict[str, List[str]] = {}
        for iv in interviewers:
            interviewer_next_free[iv.get("name", "")] = [f"{_iso(s)}" for s in iv.get("availability", [])]

        for slot in time_slots:
            if not unassigned:
                break
            slot_iso = _iso(slot)
            candidate_name = unassigned.pop(0)
            assigned = False
            for iv in interviewers:
                name = iv.get("name", "")
                if slot_iso in interviewer_next_free.get(name, []):
                    assignments.append({
                        "slot": slot_iso,
                        "candidate": candidate_name,
                        "interviewers": [name] if name else []
                    })
                    interviewer_next_free[name].remove(slot_iso)
                    assigned = True
                    break
            if not assigned:
                # put candidate back if couldn't assign
                unassigned.insert(0, candidate_name)

        return {"assignments": assignments, "unassigned": unassigned}

    def schedule(self, params: Dict[str, Any]) -> Dict[str, Any]:
        candidates = params.get("candidates", [])
        interviewers = params.get("interviewers", [])
        time_slots = params.get("time_slots", [])
        duration = params.get("duration", 45)
        notes = params.get("notes", "")

        if not candidates or not interviewers or not time_slots:
            raise ValueError("candidates, interviewers, and time_slots are required")

        chain = self.schedule_prompt | self.llm
        try:
            result = chain.invoke({
                "candidates": candidates,
                "interviewers": interviewers,
                "time_slots": time_slots,
                "duration": duration,
                "notes": notes,
            })
            content = result.content.replace("```json", "").replace("```", "").strip()
            data = json.loads(content)
            if not isinstance(data, dict) or "assignments" not in data or "unassigned" not in data:
                raise ValueError("LLM returned invalid schema")
            return data
        except Exception:
            return self._fallback_schedule(candidates, interviewers, time_slots)

    def reschedule(self, params: Dict[str, Any]) -> Dict[str, Any]:
        # For now reuse schedule logic with provided new time_slots/constraints
        return self.schedule(params)



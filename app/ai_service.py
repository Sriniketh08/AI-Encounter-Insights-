"""AI summarisation for encounters.
Live mode: Google Gemini 2.0 Flash when GOOGLE_API_KEY / GEMINI_API_KEY is set.
Offline mode: deterministic rule-based summary, labelled as such - no LLM call.
"""
import json, os

def ai_mode() -> str:
    return "gemini" if os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY") else "offline"

def _missing_fields(enc) -> list[str]:
    missing = []
    if not enc.medications: missing.append("medications")
    if not enc.vitals: missing.append("vitals")
    if not enc.notes: missing.append("notes")
    return missing

def _offline_summary(enc):
    meds = ", ".join(enc.medications or []) or "no medications recorded"
    vitals = ", ".join(f"{k}: {v}" for k, v in (enc.vitals or {}).items()) or "no vitals recorded"
    summary = (f"{enc.patient_name} ({enc.patient_id}) seen by {enc.provider} on {enc.encounter_date} "
               f"for {enc.diagnosis}. Medications: {meds}. Vitals: {vitals}.")
    findings = [f"Diagnosis: {enc.diagnosis}"]
    if enc.notes: findings.append(f"Notes: {enc.notes}")
    follow_ups = []
    if "Recheck" in (enc.notes or "") or "recheck" in (enc.notes or ""):
        follow_ups.append("Follow the recheck noted in the encounter notes.")
    if not enc.medications: follow_ups.append("Confirm whether any medication should be recorded.")
    return {"mode": "offline", "summary": summary, "key_findings": findings,
            "follow_ups": follow_ups, "missing_fields": _missing_fields(enc)}

def summarize_encounter(enc) -> dict:
    if ai_mode() == "offline":
        return _offline_summary(enc)
    # Live Gemini path - only reached when a key is configured.
    import google.generativeai as genai
    genai.configure(api_key=os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = (
        "Summarise this synthetic patient encounter in plain language. "
        "Return JSON only with keys: summary, key_findings, follow_ups, missing_fields.\n\n"
        f"Patient: {enc.patient_name} ({enc.patient_id}), DOB {enc.date_of_birth}\n"
        f"Encounter: {enc.encounter_date}, Provider: {enc.provider}\n"
        f"Diagnosis: {enc.diagnosis}\nMedications: {enc.medications}\n"
        f"Vitals: {enc.vitals}\nNotes: {enc.notes}"
    )
    resp = model.generate_content(prompt)
    text = resp.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {"summary": text, "key_findings": [], "follow_ups": [], "missing_fields": _missing_fields(enc)}
    data["mode"] = "gemini"
    data.setdefault("missing_fields", _missing_fields(enc))
    return data

def extract_encounter(enc) -> dict:
    return {"patient_id": enc.patient_id, "encounter_date": enc.encounter_date,
            "diagnosis": enc.diagnosis, "medications": enc.medications or [],
            "vitals": enc.vitals or {}, "provider": enc.provider}

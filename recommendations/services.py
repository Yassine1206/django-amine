import json

from django.conf import settings

from audit.models import AuditLog, log_event
from education.models import Alert
from recommendations.models import DISCLAIMER, InterventionRecommendation


def build_anonymized_context(alert: Alert) -> dict:
    student = alert.student
    entry = alert.weekly_entry
    profile = student.anonymized_profile()
    profile.update(
        {
            "risk_score": alert.risk_score,
            "risk_level": alert.level,
            "alert_summary": alert.summary,
            "absences_this_week": entry.absences,
            "behavioral_incident": entry.behavioral_incident,
            "grade_context": {
                "control_grade": float(entry.control_grade)
                if entry.control_grade
                else None,
                "previous_grade": float(entry.previous_grade)
                if entry.previous_grade
                else None,
            },
        }
    )
    return profile


def _call_claude(prompt: str) -> tuple[str, str]:
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = message.content[0].text
        return text, "claude-sonnet-4-20250514"
    except Exception:
        return "", "fallback"


def _fallback_recommendation(ctx: dict) -> dict:
    score = ctx.get("risk_score", 0)
    urgency = "élevée" if score >= 75 else "modérée" if score >= 50 else "standard"
    return {
        "text": (
            f"Pour {ctx.get('pseudonym')}, un entretien individuel avec le conseiller "
            f"est recommandé (urgence {urgency}). Envisager un contact famille si "
            f"absentéisme ou isolement persistent. Score de risque : {score}/100."
        ),
        "urgency": urgency,
        "actions": [
            "Entretien individuel sous 7 jours",
            "Évaluation du contexte familial",
            "Suivi des notes et absences sur 3 semaines",
        ],
    }


def generate_intervention_recommendation(alert: Alert):
    if InterventionRecommendation.objects.filter(alert=alert).exists():
        return None

    ctx = build_anonymized_context(alert)
    assert "first_name" not in ctx and "last_name" not in ctx

    prompt = f"""Tu es un assistant pour conseillers scolaires en Tunisie.
Profil ANONYMISÉ (aucun nom réel) :
{json.dumps(ctx, ensure_ascii=False, indent=2)}

Propose une intervention concrète en JSON avec les clés :
- intervention_type (entretien, contact_famille, orientation)
- urgency (standard, modérée, élevée, critique)
- actions (liste de 3 actions courtes)
- rationale (paragraphe court en français)

Réponds uniquement en JSON valide."""

    model_used = "fallback"
    if settings.ANTHROPIC_API_KEY:
        raw, model_used = _call_claude(prompt)
        if raw:
            try:
                start = raw.find("{")
                end = raw.rfind("}") + 1
                data = json.loads(raw[start:end])
                rec = InterventionRecommendation.objects.create(
                    alert=alert,
                    anonymized_payload=ctx,
                    recommendation_text=data.get("rationale", raw),
                    urgency=data.get("urgency", ""),
                    suggested_actions=data.get("actions", []),
                    model_used=model_used,
                )
                log_event(
                    AuditLog.EventType.LLM_RECOMMENDATION,
                    "Recommandation LLM générée (Claude)",
                    student=alert.student,
                    alert_id=alert.pk,
                )
                return rec
            except (json.JSONDecodeError, ValueError):
                pass

    fb = _fallback_recommendation(ctx)
    rec = InterventionRecommendation.objects.create(
        alert=alert,
        anonymized_payload=ctx,
        recommendation_text=fb["text"],
        urgency=fb["urgency"],
        suggested_actions=fb["actions"],
        model_used=model_used,
    )
    log_event(
        AuditLog.EventType.LLM_RECOMMENDATION,
        "Recommandation générée (mode local / fallback)",
        student=alert.student,
        alert_id=alert.pk,
    )
    return rec

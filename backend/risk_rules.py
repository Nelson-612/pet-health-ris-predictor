from typing import List, Tuple, Optional, Dict

def _clamp(n: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, n))

def _level(score: int) -> str:
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"

def _add_reason(reasons: List[str], text: str) -> None:
    if text not in reasons:
        reasons.append(text)

def obesity_risk(
    age_years: float,
    weight_lbs: float,
    activity_level: str,
    treats_frequency: str,
    bcs: Optional[int],
) -> Tuple[int, List[str]]:
    score = 10
    reasons: List[str] = []

    # BCS is the strongest indicator when available
    if bcs is not None:
        if bcs >= 7:
            score += 55
            _add_reason(reasons, "Body condition score suggests overweight (BCS 7–9).")
        elif bcs == 6:
            score += 30
            _add_reason(reasons, "Body condition score is slightly above ideal (BCS 6).")
        elif bcs <= 3:
            score -= 10
            _add_reason(reasons, "Body condition score suggests lean/underweight (BCS 1–3).")

    if activity_level == "low":
        score += 20
        _add_reason(reasons, "Low activity level increases weight-gain risk.")
    elif activity_level == "high":
        score -= 5
        _add_reason(reasons, "High activity level helps reduce weight-gain risk.")

    if treats_frequency == "high":
        score += 15
        _add_reason(reasons, "Frequent treats can raise calorie intake.")
    elif treats_frequency == "low":
        score -= 5
        _add_reason(reasons, "Low treat frequency helps manage calorie intake.")

    if age_years >= 8:
        score += 10
        _add_reason(reasons, "Older pets may have slower metabolism and lower activity.")

    # If no BCS, use weight as a weak proxy (not breed-adjusted)
    if bcs is None and weight_lbs >= 60 and activity_level == "low":
        score += 8
        _add_reason(reasons, "Higher body weight plus low activity can increase obesity risk (approximation).")

    score = _clamp(score)
    return score, reasons[:3] if reasons else ["Based on the provided lifestyle and body condition inputs."]

def dental_risk(
    age_years: float,
    species: str,
    size: Optional[str],
    diet_type: str,
) -> Tuple[int, List[str]]:
    score = 15
    reasons: List[str] = []

    if age_years >= 7:
        score += 25
        _add_reason(reasons, "Dental disease risk increases with age.")
    elif age_years >= 3:
        score += 10
        _add_reason(reasons, "Adult pets benefit from regular dental prevention.")

    if size == "small":
        score += 20
        _add_reason(reasons, "Small pets often have higher dental disease risk.")
    if species == "cat":
        score += 5
        _add_reason(reasons, "Cats commonly develop dental issues without routine care.")

    if diet_type == "wet":
        score += 10
        _add_reason(reasons, "Wet-only diets may provide less abrasive cleaning than kibble.")
    elif diet_type == "dry":
        score -= 5
        _add_reason(reasons, "Dry food can provide mild abrasive cleaning (not a substitute for brushing).")

    score = _clamp(score)
    return score, reasons[:3] if reasons else ["Based on the provided age, size, species, and diet inputs."]

def joint_risk(
    age_years: float,
    size: Optional[str],
    obesity_score: int,
    symptoms: List[str],
) -> Tuple[int, List[str]]:
    score = 10
    reasons: List[str] = []

    if age_years >= 8:
        score += 25
        _add_reason(reasons, "Joint issues become more common in senior pets.")
    elif age_years >= 4:
        score += 10
        _add_reason(reasons, "Joint wear can increase with age over time.")

    if size == "large":
        score += 20
        _add_reason(reasons, "Large pets can have higher joint stress over time.")

    if obesity_score >= 70:
        score += 20
        _add_reason(reasons, "Higher obesity risk can increase joint strain.")
    elif obesity_score >= 40:
        score += 10
        _add_reason(reasons, "Moderate obesity risk may contribute to joint strain.")

    symptoms_lower = [s.strip().lower() for s in symptoms]
    if "limping" in symptoms_lower:
        score += 25
        _add_reason(reasons, "Reported limping may indicate joint discomfort.")
    if "lethargy" in symptoms_lower:
        score += 10
        _add_reason(reasons, "Lethargy can be associated with pain or reduced mobility.")

    score = _clamp(score)
    return score, reasons[:3] if reasons else ["Based on age, size, weight-related factors, and symptoms."]

def predict_all(payload: Dict) -> Dict:
    obesity_score, obesity_reasons = obesity_risk(
        age_years=payload["age_years"],
        weight_lbs=payload["weight_lbs"],
        activity_level=payload["activity_level"],
        treats_frequency=payload["treats_frequency"],
        bcs=payload.get("bcs"),
    )

    dental_score, dental_reasons = dental_risk(
        age_years=payload["age_years"],
        species=payload["species"],
        size=payload.get("size"),
        diet_type=payload["diet_type"],
    )

    joint_score, joint_reasons = joint_risk(
        age_years=payload["age_years"],
        size=payload.get("size"),
        obesity_score=obesity_score,
        symptoms=payload.get("symptoms", []),
    )

    return {
        "obesity": {"score": obesity_score, "level": _level(obesity_score), "reasons": obesity_reasons},
        "dental": {"score": dental_score, "level": _level(dental_score), "reasons": dental_reasons},
        "joint": {"score": joint_score, "level": _level(joint_score), "reasons": joint_reasons},
    }

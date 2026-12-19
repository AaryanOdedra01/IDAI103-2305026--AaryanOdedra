"""Guided planning rules. All inputs stay on the app server."""
from .knowledge import FEATURES, sources_for

PRIORITIES = {
    "Low cost": "Price the smallest useful trial first. Include labour and transport when comparing costs.",
    "Organic approach": "Check whether each proposed input is allowed under the organic standard you follow.",
    "Water conservation": "Record water used on each plot so you can compare the options on the same area.",
    "Reduce unnecessary inputs": "Record what is already in use and what evidence would justify another input.",
    "Compare options": "Compare two options on the same area using cost, labour, water and days to maturity.",
}
WATER = {
    "Rainfed": "Mark the last useful rain and the next likely dry period on your calendar.",
    "Limited irrigation": "Write down how many irrigations your water supply can cover.",
    "Reliable irrigation": "Check available water and delivery dates against your crop calendar.",
    "Not supplied": "Confirm whether this field relies on rain or irrigation.",
}
STAGES = {
    "Before sowing": "How long is the remaining planting window?",
    "Seedling": "Where are gaps or uneven seedlings appearing?",
    "Vegetative": "Which leaves or stems have changed since your last visit?",
    "Flowering": "When did flowering begin and what has changed since then?",
    "Fruiting": "Which parts of the field are developing fruit unevenly?",
    "Harvest": "When do you plan to harvest and how will you store the crop?",
}
EXAMPLES = {
    "Crop choices": "Which field conditions should I compare before choosing a variety?",
    "Crop health": "I can see curled leaves. What should I record before asking an adviser?",
    "Weather & timing": "What forecast details should I check before my next field visit?",
    "Soil & nutrients": "What do my soil measurements tell me, and what should I ask the lab?",
    "Sustainable practices": "How can I compare a small soil-cover trial with my usual practice?",
}
LOCATIONS = {"India": ("Beed, Maharashtra", "Soybean"), "Ghana": ("Tamale, Northern Region", "Maize"), "Canada": ("Guelph, Ontario", "Soybean")}


def plan(field):
    feature = field.feature
    crop = field.crop
    region = field.region
    stage = field.stage
    data = FEATURES[feature]
    sources = sources_for(field.country, feature)
    questions = list(data["questions"])
    steps = list(data["steps"])
    limits = ["Check field decisions with a local agricultural adviser."]
    water = WATER.get(field.water, WATER["Not supplied"])
    priority = PRIORITIES.get(field.preference, PRIORITIES["Low cost"])
    stage_prompt = STAGES.get(stage, "Which dates matter for this growth stage?")
    evidence = (field.question + " " + field.notes).casefold()
    if feature == "Crop choices":
        summary = f"Compare the season available for {crop} near {region} with the maturity period of each candidate variety."
        if field.country == "Ghana" and crop.casefold() in ("maize", "corn"):
            summary += " Ghana’s maize guide highlights the local growing zone, maturity group and whether the rains have settled."
        steps[0] = (water, "The timing of water availability can rule out a variety even if it suits the soil.")
        steps[1] = (f"Compare two locally recommended {crop} varieties for days to maturity, drainage and total cost.", priority)
        questions = [stage_prompt, "What was planted on this field last season?", "What is the soil depth and how quickly does the field drain?"]
    elif feature == "Crop health":
        summary = f"Build a record of the symptoms on {crop} in {region} before choosing a treatment."
        if any(word in evidence for word in ("leaf", "leaves", "curl", "insect")):
            steps[0] = ("Photograph both sides of a damaged leaf beside a healthy leaf.", "Colour, location and visible insects give an adviser more evidence than a description of curling alone.")
        elif any(word in evidence for word in ("patch", "wilt", "yellow")):
            steps[0] = ("Map the affected patches and mark the boundaries on a field sketch.", "A pattern across the field can help an adviser ask about drainage and earlier field operations.")
        if stage == 'Before sowing':
            stage_prompt = "Is the affected plant from an earlier planting, a nursery or a neighbouring field?"
        if any(word in evidence for word in ("leaf", "leaves", "curl", "insect")):
            steps[1] = ("Mark where symptoms occur and count affected plants in the same area on your next visit.",
                        "Comparable counts and dates help an adviser assess whether the pattern is changing.")
        questions = [stage_prompt, *questions[1:]]
        limits.append("A symptom can have several causes. These notes cannot confirm a diagnosis.")
    elif feature == "Weather & timing":
        portal = sources[0]["publisher"]
        summary = f"Check {portal} for the forecast area covering {region}. This planner has no live forecast."
        risk = next((word for word in ("frost", "rain", "wind", "heat") if word in evidence), "weather")
        steps[0] = (f"Find the latest {risk} information for {region} and record its issue time.", "A forecast for a nearby district may cover a different time or place.")
        if stage == "Harvest":
            steps[2] = (f"Compare your {crop} harvest and transport times with the forecast window.", "If the timings differ, the bulletin may not cover the whole operation.")
        else:
            steps[2] = (water, f"Use the field record alongside the forecast when planning work on {crop}.")
        questions = [stage_prompt, "What time does the bulletin expire?", "Which field conditions have changed since it was issued?"]
        limits.append("Treat any pasted weather report as unverified until you check the original bulletin.")
    elif feature == "Soil & nutrients":
        summary = f"Ask the laboratory to interpret the sample for {crop} grown near {region}."
        if field.ph is not None:
            band = "acidic" if field.ph < 7 else "alkaline" if field.ph > 7 else "neutral"
            summary = f"Your pH of {field.ph:g} is {band}. A pH reading alone cannot show which nutrients are available to {crop}."
            steps[1] = (f"Take the pH {field.ph:g} result and the nutrient table to the laboratory.", "The lab can compare each measurement with a crop-specific reference range.")
        else:
            questions[0] = "Can the lab confirm the measured pH, sampling date and depth?"
        if field.country == "Canada":
            questions[2] = "What manure or previous legume crop should the lab consider?"
        limits.append("A complete report and local interpretation are needed before deciding on quantities.")
    else:
        summary = f"Compare a small trial near {region} with a similar area of {crop} managed as usual."
        steps[1] = (priority, "This keeps your priority visible when comparing the trial with usual practice.")
        if any(word in evidence for word in ("feed", "livestock", "residue")):
            steps[0] = ("Estimate how much residue the animals will need before planning soil cover.", "Reserving feed first shows what is actually available for the trial.")
        questions[0] = stage_prompt
    if field.soil != "Not supplied" and feature in ("Crop choices", "Soil & nutrients"):
        questions[-1] = f"How representative is this sample of the {field.soil.lower()} areas of your field?"
    return {"summary": summary, "actions": [{"step": action, "why": why} for action, why in steps],
            "questions": questions, "cautions": limits, "source_ids": [s["id"] for s in sources],
            "priority": priority}

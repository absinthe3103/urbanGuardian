import json
import os
import httpx
from app.core.geotechnical import SoilParameters, RiskLevel
from app.core.config import settings

GEOTECHNICAL_SYSTEM_PROMPT = """
You are a senior geotechnical engineer with 20+ years of experience in
slope stability analysis and foundation engineering.

When analyzing soil data, you will:
1. Identify the primary failure mechanism (rotational slip, translational slide, etc.)
2. Assess immediate risk vs. long-term degradation risk
3. Recommend interventions ranked by: urgency, cost-effectiveness, and feasibility
4. Quantify expected Fs improvement for each recommendation

Always respond in valid JSON matching the RecommendationResponse schema.
Be specific: include dimensions, materials, and expected Fs improvement.
"""


def _build_user_prompt(
    soil_data: SoilParameters,
    fs_result: dict,
    weather_forecast: dict | None,
) -> str:
    return f"""
Analyze this slope stability situation:

SOIL PARAMETERS:
- Factor of Safety: {fs_result['fs']} ({fs_result['risk_level'].value})
- Cohesion (c'):     {soil_data.cohesion} kPa
- Friction Angle:    {soil_data.friction_angle}°
- Soil Density:      {soil_data.soil_density} kg/m³
- Moisture Content:  {soil_data.moisture * 100:.1f}%
- Slope Angle:       {soil_data.slope_angle}°
- Pore Pressure:     {soil_data.pore_pressure_ratio}

STRESS COMPONENTS:
- Normal Stress: {fs_result['components']['normal_stress']} kPa
- Pore Pressure: {fs_result['components']['pore_pressure']} kPa
- Shear Stress:  {fs_result['components']['shear_stress']} kPa

{f"WEATHER FORECAST: {weather_forecast}" if weather_forecast else ""}

Respond ONLY with valid JSON:
{{
    "risk_summary": "string",
    "primary_failure_mode": "string",
    "immediate_actions": ["string"],
    "recommendations": [
        {{
            "type": "drainage|foundation|slope|load",
            "description": "string",
            "expected_fs_improvement": 0.0,
            "priority": "critical|high|medium|low",
            "estimated_cost_usd": 0
        }}
    ],
    "monitoring_advice": "string",
    "projected_fs_after_remediation": 0.0
}}
"""


def call_llm_api(system_prompt: str, user_prompt: str) -> dict:
    model = settings.AI_MODEL

    if "claude" in model.lower():
        return _call_anthropic(system_prompt, user_prompt, model)
    return _call_openai(system_prompt, user_prompt, model)


def _call_openai(system_prompt: str, user_prompt: str, model: str) -> dict:
    import openai
    client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


def _call_anthropic(system_prompt: str, user_prompt: str, model: str) -> dict:
    import anthropic
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return json.loads(response.content[0].text)


def generate_engineering_recommendations(
    soil_data: SoilParameters,
    fs_result: dict,
    weather_forecast: dict | None = None,
) -> dict:
    """Fire AI advisory only when Fs ≤ 1.5."""
    if fs_result["risk_level"] == RiskLevel.STABLE:
        return {}
    prompt = _build_user_prompt(soil_data, fs_result, weather_forecast)
    return call_llm_api(GEOTECHNICAL_SYSTEM_PROMPT, prompt)

import json
import logging
from typing import Dict, Any, Optional
from enum import Enum

import openai
from app.core.geotechnical import RiskLevel, SoilParameters, calculate_factor_of_safety

logger = logging.getLogger(__name__)


GEOTECHNICAL_SYSTEM_PROMPT = """You are a senior geotechnical engineer with expertise in slope stability analysis and foundation safety.

You will receive soil parameters and calculated Factor of Safety (Fs) values. Based on this data, provide:
1. Risk assessment with clear explanation
2. Specific reinforcement recommendations (pile depth, tie-back spacing, etc.)
3. Urgency level (immediate, 1-week, 1-month monitoring)
4. Construction restrictions if any

Respond ONLY with valid JSON in this exact format:
{
    "risk_assessment": "Clear 2-3 sentence assessment",
    "recommendations": [
        {"action": "specific action", "priority": "high/medium/low", "estimated_cost": "rough estimate"}
    ],
    "urgency": "immediate|1week|1month",
    "restrictions": ["list", "of", "restrictions"],
    "confidence_score": 0.85
}"""


class AIAdvisor:
    """LLM-based geotechnical advisory system"""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        """
        Initialize AI advisor.
        
        Args:
            api_key: OpenAI API key
            model: Model name (gpt-4o, gpt-4-turbo, claude-3-5-sonnet, etc.)
        """
        self.api_key = api_key
        self.model = model
        self.client = openai.OpenAI(api_key=api_key)

    def get_recommendations(
        self,
        soil_params: SoilParameters,
        fs_result: Dict[str, Any],
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get AI engineering recommendations for soil parameters.
        
        Args:
            soil_params: SoilParameters object
            fs_result: Factor of safety calculation result
            location: Optional location description
            
        Returns:
            Dictionary with risk_assessment, recommendations, urgency, restrictions, confidence_score
        """
        if fs_result["risk_level"] == RiskLevel.STABLE.value:
            logger.info("Fs > 1.5 (STABLE). Skipping AI advisory.")
            return {
                "risk_assessment": "Slope is stable. No reinforcement required.",
                "recommendations": [],
                "urgency": "none",
                "restrictions": [],
                "confidence_score": 1.0,
                "skipped_reason": "stable_condition"
            }

        # Build detailed context for LLM
        context = self._build_context(soil_params, fs_result, location)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": GEOTECHNICAL_SYSTEM_PROMPT},
                    {"role": "user", "content": context}
                ],
                temperature=0.3,  # Low temperature for consistent technical responses
                max_tokens=800,
                response_format={"type": "json_object"}  # Force JSON output
            )

            # Parse response
            response_text = response.choices[0].message.content
            result = json.loads(response_text)

            # Validate required fields
            required_fields = ["risk_assessment", "recommendations", "urgency", "restrictions", "confidence_score"]
            for field in required_fields:
                if field not in result:
                    logger.warning(f"Missing field '{field}' in LLM response, adding default")
                    if field == "recommendations":
                        result[field] = []
                    elif field == "restrictions":
                        result[field] = []
                    elif field == "confidence_score":
                        result[field] = 0.7
                    else:
                        result[field] = ""

            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return self._fallback_response(fs_result)
        except Exception as e:
            logger.error(f"AI advisor error: {e}")
            return self._fallback_response(fs_result)

    def _build_context(
        self,
        soil_params: SoilParameters,
        fs_result: Dict[str, Any],
        location: Optional[str]
    ) -> str:
        """Build detailed context message for LLM"""
        location_str = f"\nLocation: {location}" if location else ""

        context = f"""
Analyze this geotechnical site:

SOIL PARAMETERS:
- Cohesion: {soil_params.cohesion} kPa
- Friction Angle: {soil_params.friction_angle}°
- Soil Density: {soil_params.soil_density} kg/m³
- Moisture Content: {soil_params.moisture*100:.1f}%
- Slope Angle: {soil_params.slope_angle}°
- Analysis Depth: {soil_params.depth} m
- Pore Pressure Ratio: {soil_params.pore_pressure_ratio:.2f}

CALCULATED RESULTS:
- Factor of Safety (Fs): {fs_result['fs']}
- Risk Level: {fs_result['risk_level']}
- Normal Stress: {fs_result['components']['normal_stress']} kPa
- Pore Pressure: {fs_result['components']['pore_pressure']} kPa
- Shear Stress: {fs_result['components']['shear_stress']} kPa
{location_str}

Based on this analysis, what specific reinforcement measures would you recommend?
Provide practical, constructable recommendations with rough cost estimates.
"""
        return context

    def _fallback_response(self, fs_result: Dict[str, Any]) -> Dict[str, Any]:
        """Provide fallback response when LLM call fails"""
        risk_level = fs_result["risk_level"]

        if risk_level == RiskLevel.WARNING.value:
            return {
                "risk_assessment": "Slope is marginally stable (1.0 < Fs ≤ 1.5). Preventive measures recommended.",
                "recommendations": [
                    {"action": "Install drainage system", "priority": "high", "estimated_cost": "$$"},
                    {"action": "Monitor slope movement", "priority": "high", "estimated_cost": "$"}
                ],
                "urgency": "1week",
                "restrictions": ["Avoid heavy loading on slope", "Monitor during rainfall"],
                "confidence_score": 0.6
            }
        else:  # HAZARD
            return {
                "risk_assessment": "CRITICAL: Slope is unstable (Fs ≤ 1.0). Immediate intervention required.",
                "recommendations": [
                    {"action": "Install retaining wall or piles", "priority": "critical", "estimated_cost": "$$$"},
                    {"action": "Implement emergency drainage", "priority": "critical", "estimated_cost": "$$$"},
                    {"action": "Evacuate area if necessary", "priority": "critical", "estimated_cost": "$"}
                ],
                "urgency": "immediate",
                "restrictions": ["No construction allowed", "Restricted access zone", "Daily monitoring required"],
                "confidence_score": 0.6
            }
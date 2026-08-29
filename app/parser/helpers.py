"""Helper utilities for parsing dates, images, and nested entities from LinkedIn responses."""

import calendar
from typing import Any, Dict, List, Optional
from app.schemas.profile import DateRange, ImageArtifact, ProfileImage


MONTH_ABBR = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
    9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
}


def parse_date_dict(d: Optional[Dict[str, Any]]) -> Optional[DateRange]:
    """Parse a LinkedIn timePeriod dict containing startDate and endDate."""
    if not isinstance(d, dict):
        return None

    start_data = d.get("startDate") or d.get("start") or {}
    end_data = d.get("endDate") or d.get("end") or {}

    start_month = start_data.get("month")
    start_year = start_data.get("year")
    end_month = end_data.get("month")
    end_year = end_data.get("year")

    # Format human-readable strings
    start_str = None
    if start_year:
        if start_month and 1 <= start_month <= 12:
            start_str = f"{MONTH_ABBR.get(start_month, '')} {start_year}".strip()
        else:
            start_str = str(start_year)

    end_str = None
    if end_year:
        if end_month and 1 <= end_month <= 12:
            end_str = f"{MONTH_ABBR.get(end_month, '')} {end_year}".strip()
        else:
            end_str = str(end_year)
    elif start_year and not end_data:
        end_str = "Present"

    if not start_year and not end_year:
        return None

    return DateRange(
        start_month=start_month,
        start_year=start_year,
        end_month=end_month,
        end_year=end_year,
        start_date_formatted=start_str,
        end_date_formatted=end_str,
    )


def format_single_date(d: Optional[Dict[str, Any]]) -> Optional[str]:
    """Format a single date object containing year, month, day."""
    if not isinstance(d, dict):
        return None

    year = d.get("year")
    month = d.get("month")
    day = d.get("day")

    if not year and not month and not day:
        return None

    parts = []
    if month and 1 <= month <= 12:
        parts.append(MONTH_ABBR.get(month, ""))
    if day:
        parts.append(str(day))
    if year:
        parts.append(str(year))

    return " ".join(parts) if parts else None


def extract_vector_image(vector_data: Optional[Dict[str, Any]]) -> Optional[ProfileImage]:
    """
    Extract high-res image and artifact list from a LinkedIn VectorImage dictionary.
    Handles 'com.linkedin.common.VectorImage' wrappers.
    """
    if not isinstance(vector_data, dict):
        return None

    # Handle wrapped vector image
    if "com.linkedin.common.VectorImage" in vector_data:
        vector_data = vector_data["com.linkedin.common.VectorImage"]

    root_url = vector_data.get("rootUrl", "")
    raw_artifacts = vector_data.get("artifacts", [])

    if not root_url or not isinstance(raw_artifacts, list):
        return None

    artifacts: List[ImageArtifact] = []
    max_res_url = None
    max_res_area = -1

    for item in raw_artifacts:
        if not isinstance(item, dict):
            continue
        width = item.get("width")
        height = item.get("height")
        segment = item.get("fileIdentifyingUrlPathSegment", "")
        
        full_url = f"{root_url}{segment}" if segment else root_url
        
        artifacts.append(ImageArtifact(width=width, height=height, url=full_url))

        # Check if this is the highest resolution artifact
        area = (width or 0) * (height or 0)
        if area > max_res_area:
            max_res_area = area
            max_res_url = full_url

    if not max_res_url and artifacts:
        max_res_url = artifacts[-1].url

    return ProfileImage(original_url=max_res_url, artifacts=artifacts)


def clean_proficiency_string(raw: Optional[str]) -> Optional[str]:
    """Convert raw enum string like NATIVE_OR_BILINGUAL to human readable format."""
    if not raw or not isinstance(raw, str):
        return None

    mapping = {
        "NATIVE_OR_BILINGUAL": "Native or bilingual proficiency",
        "FULL_PROFESSIONAL": "Full professional proficiency",
        "PROFESSIONAL_WORKING": "Professional working proficiency",
        "LIMITED_WORKING": "Limited working proficiency",
        "ELEMENTARY": "Elementary proficiency",
    }
    return mapping.get(raw, raw.replace("_", " ").title())


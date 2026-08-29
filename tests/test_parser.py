"""Unit tests for LinkedIn profile response parser and helpers."""

import pytest
from app.parser.helpers import (
    clean_proficiency_string,
    extract_vector_image,
    format_single_date,
    parse_date_dict,
)
from app.parser.profile_parser import parse_linkedin_profile_response


def test_parse_full_voyager_profile(mock_voyager_profile_view_payload):
    """Verify complete parsing of standard Voyager profileView structure."""
    result = parse_linkedin_profile_response(
        raw_json=mock_voyager_profile_view_payload,
        fallback_vanity_name="williamhgates",
    )

    # Basic Info
    assert result.vanity_name == "williamhgates"
    assert result.profile_url == "https://www.linkedin.com/in/williamhgates"
    assert result.first_name == "Bill"
    assert result.last_name == "Gates"
    assert result.full_name == "Bill Gates"
    assert result.headline == "Co-chair, Bill & Melinda Gates Foundation"
    assert "Co-chair of the Bill & Melinda Gates Foundation" in result.about
    assert result.industry_name == "Philanthropy"
    assert result.location.location_name == "Seattle, Washington, United States"
    assert result.location.postal_code == "98101"
    assert result.birth_date == "Oct 28 1955"

    # Images
    assert result.profile_picture is not None
    assert result.profile_picture.original_url == "https://media.licdn.com/dms/image/D5603AQFv/large.jpg"
    assert len(result.profile_picture.artifacts) == 2
    assert result.background_cover_picture is not None
    assert result.background_cover_picture.original_url == "https://media.licdn.com/dms/image/D5616AQ/banner.jpg"

    # Experiences
    assert len(result.experience) == 2
    curr_job = result.experience[0]
    assert curr_job.company_name == "Bill & Melinda Gates Foundation"
    assert curr_job.title == "Co-chair"
    assert curr_job.is_current is True
    assert curr_job.date_range.start_date_formatted == "Jan 2000"
    assert curr_job.date_range.end_date_formatted == "Present"
    assert curr_job.company_logo_url == "https://media.licdn.com/dms/image/gates_logo/logo.png"

    past_job = result.experience[1]
    assert past_job.company_name == "Microsoft"
    assert past_job.is_current is False
    assert past_job.date_range.start_date_formatted == "Apr 1975"
    assert past_job.date_range.end_date_formatted == "Jun 2008"

    # Education
    assert len(result.education) == 1
    edu = result.education[0]
    assert edu.school_name == "Harvard University"
    assert edu.degree_name == "Honorary Doctorate"
    assert edu.field_of_study == "Law"
    assert edu.date_range.start_year == 1973
    assert edu.date_range.end_year == 1975
    assert edu.school_logo_url == "https://media.licdn.com/dms/image/harvard/harvard.png"

    # Skills
    assert len(result.skills) == 3
    assert result.skills[0].name == "Philanthropy"
    assert result.skills[0].endorsements_count == 999

    # Certifications
    assert len(result.certifications) == 1
    cert = result.certifications[0]
    assert "Knight Commander" in cert.name
    assert cert.authority == "British Crown"
    assert cert.license_number == "KBE-2005"

    # Languages
    assert len(result.languages) == 2
    assert result.languages[0].name == "English"
    assert result.languages[0].proficiency == "Native or bilingual proficiency"

    # Volunteer, Honors, Projects, Publications
    assert len(result.volunteer_experience) == 1
    assert result.volunteer_experience[0].role == "Global Health Champion"

    assert len(result.honors_awards) == 1
    assert result.honors_awards[0].title == "Presidential Medal of Freedom"

    assert len(result.projects) == 1
    assert result.projects[0].title == "Breakthrough Energy"

    assert len(result.publications) == 1
    assert result.publications[0].name == "How to Avoid a Climate Disaster"


def test_parse_dash_normalized_payload(mock_dash_normalized_payload):
    """Verify parsing of modern normalized dash/profiles response format."""
    result = parse_linkedin_profile_response(
        raw_json=mock_dash_normalized_payload,
        fallback_vanity_name="satyanadella",
    )

    assert result.vanity_name == "satyanadella"
    assert result.first_name == "Satya"
    assert result.last_name == "Nadella"
    assert result.full_name == "Satya Nadella"
    assert result.headline == "Chairman and CEO at Microsoft"
    assert len(result.experience) == 1
    assert result.experience[0].title == "Chairman and CEO"
    assert result.experience[0].company_name == "Microsoft"
    assert len(result.education) == 1
    assert len(result.skills) == 1
    assert result.skills[0].name == "Cloud Computing"


def test_parse_minimal_empty_payload():
    """Verify parser handles minimal/empty dictionary without failing."""
    result = parse_linkedin_profile_response(
        raw_json={},
        fallback_vanity_name="johndoe",
    )
    assert result.vanity_name == "johndoe"
    assert result.profile_url == "https://www.linkedin.com/in/johndoe"
    assert result.first_name is None
    assert result.full_name is None
    assert result.experience == []
    assert result.education == []
    assert result.skills == []


def test_date_parser_helpers():
    """Verify date parsing edge cases."""
    # Start and End with Months
    dr1 = parse_date_dict({"startDate": {"month": 5, "year": 2021}, "endDate": {"month": 11, "year": 2023}})
    assert dr1.start_date_formatted == "May 2021"
    assert dr1.end_date_formatted == "Nov 2023"

    # Ongoing role
    dr2 = parse_date_dict({"startDate": {"year": 2020}})
    assert dr2.start_date_formatted == "2020"
    assert dr2.end_date_formatted == "Present"

    # None input
    assert parse_date_dict(None) is None
    assert parse_date_dict({}) is None


def test_vector_image_extractor():
    """Verify vector image URL concatenation and highest resolution selection."""
    raw = {
        "rootUrl": "https://media.licdn.com/dms/image/ABC",
        "artifacts": [
            {"width": 100, "height": 100, "fileIdentifyingUrlPathSegment": "/100x100.png"},
            {"width": 800, "height": 800, "fileIdentifyingUrlPathSegment": "/800x800.png"},
            {"width": 400, "height": 400, "fileIdentifyingUrlPathSegment": "/400x400.png"},
        ]
    }
    img = extract_vector_image(raw)
    assert img is not None
    assert img.original_url == "https://media.licdn.com/dms/image/ABC/800x800.png"
    assert len(img.artifacts) == 3


def test_clean_proficiency_string():
    """Verify enum language strings mapping."""
    assert clean_proficiency_string("NATIVE_OR_BILINGUAL") == "Native or bilingual proficiency"
    assert clean_proficiency_string("PROFESSIONAL_WORKING") == "Professional working proficiency"
    assert clean_proficiency_string("custom_level") == "Custom Level"
    assert clean_proficiency_string(None) is None


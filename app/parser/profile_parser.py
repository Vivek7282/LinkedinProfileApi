"""Normalizer engine for transforming LinkedIn Voyager and Dash API responses into structured ProfileData."""

import logging
from typing import Any, Dict, List, Optional
from app.parser.helpers import (
    clean_proficiency_string,
    extract_vector_image,
    format_single_date,
    parse_date_dict,
)
from app.schemas.profile import (
    Certification,
    Education,
    Experience,
    HonorAward,
    Language,
    LocationInfo,
    ProfileData,
    ProfileImage,
    Project,
    Publication,
    Skill,
    VolunteerExperience,
)

logger = logging.getLogger("linkedin_api.parser")


def parse_linkedin_profile_response(
    raw_json: Dict[str, Any],
    fallback_vanity_name: str,
) -> ProfileData:
    """
    Parse a raw LinkedIn Voyager API response (either profileView format or normalized included format)
    into a structured ProfileData Pydantic instance.
    """
    if not isinstance(raw_json, dict):
        raise ValueError("Invalid raw response: expected dictionary.")

    # Check if this is a normalized payload with 'included' list or standard profileView
    if "included" in raw_json and isinstance(raw_json["included"], list):
        return _parse_normalized_dash_response(raw_json, fallback_vanity_name)

    # Otherwise parse standard profileView structure
    return _parse_profile_view_response(raw_json, fallback_vanity_name)


def _parse_profile_view_response(data: Dict[str, Any], fallback_vanity_name: str) -> ProfileData:
    """Parse standard Voyager profileView dictionary structure."""
    profile_sec = data.get("profile", {})
    mini_profile = profile_sec.get("miniProfile", {})

    # Vanity Name & URLs
    vanity_name = (
        mini_profile.get("publicIdentifier")
        or profile_sec.get("vanityName")
        or profile_sec.get("publicIdentifier")
        or fallback_vanity_name
    )
    profile_url = f"https://www.linkedin.com/in/{vanity_name}"

    # Basic identity
    first_name = profile_sec.get("firstName") or mini_profile.get("firstName")
    last_name = profile_sec.get("lastName") or mini_profile.get("lastName")
    full_name = f"{first_name or ''} {last_name or ''}".strip() or None

    headline = profile_sec.get("headline") or mini_profile.get("occupation")
    about = profile_sec.get("summary")
    industry_name = profile_sec.get("industryName")
    entity_urn = profile_sec.get("entityUrn") or mini_profile.get("entityUrn")

    # Location
    location_name = profile_sec.get("locationName") or profile_sec.get("geoLocationName")
    geo_country_name = profile_sec.get("geoCountryName")
    geo_country_urn = profile_sec.get("geoCountryUrn")
    postal_code = profile_sec.get("postalCode")

    location = LocationInfo(
        location_name=location_name,
        geo_country_name=geo_country_name,
        geo_country_urn=geo_country_urn,
        postal_code=postal_code,
    )

    # Birth date
    birth_date = format_single_date(profile_sec.get("birthDateOn"))

    # Profile & Cover Images
    profile_pic = extract_vector_image(
        mini_profile.get("picture") or profile_sec.get("displayPictureUrl") or profile_sec.get("picture")
    )
    bg_pic = extract_vector_image(
        mini_profile.get("backgroundImage") or profile_sec.get("backgroundImage")
    )

    # Experiences
    experiences: List[Experience] = []
    pos_elements = data.get("positionView", {}).get("elements", [])
    for pos in pos_elements:
        if not isinstance(pos, dict):
            continue
        date_range = parse_date_dict(pos.get("timePeriod"))
        is_curr = False
        if date_range:
            is_curr = date_range.end_date_formatted == "Present" or (
                date_range.start_year is not None and date_range.end_year is None
            )

        # Extract company logo if present
        company_data = pos.get("company", {})
        mini_comp = company_data.get("miniCompany", {}) if isinstance(company_data, dict) else {}
        comp_logo = extract_vector_image(mini_comp.get("logo"))
        comp_logo_url = comp_logo.original_url if comp_logo else None

        experiences.append(
            Experience(
                company_name=pos.get("companyName"),
                company_urn=pos.get("companyUrn") or mini_comp.get("entityUrn"),
                company_logo_url=comp_logo_url,
                title=pos.get("title"),
                location_name=pos.get("locationName"),
                employment_type=pos.get("employmentType"),
                date_range=date_range,
                is_current=is_curr,
                description=pos.get("description"),
            )
        )

    # Education
    educations: List[Education] = []
    edu_elements = data.get("educationView", {}).get("elements", [])
    for edu in edu_elements:
        if not isinstance(edu, dict):
            continue
        date_range = parse_date_dict(edu.get("timePeriod"))
        
        # Field of study can be string or list
        field_of_study = edu.get("fieldOfStudy") or edu.get("fieldsOfStudy")
        if isinstance(field_of_study, list):
            field_of_study = ", ".join([str(f) for f in field_of_study if f])

        school_data = edu.get("school", {})
        mini_sch = school_data.get("miniSchool", {}) if isinstance(school_data, dict) else {}
        sch_logo = extract_vector_image(mini_sch.get("logo"))
        sch_logo_url = sch_logo.original_url if sch_logo else None

        educations.append(
            Education(
                school_name=edu.get("schoolName"),
                school_urn=edu.get("schoolUrn") or mini_sch.get("entityUrn"),
                school_logo_url=sch_logo_url,
                degree_name=edu.get("degreeName"),
                field_of_study=field_of_study,
                grade=edu.get("grade"),
                date_range=date_range,
                activities=edu.get("activities"),
                description=edu.get("notes") or edu.get("description"),
            )
        )

    # Skills
    skills: List[Skill] = []
    skill_elements = data.get("skillView", {}).get("elements", [])
    for sk in skill_elements:
        if not isinstance(sk, dict):
            continue
        skill_name = sk.get("name")
        if skill_name:
            endorsements = sk.get("endorsementsCount") or sk.get("endorsementCount") or 0
            skills.append(Skill(name=skill_name, endorsements_count=int(endorsements)))

    # Certifications
    certifications: List[Certification] = []
    cert_elements = data.get("certificationView", {}).get("elements", [])
    for cert in cert_elements:
        if not isinstance(cert, dict):
            continue
        cert_name = cert.get("name")
        if cert_name:
            issue_date = format_single_date(cert.get("timePeriod", {}).get("startDate") if isinstance(cert.get("timePeriod"), dict) else None)
            exp_date = format_single_date(cert.get("timePeriod", {}).get("endDate") if isinstance(cert.get("timePeriod"), dict) else None)

            certifications.append(
                Certification(
                    name=cert_name,
                    authority=cert.get("authority"),
                    license_number=cert.get("licenseNumber"),
                    url=cert.get("url"),
                    issue_date=issue_date,
                    expiration_date=exp_date,
                    display_source=cert.get("displaySource"),
                )
            )

    # Languages
    languages: List[Language] = []
    lang_elements = data.get("languageView", {}).get("elements", [])
    for lang in lang_elements:
        if not isinstance(lang, dict):
            continue
        lang_name = lang.get("name")
        if lang_name:
            languages.append(
                Language(
                    name=lang_name,
                    proficiency=clean_proficiency_string(lang.get("proficiency")),
                )
            )

    # Volunteer Experience
    volunteer: List[VolunteerExperience] = []
    vol_elements = data.get("volunteerExperienceView", {}).get("elements", [])
    for vol in vol_elements:
        if not isinstance(vol, dict):
            continue
        volunteer.append(
            VolunteerExperience(
                role=vol.get("role"),
                organization_name=vol.get("organizationName") or vol.get("companyName"),
                cause=vol.get("cause"),
                date_range=parse_date_dict(vol.get("timePeriod")),
                description=vol.get("description"),
            )
        )

    # Honors & Awards
    honors: List[HonorAward] = []
    honor_elements = data.get("honorView", {}).get("elements", [])
    for h in honor_elements:
        if not isinstance(h, dict):
            continue
        title = h.get("title")
        if title:
            honors.append(
                HonorAward(
                    title=title,
                    issuer=h.get("issuer"),
                    issue_date=format_single_date(h.get("issueDate")),
                    description=h.get("description"),
                )
            )

    # Projects
    projects: List[Project] = []
    proj_elements = data.get("projectView", {}).get("elements", [])
    for p in proj_elements:
        if not isinstance(p, dict):
            continue
        title = p.get("title")
        if title:
            projects.append(
                Project(
                    title=title,
                    occupation=p.get("occupation"),
                    date_range=parse_date_dict(p.get("timePeriod")),
                    url=p.get("url"),
                    description=p.get("description"),
                )
            )

    # Publications
    publications: List[Publication] = []
    pub_elements = data.get("publicationView", {}).get("elements", [])
    for pub in pub_elements:
        if not isinstance(pub, dict):
            continue
        name = pub.get("name")
        if name:
            publications.append(
                Publication(
                    name=name,
                    publisher=pub.get("publisher"),
                    publication_date=format_single_date(pub.get("date")),
                    url=pub.get("url"),
                    description=pub.get("description"),
                )
            )

    return ProfileData(
        vanity_name=vanity_name,
        profile_url=profile_url,
        entity_urn=entity_urn,
        first_name=first_name,
        last_name=last_name,
        full_name=full_name,
        headline=headline,
        about=about,
        industry_name=industry_name,
        location=location,
        birth_date=birth_date,
        profile_picture=profile_pic,
        background_cover_picture=bg_pic,
        experience=experiences,
        education=educations,
        skills=skills,
        certifications=certifications,
        languages=languages,
        volunteer_experience=volunteer,
        honors_awards=honors,
        projects=projects,
        publications=publications,
    )


def _parse_normalized_dash_response(
    data: Dict[str, Any], fallback_vanity_name: str
) -> ProfileData:
    """
    Parse a normalized JSON response containing a list of heterogeneous entities under 'included'.
    """
    included: List[Dict[str, Any]] = data.get("included", [])

    profile_entity: Dict[str, Any] = {}
    experiences: List[Experience] = []
    educations: List[Education] = []
    skills: List[Skill] = []
    certifications: List[Certification] = []
    languages: List[Language] = []
    volunteer: List[VolunteerExperience] = []
    honors: List[HonorAward] = []
    projects: List[Project] = []
    publications: List[Publication] = []

    for item in included:
        if not isinstance(item, dict):
            continue

        item_type = item.get("$type", "")

        if "identity.profile.Profile" in item_type or item.get("publicIdentifier") == fallback_vanity_name:
            profile_entity = item
        elif "Position" in item_type:
            date_range = parse_date_dict(item.get("timePeriod") or item.get("dateRange"))
            is_curr = False
            if date_range:
                is_curr = date_range.end_date_formatted == "Present" or (
                    date_range.start_year is not None and date_range.end_year is None
                )
            experiences.append(
                Experience(
                    company_name=item.get("companyName"),
                    company_urn=item.get("companyUrn"),
                    title=item.get("title"),
                    location_name=item.get("locationName"),
                    employment_type=item.get("employmentType"),
                    date_range=date_range,
                    is_current=is_curr,
                    description=item.get("description"),
                )
            )
        elif "Education" in item_type:
            field_of_study = item.get("fieldOfStudy") or item.get("fieldsOfStudy")
            if isinstance(field_of_study, list):
                field_of_study = ", ".join([str(f) for f in field_of_study if f])
            educations.append(
                Education(
                    school_name=item.get("schoolName"),
                    school_urn=item.get("schoolUrn"),
                    degree_name=item.get("degreeName"),
                    field_of_study=field_of_study,
                    grade=item.get("grade"),
                    date_range=parse_date_dict(item.get("timePeriod") or item.get("dateRange")),
                    activities=item.get("activities"),
                    description=item.get("notes") or item.get("description"),
                )
            )
        elif "Skill" in item_type:
            name = item.get("name")
            if name:
                skills.append(
                    Skill(
                        name=name,
                        endorsements_count=int(item.get("endorsementCount") or item.get("endorsementsCount") or 0),
                    )
                )
        elif "Certification" in item_type:
            name = item.get("name")
            if name:
                certifications.append(
                    Certification(
                        name=name,
                        authority=item.get("authority"),
                        license_number=item.get("licenseNumber"),
                        url=item.get("url"),
                        issue_date=format_single_date(item.get("timePeriod", {}).get("startDate") if isinstance(item.get("timePeriod"), dict) else None),
                        expiration_date=format_single_date(item.get("timePeriod", {}).get("endDate") if isinstance(item.get("timePeriod"), dict) else None),
                        display_source=item.get("displaySource"),
                    )
                )
        elif "Language" in item_type:
            name = item.get("name")
            if name:
                languages.append(
                    Language(
                        name=name,
                        proficiency=clean_proficiency_string(item.get("proficiency")),
                    )
                )
        elif "VolunteerExperience" in item_type:
            volunteer.append(
                VolunteerExperience(
                    role=item.get("role"),
                    organization_name=item.get("organizationName") or item.get("companyName"),
                    cause=item.get("cause"),
                    date_range=parse_date_dict(item.get("timePeriod")),
                    description=item.get("description"),
                )
            )
        elif "Honor" in item_type:
            title = item.get("title")
            if title:
                honors.append(
                    HonorAward(
                        title=title,
                        issuer=item.get("issuer"),
                        issue_date=format_single_date(item.get("issueDate")),
                        description=item.get("description"),
                    )
                )
        elif "Project" in item_type:
            title = item.get("title")
            if title:
                projects.append(
                    Project(
                        title=title,
                        occupation=item.get("occupation"),
                        date_range=parse_date_dict(item.get("timePeriod")),
                        url=item.get("url"),
                        description=item.get("description"),
                    )
                )
        elif "Publication" in item_type:
            name = item.get("name")
            if name:
                publications.append(
                    Publication(
                        name=name,
                        publisher=item.get("publisher"),
                        publication_date=format_single_date(item.get("date")),
                        url=item.get("url"),
                        description=item.get("description"),
                    )
                )

    # Basic info from profile_entity
    vanity_name = (
        profile_entity.get("publicIdentifier")
        or profile_entity.get("vanityName")
        or fallback_vanity_name
    )
    profile_url = f"https://www.linkedin.com/in/{vanity_name}"
    first_name = profile_entity.get("firstName")
    last_name = profile_entity.get("lastName")
    full_name = f"{first_name or ''} {last_name or ''}".strip() or None
    headline = profile_entity.get("headline")
    about = profile_entity.get("summary")
    industry_name = profile_entity.get("industryName")
    entity_urn = profile_entity.get("entityUrn")

    location = LocationInfo(
        location_name=profile_entity.get("locationName") or profile_entity.get("geoLocationName"),
        geo_country_name=profile_entity.get("geoCountryName"),
        geo_country_urn=profile_entity.get("geoCountryUrn"),
        postal_code=profile_entity.get("postalCode"),
    )

    birth_date = format_single_date(profile_entity.get("birthDateOn"))
    profile_pic = extract_vector_image(
        profile_entity.get("picture") or profile_entity.get("displayPictureUrl")
    )
    bg_pic = extract_vector_image(profile_entity.get("backgroundImage"))

    return ProfileData(
        vanity_name=vanity_name,
        profile_url=profile_url,
        entity_urn=entity_urn,
        first_name=first_name,
        last_name=last_name,
        full_name=full_name,
        headline=headline,
        about=about,
        industry_name=industry_name,
        location=location,
        birth_date=birth_date,
        profile_picture=profile_pic,
        background_cover_picture=bg_pic,
        experience=experiences,
        education=educations,
        skills=skills,
        certifications=certifications,
        languages=languages,
        volunteer_experience=volunteer,
        honors_awards=honors,
        projects=projects,
        publications=publications,
    )


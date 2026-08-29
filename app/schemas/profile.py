"""Pydantic schemas for parsed LinkedIn profile data."""

from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl


class DateRange(BaseModel):
    """Represents a date range with optional start and end dates."""

    start_month: Optional[int] = Field(default=None, ge=1, le=12)
    start_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    end_month: Optional[int] = Field(default=None, ge=1, le=12)
    end_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    start_date_formatted: Optional[str] = Field(
        default=None, description="Formatted start date string, e.g., 'Jan 2020'"
    )
    end_date_formatted: Optional[str] = Field(
        default=None, description="Formatted end date string, e.g., 'Present' or 'Dec 2023'"
    )


class ImageArtifact(BaseModel):
    """Represents an image artifact at a specific resolution."""

    width: Optional[int] = None
    height: Optional[int] = None
    url: Optional[str] = None


class ProfileImage(BaseModel):
    """Image representation including high-res URL and artifacts."""

    original_url: Optional[str] = Field(
        default=None, description="Direct URL to the highest resolution image"
    )
    artifacts: List[ImageArtifact] = Field(
        default_factory=list, description="Available image dimensions and URLs"
    )


class Experience(BaseModel):
    """Work experience item."""

    company_name: Optional[str] = Field(default=None, description="Company name")
    company_urn: Optional[str] = Field(default=None, description="LinkedIn Company URN")
    company_logo_url: Optional[str] = Field(default=None, description="Company logo image URL")
    title: Optional[str] = Field(default=None, description="Job title / Position")
    location_name: Optional[str] = Field(default=None, description="Job location")
    employment_type: Optional[str] = Field(
        default=None, description="e.g. Full-time, Part-time, Contract, Internship"
    )
    date_range: Optional[DateRange] = Field(default=None, description="Employment dates")
    is_current: bool = Field(default=False, description="Whether this is the current job")
    description: Optional[str] = Field(default=None, description="Role description/responsibilities")


class Education(BaseModel):
    """Education history item."""

    school_name: Optional[str] = Field(default=None, description="University / College / School")
    school_urn: Optional[str] = Field(default=None, description="LinkedIn School URN")
    school_logo_url: Optional[str] = Field(default=None, description="School logo image URL")
    degree_name: Optional[str] = Field(default=None, description="Degree, e.g., Bachelor of Science")
    field_of_study: Optional[str] = Field(default=None, description="Major / Field of study")
    grade: Optional[str] = Field(default=None, description="GPA or Grade")
    date_range: Optional[DateRange] = Field(default=None, description="Education start and end dates")
    activities: Optional[str] = Field(default=None, description="Activities and societies")
    description: Optional[str] = Field(default=None, description="Additional notes or description")


class Skill(BaseModel):
    """Skill item with optional endorsement count."""

    name: str = Field(..., description="Skill name, e.g., Python, Machine Learning")
    endorsements_count: int = Field(default=0, ge=0, description="Number of endorsements received")


class Certification(BaseModel):
    """License or certification item."""

    name: str = Field(..., description="Certification name")
    authority: Optional[str] = Field(default=None, description="Issuing organization")
    license_number: Optional[str] = Field(default=None, description="License or credential ID")
    url: Optional[str] = Field(default=None, description="Credential URL")
    issue_date: Optional[str] = Field(default=None, description="Issue date formatted")
    expiration_date: Optional[str] = Field(default=None, description="Expiration date formatted")
    display_source: Optional[str] = Field(default=None, description="Display source")


class Language(BaseModel):
    """Language item with proficiency level."""

    name: str = Field(..., description="Language name, e.g., English, Spanish")
    proficiency: Optional[str] = Field(
        default=None, description="e.g. Native or bilingual, Professional working, Elementary"
    )


class VolunteerExperience(BaseModel):
    """Volunteer experience item."""

    role: Optional[str] = Field(default=None, description="Volunteer role")
    organization_name: Optional[str] = Field(default=None, description="Organization name")
    cause: Optional[str] = Field(default=None, description="Cause supported")
    date_range: Optional[DateRange] = Field(default=None, description="Dates of service")
    description: Optional[str] = Field(default=None, description="Description of volunteer work")


class HonorAward(BaseModel):
    """Honor or award item."""

    title: str = Field(..., description="Award title")
    issuer: Optional[str] = Field(default=None, description="Issuing organization")
    issue_date: Optional[str] = Field(default=None, description="Issue date")
    description: Optional[str] = Field(default=None, description="Description of honor")


class Project(BaseModel):
    """Project item."""

    title: str = Field(..., description="Project title")
    occupation: Optional[str] = Field(default=None, description="Associated occupation / role")
    date_range: Optional[DateRange] = Field(default=None, description="Project duration")
    url: Optional[str] = Field(default=None, description="Project URL")
    description: Optional[str] = Field(default=None, description="Project description")


class Publication(BaseModel):
    """Publication item."""

    name: str = Field(..., description="Publication title")
    publisher: Optional[str] = Field(default=None, description="Publisher name")
    publication_date: Optional[str] = Field(default=None, description="Publication date")
    url: Optional[str] = Field(default=None, description="Publication URL")
    description: Optional[str] = Field(default=None, description="Publication description")


class LocationInfo(BaseModel):
    """Location details."""

    location_name: Optional[str] = Field(default=None, description="General location string")
    geo_country_name: Optional[str] = Field(default=None, description="Country name")
    geo_country_urn: Optional[str] = Field(default=None, description="Country URN")
    geo_location_urn: Optional[str] = Field(default=None, description="Geo location URN")
    postal_code: Optional[str] = Field(default=None, description="Postal code")


class ProfileData(BaseModel):
    """Complete structured LinkedIn Profile representation."""

    vanity_name: str = Field(..., description="Public LinkedIn vanity URL handle / slug")
    profile_url: str = Field(..., description="Full canonical LinkedIn profile URL")
    entity_urn: Optional[str] = Field(default=None, description="LinkedIn Member URN")
    first_name: Optional[str] = Field(default=None, description="First name")
    last_name: Optional[str] = Field(default=None, description="Last name")
    full_name: Optional[str] = Field(default=None, description="Full formatted name")
    headline: Optional[str] = Field(default=None, description="Profile headline / tagline")
    about: Optional[str] = Field(default=None, description="Summary / About bio section")
    industry_name: Optional[str] = Field(default=None, description="Industry name")
    location: Optional[LocationInfo] = Field(default=None, description="Location details")
    birth_date: Optional[str] = Field(default=None, description="Birth date if publicly visible")
    profile_picture: Optional[ProfileImage] = Field(
        default=None, description="Profile avatar picture URLs"
    )
    background_cover_picture: Optional[ProfileImage] = Field(
        default=None, description="Background cover image URLs"
    )

    # Detailed collections
    experience: List[Experience] = Field(
        default_factory=list, description="Work history experiences"
    )
    education: List[Education] = Field(
        default_factory=list, description="Educational background"
    )
    skills: List[Skill] = Field(
        default_factory=list, description="Verified or listed skills"
    )
    certifications: List[Certification] = Field(
        default_factory=list, description="Licenses and certifications"
    )
    languages: List[Language] = Field(
        default_factory=list, description="Languages spoken"
    )
    volunteer_experience: List[VolunteerExperience] = Field(
        default_factory=list, description="Volunteer experiences"
    )
    honors_awards: List[HonorAward] = Field(
        default_factory=list, description="Honors and awards"
    )
    projects: List[Project] = Field(
        default_factory=list, description="Featured projects"
    )
    publications: List[Publication] = Field(
        default_factory=list, description="Publications"
    )


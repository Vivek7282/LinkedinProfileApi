"""Pytest configuration and realistic mock Voyager payload fixtures."""

import pytest
from typing import Any, Dict


@pytest.fixture
def mock_voyager_profile_view_payload() -> Dict[str, Any]:
    """Realistic mock response from /voyager/api/identity/profiles/{public_id}/profileView."""
    return {
        "profile": {
            "vanityName": "williamhgates",
            "firstName": "Bill",
            "lastName": "Gates",
            "headline": "Co-chair, Bill & Melinda Gates Foundation",
            "summary": "Co-chair of the Bill & Melinda Gates Foundation. Founder of Breakthrough Energy. Co-founder of Microsoft.",
            "industryName": "Philanthropy",
            "locationName": "Seattle, Washington, United States",
            "geoCountryName": "United States",
            "geoCountryUrn": "urn:li:fs_geo:103644278",
            "postalCode": "98101",
            "birthDateOn": {"month": 10, "day": 28, "year": 1955},
            "entityUrn": "urn:li:fs_profile:ACoAAA8BYqEBCGLgT1GjYqg",
            "miniProfile": {
                "entityUrn": "urn:li:fs_miniProfile:ACoAAA8BYqEBCGLgT1GjYqg",
                "publicIdentifier": "williamhgates",
                "firstName": "Bill",
                "lastName": "Gates",
                "occupation": "Co-chair, Bill & Melinda Gates Foundation",
                "picture": {
                    "com.linkedin.common.VectorImage": {
                        "rootUrl": "https://media.licdn.com/dms/image/D5603AQFv",
                        "artifacts": [
                            {"width": 100, "height": 100, "fileIdentifyingUrlPathSegment": "/small.jpg"},
                            {"width": 400, "height": 400, "fileIdentifyingUrlPathSegment": "/large.jpg"},
                        ],
                    }
                },
                "backgroundImage": {
                    "com.linkedin.common.VectorImage": {
                        "rootUrl": "https://media.licdn.com/dms/image/D5616AQ",
                        "artifacts": [
                            {"width": 800, "height": 200, "fileIdentifyingUrlPathSegment": "/banner.jpg"},
                        ],
                    }
                },
            },
        },
        "positionView": {
            "elements": [
                {
                    "companyName": "Bill & Melinda Gates Foundation",
                    "companyUrn": "urn:li:fs_miniCompany:12345",
                    "title": "Co-chair",
                    "locationName": "Seattle, WA",
                    "employmentType": "Full-time",
                    "timePeriod": {
                        "startDate": {"month": 1, "year": 2000},
                    },
                    "description": "Guided by the belief that every life has equal value, the Bill & Melinda Gates Foundation works to help all people lead healthy, productive lives.",
                    "company": {
                        "miniCompany": {
                            "entityUrn": "urn:li:fs_miniCompany:12345",
                            "name": "Bill & Melinda Gates Foundation",
                            "logo": {
                                "com.linkedin.common.VectorImage": {
                                    "rootUrl": "https://media.licdn.com/dms/image/gates_logo",
                                    "artifacts": [{"width": 200, "height": 200, "fileIdentifyingUrlPathSegment": "/logo.png"}],
                                }
                            }
                        }
                    }
                },
                {
                    "companyName": "Microsoft",
                    "companyUrn": "urn:li:fs_miniCompany:1035",
                    "title": "Co-founder",
                    "locationName": "Redmond, WA",
                    "employmentType": "Full-time",
                    "timePeriod": {
                        "startDate": {"month": 4, "year": 1975},
                        "endDate": {"month": 6, "year": 2008},
                    },
                    "description": "Co-founded Microsoft with Paul Allen.",
                }
            ]
        },
        "educationView": {
            "elements": [
                {
                    "schoolName": "Harvard University",
                    "schoolUrn": "urn:li:fs_miniSchool:18483",
                    "degreeName": "Honorary Doctorate",
                    "fieldOfStudy": "Law",
                    "timePeriod": {
                        "startDate": {"year": 1973},
                        "endDate": {"year": 1975},
                    },
                    "activities": "Currier House, Harvard Computing Lab",
                    "notes": "Left early to found Microsoft.",
                    "school": {
                        "miniSchool": {
                            "logo": {
                                "com.linkedin.common.VectorImage": {
                                    "rootUrl": "https://media.licdn.com/dms/image/harvard",
                                    "artifacts": [{"width": 200, "height": 200, "fileIdentifyingUrlPathSegment": "/harvard.png"}],
                                }
                            }
                        }
                    }
                }
            ]
        },
        "skillView": {
            "elements": [
                {"name": "Philanthropy", "endorsementsCount": 999},
                {"name": "Software Development", "endorsementsCount": 500},
                {"name": "Energy Innovation", "endorsementCount": 240},
            ]
        },
        "certificationView": {
            "elements": [
                {
                    "name": "Honorary Knight Commander of the Order of the British Empire (KBE)",
                    "authority": "British Crown",
                    "licenseNumber": "KBE-2005",
                    "url": "https://www.royal.uk",
                    "timePeriod": {
                        "startDate": {"year": 2005, "month": 3},
                    },
                    "displaySource": "royal.uk",
                }
            ]
        },
        "languageView": {
            "elements": [
                {"name": "English", "proficiency": "NATIVE_OR_BILINGUAL"},
                {"name": "French", "proficiency": "ELEMENTARY"},
            ]
        },
        "volunteerExperienceView": {
            "elements": [
                {
                    "role": "Global Health Champion",
                    "organizationName": "Global Polio Eradication Initiative",
                    "cause": "Health",
                    "timePeriod": {
                        "startDate": {"year": 2008},
                    },
                    "description": "Supporting global eradication of polio.",
                }
            ]
        },
        "honorView": {
            "elements": [
                {
                    "title": "Presidential Medal of Freedom",
                    "issuer": "Executive Office of the President of the United States",
                    "issueDate": {"year": 2016, "month": 11},
                    "description": "Awarded by President Barack Obama for contributions to philanthropy.",
                }
            ]
        },
        "projectView": {
            "elements": [
                {
                    "title": "Breakthrough Energy",
                    "occupation": "Founder",
                    "timePeriod": {
                        "startDate": {"year": 2015},
                    },
                    "url": "https://www.breakthroughenergy.org",
                    "description": "Accelerating the innovation needed to reach net-zero emissions.",
                }
            ]
        },
        "publicationView": {
            "elements": [
                {
                    "name": "How to Avoid a Climate Disaster",
                    "publisher": "Knopf",
                    "date": {"year": 2021, "month": 2},
                    "url": "https://www.gatesnotes.com",
                    "description": "The solutions we have and the breakthroughs we need.",
                }
            ]
        },
    }


@pytest.fixture
def mock_dash_normalized_payload() -> Dict[str, Any]:
    """Mock response from /voyager/api/identity/dash/profiles normalized format."""
    return {
        "included": [
            {
                "$type": "com.linkedin.voyager.dash.identity.profile.Profile",
                "publicIdentifier": "satyanadella",
                "firstName": "Satya",
                "lastName": "Nadella",
                "headline": "Chairman and CEO at Microsoft",
                "summary": "Chairman and CEO of Microsoft.",
                "industryName": "Software Development",
                "locationName": "Greater Seattle Area",
            },
            {
                "$type": "com.linkedin.voyager.dash.identity.profile.Position",
                "companyName": "Microsoft",
                "title": "Chairman and CEO",
                "timePeriod": {
                    "startDate": {"month": 2, "year": 2014}
                },
                "description": "Leading Microsoft's mission.",
            },
            {
                "$type": "com.linkedin.voyager.dash.identity.profile.Education",
                "schoolName": "University of Chicago Booth School of Business",
                "degreeName": "MBA",
                "timePeriod": {
                    "startDate": {"year": 1995},
                    "endDate": {"year": 1997}
                }
            },
            {
                "$type": "com.linkedin.voyager.dash.identity.profile.Skill",
                "name": "Cloud Computing",
                "endorsementCount": 99,
            }
        ]
    }


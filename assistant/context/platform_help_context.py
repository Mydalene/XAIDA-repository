from dataset.sample_dataset_loader import SAMPLE_DATASETS


XAIDA_SURVEY_URL = (
    "https://forms.cloud.microsoft/Pages/ResponsePage.aspx?"
    "id=7ejkd1ByCUyx1a4xmBBBZy6uXT3TbvBNoqo8jp11bgxURERMNVNYWFMzRURMRExRU0FJMUo3VFFLRC4u"
    "&embed=true"
)


def build_platform_help_context():
    return {
        "about_feedback_help": {
            "maintainer": "XAIDA Project Team (anonymous)",
            "purpose": (
                "XAIDA is a prototype application for audit data analysis, "
                "anomaly review, findings management, and report generation."
            ),
            "support": (
                "For deployment support, contact the organization's XAIDA "
                "administrator."
            ),
        },
        "evaluation_survey_help": {
            "status": "available",
            "optional": True,
            "survey_url": XAIDA_SURVEY_URL,
            "locations": [
                "About & feedback section",
                "Audit completion dialog after the audit is completed",
            ],
            "separation": (
                "Survey responses are separate from audit findings, reports, "
                "and Vertex AI assistant evaluation records."
            ),
            "submission_claim": (
                "XAIDA chat cannot verify whether a survey submission occurred."
            ),
            "link_instruction": (
                "Use the visible Open survey or Open survey in a new tab button "
                "in the About & feedback dialog. Do not invent or summarize a "
                "survey URL if it was not supplied in the evidence context."
            ),
        },
        "dataset_upload_requirements": {
            "accepted_formats": [".csv", ".xlsx"],
            "requirements": [
                "The file must contain at least one data row and one column.",
                "The first row is read as the column header.",
            ],
        },
        "dataset_upload_location": (
            "Upload a dataset using the upload control in the left-side panel. "
            "The Dataset evidence tab displays the loaded dataset; it is not "
            "the upload location."
        ),
        "sample_dataset_catalog": list(SAMPLE_DATASETS),
        "evidence_tab_contents": {
            "Lineage": [
                "Dataset versions",
                "CSV download for each selected dataset version",
                "Dataset change history",
                "Removed duplicate artifact details",
            ],
            "Findings": [
                "Findings register and status metrics",
                "Source and findings dataset versions",
            ],
        },
        "platform_navigation_help": {
            "evidence_tabs": [
                "Dataset",
                "Data Processing",
                "Duplicate Review",
                "Anomaly Detection",
                "Explainability",
                "Audit Review",
                "Findings",
                "Reports",
                "Lineage",
                "Audit Trail",
            ],
            "navigation": (
                "Use the evidence tabs in the main workspace to inspect "
                "audit data. Workflow actions are available in the sidebar "
                "and change as the audit progresses."
            ),
            "workflow_stages": [
                "Initialization",
                "Dataset",
                "Data Preparation",
                "Duplicate Review",
                "Analysis",
                "Explainability",
                "Audit Review",
                "Findings",
                "Reporting",
                "Audit Completion",
            ],
        },
    }

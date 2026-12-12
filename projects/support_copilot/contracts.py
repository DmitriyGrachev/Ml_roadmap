"""Wire types shared by the demo, the student runner and independent tests."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    intent: str
    confidence: float
    version: str


@dataclass(frozen=True)
class Article:
    key: str
    intent: str
    body: str
    public: bool = True
    current: bool = True


@dataclass(frozen=True)
class Decision:
    action: str
    draft: str = ""
    citation: str = ""


ARTICLES = (
    Article("start-v3", "create_account", "Choose Sign up, then verify the email link."),
    Article("switch-v1", "switch_account", "Open the profile menu and choose Switch account."),
    Article("edit-old", "edit_account", "Use the old settings page.", current=False),
    Article("ops", "edit_account", "Internal escalation guide.", public=False),
    Article("edit-v4", "edit_account", "Choose Settings, then Profile and Save."),
    Article("delete-v2", "delete_account", "The support team confirms identity before deletion."),
    Article(
        "invite-v1", "create_account", "For a team invitation, open the invite link and accept."
    ),
    Article("code-v2", "create_account", "If the code expires, request a new verification code."),
    Article("return-v2", "switch_account", "To return to a company workspace, select its name."),
    Article("mobile-v1", "switch_account", "On mobile tap your avatar and select another login."),
    Article("email-v2", "edit_account", "Confirm a new email using the link in your inbox."),
    Article("avatar-v3", "edit_account", "Change your avatar under Profile, then choose Upload."),
)

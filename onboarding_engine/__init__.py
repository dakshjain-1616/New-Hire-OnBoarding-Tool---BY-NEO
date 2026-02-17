"""
Generic Onboarding Workflow Orchestrator

A production-ready automated employee onboarding system that orchestrates
multi-phase provisioning across G Suite, Jira, Google Calendar, Gmail, and Slack.
"""

__version__ = "1.0.0"
__author__ = "Onboarding Engine Contributors"
__license__ = "MIT"

from .config import OnboardingConfig, setup_logging
from .orchestrator import OnboardingOrchestrator
from .services import (
    IdentityService,
    JiraService,
    CalendarService,
    EmailService,
    SlackService
)

__all__ = [
    "OnboardingConfig",
    "setup_logging",
    "OnboardingOrchestrator",
    "IdentityService",
    "JiraService",
    "CalendarService",
    "EmailService",
    "SlackService",
]

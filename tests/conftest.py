"""
Pytest configuration and shared fixtures.
"""

import pytest
from technova_onboarding.config import OnboardingConfig


@pytest.fixture
def mock_config():
    """Create a mock OnboardingConfig for testing."""
    return OnboardingConfig(
        gsuite_api_key="test_gsuite_key",
        gsuite_service_account="test@service.account.com",
        jira_api_token="test_jira_token",
        jira_admin_email="admin@test.com",
        google_calendar_api_key="test_calendar_key",
        gmail_api_key="test_gmail_key",
        slack_api_token="test_slack_token",
        log_level="DEBUG",
        log_file="test.log",
        retry_attempts=2
    )

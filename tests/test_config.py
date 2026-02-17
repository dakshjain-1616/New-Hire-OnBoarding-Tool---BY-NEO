import os
import pytest
from technova_onboarding.config import OnboardingConfig

class TestOnboardingConfig:
    def test_from_environment_success(self, monkeypatch):
        env_vars = {
            'GSUITE_API_KEY': 'test_gsuite_key_12345',
            'GSUITE_SERVICE_ACCOUNT': 'test@service.account.com',
            'JIRA_API_TOKEN': 'test_jira_token_67890',
            'JIRA_ADMIN_EMAIL': 'admin@test.com',
            'GOOGLE_CALENDAR_API_KEY': 'test_calendar_key_abcde',
            'GMAIL_API_KEY': 'test_gmail_key_fghij',
            'SLACK_API_TOKEN': 'test_slack_token_xyz',
        }
        for key, value in env_vars.items():
            monkeypatch.setenv(key, value)
        config = OnboardingConfig.from_environment()
        assert config.gsuite_api_key == 'test_gsuite_key_12345'
        assert config.gsuite_service_account == 'test@service.account.com'
        assert config.jira_api_token == 'test_jira_token_67890'
        assert config.jira_admin_email == 'admin@test.com'
        assert config.google_calendar_api_key == 'test_calendar_key_abcde'
        assert config.gmail_api_key == 'test_gmail_key_fghij'
        assert config.log_level == 'INFO'
        assert config.retry_attempts == 2

    def test_from_environment_with_optional_vars(self, monkeypatch):
        env_vars = {
            'GSUITE_API_KEY': 'test_key_1',
            'GSUITE_SERVICE_ACCOUNT': 'service@test.com',
            'JIRA_API_TOKEN': 'test_token_1',
            'JIRA_ADMIN_EMAIL': 'admin@test.com',
            'GOOGLE_CALENDAR_API_KEY': 'test_key_2',
            'GMAIL_API_KEY': 'test_key_3',
            'SLACK_API_TOKEN': 'test_slack_token_xyz',
            'LOG_LEVEL': 'DEBUG',
            'LOG_FILE': 'custom.log',
            'RETRY_ATTEMPTS': '5',
        }
        for key, value in env_vars.items():
            monkeypatch.setenv(key, value)
        config = OnboardingConfig.from_environment()
        assert config.log_level == 'DEBUG'
        assert config.log_file == 'custom.log'
        assert config.retry_attempts == 5

    def test_from_environment_missing_required_var(self, monkeypatch):
        env_vars = {
            'GSUITE_API_KEY': 'test_key',
            'GSUITE_SERVICE_ACCOUNT': 'service@test.com',
            'JIRA_ADMIN_EMAIL': 'admin@test.com',
            'GOOGLE_CALENDAR_API_KEY': 'test_key_2',
            'GMAIL_API_KEY': 'test_key_3',
            'SLACK_API_TOKEN': 'test_slack_token_xyz',
        }
        for key, value in env_vars.items():
            monkeypatch.setenv(key, value)
        # Remove a required variable
        monkeypatch.delenv('JIRA_API_TOKEN', raising=False)
        with pytest.raises(EnvironmentError) as exc_info:
            OnboardingConfig.from_environment()
        assert "Missing required environment variables" in str(exc_info.value)
        assert "JIRA_API_TOKEN" in str(exc_info.value)

    def test_mask_sensitive_data(self, monkeypatch):
        env_vars = {
            'GSUITE_API_KEY': 'test_gsuite_key_12345',
            'GSUITE_SERVICE_ACCOUNT': 'service@test.com',
            'JIRA_API_TOKEN': 'test_jira_token_67890',
            'JIRA_ADMIN_EMAIL': 'admin@test.com',
            'GOOGLE_CALENDAR_API_KEY': 'test_calendar_key_abcde',
            'GMAIL_API_KEY': 'test_gmail_key_fghij',
            'SLACK_API_TOKEN': 'test_slack_token_xyz',
        }
        for key, value in env_vars.items():
            monkeypatch.setenv(key, value)
        config = OnboardingConfig.from_environment()
        masked = config.mask_sensitive_data()
        assert masked['gsuite_api_key'] == 'test...2345'
        assert masked['jira_api_token'] == 'test...7890'
        assert masked['google_calendar_api_key'] == 'test...bcde'
        assert masked['gmail_api_key'] == 'test...ghij'
        assert masked['gsuite_service_account'] == 'service@test.com'
        assert masked['jira_admin_email'] == 'admin@test.com'

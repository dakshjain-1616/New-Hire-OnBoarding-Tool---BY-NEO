"""
Unit tests for orchestrator workflow logic.
Tests phase execution, state transitions, and error handling.
"""

import pytest
import json
from pathlib import Path
from datetime import datetime
from technova_onboarding.config import OnboardingConfig
from technova_onboarding.orchestrator import OnboardingOrchestrator, load_employee_data


@pytest.fixture
def mock_config():
    """Create a mock configuration for testing."""
    return OnboardingConfig(
        gsuite_api_key="test_gsuite_key",
        gsuite_service_account="test@service.account.com",
        jira_api_token="test_jira_token",
        jira_admin_email="admin@test.com",
        google_calendar_api_key="test_calendar_key",
        gmail_api_key="test_gmail_key",
        slack_api_token="test_slack_token",
        log_level="INFO",
        log_file="test.log",
        retry_attempts=2
    )


@pytest.fixture
def sample_employee_data():
    """Create sample employee data for testing."""
    return {
        "first_name": "Test", "last_name": "User", "display_name": "Test User",
        "email": "test.user@neo.ai", "personal_email": "test@personal.com",
        "role": "Software Engineer", "start_date": "2025-03-03",
        "org_unit": "/Engineering", "domain": "neo.ai",
        "email_groups": ["engineering@neo.ai"],
        "jira_workspace": "neo-workspace", "jira_role": "Developer",
        "jira_team": "Engineering", "jira_projects": {"ENG-CORE": "Developer"},
        "team_leads": ["Alex Chen"], "calendar_window_start": "2025-03-03T00:00:00",
        "calendar_window_end": "2025-03-07T23:59:59", "preferred_meeting_times": [10, 14],
        "manager_name": "Manager", "it_contact": "it@neo.ai", "hr_contact": "hr@neo.ai"
    }


class TestOnboardingOrchestrator:
    """Test suite for OnboardingOrchestrator."""
    
    def test_initialization(self, mock_config):
        """Test orchestrator initialization."""
        orchestrator = OnboardingOrchestrator(mock_config)
        assert orchestrator.config == mock_config
        assert orchestrator.phase_results == {}
    
    def test_log_action(self, mock_config):
        """Test thread-safe action logging."""
        orchestrator = OnboardingOrchestrator(mock_config)
        orchestrator.log_action("Test Phase", "Test Action", "SUCCESS")
        assert len(orchestrator.audit_log) == 1
    
    def test_execute_phase1_identity(self, mock_config, sample_employee_data):
        """Test Phase 1 execution."""
        orchestrator = OnboardingOrchestrator(mock_config)
        result = orchestrator.execute_phase1_identity(sample_employee_data)
        assert result["status"] == "SUCCESS"
        assert "email" in result
    
    def test_generate_report(self, mock_config, sample_employee_data):
        """Test report generation."""
        orchestrator = OnboardingOrchestrator(mock_config)
        orchestrator.start_time = datetime.utcnow()
        orchestrator.phase_results["phase1"] = {"status": "SUCCESS"}
        orchestrator.phase_results["phase2"] = {"status": "SUCCESS"}
        orchestrator.phase_results["phase3"] = {"status": "SUCCESS"}
        orchestrator.phase_results["phase2_5"] = {"status": "SUCCESS"}
        orchestrator.phase_results["phase4"] = {"status": "SUCCESS"}
        orchestrator.end_time = datetime.utcnow()
        report = orchestrator.generate_report(sample_employee_data)
        assert report["onboarding_status"] == "COMPLETE"


class TestLoadEmployeeData:
    """Test suite for employee data loading."""
    
    def test_load_employee_data_file_not_found(self):
        """Test error when file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            load_employee_data("/nonexistent/file.json")

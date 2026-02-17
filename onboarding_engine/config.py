"""
Configuration management with environment variable validation.
Loads and validates required API keys and configuration from environment.
"""

import os
import sys
import json
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class CompanyConfig:
    """Company-specific branding and configuration."""
    
    company_name: str = "Your Company"
    company_domain: str = "company.com"
    email_from_address: str = "onboarding@company.com"
    
    # Email groups template
    email_groups: List[str] = field(default_factory=list)
    
    # Jira configuration
    jira_workspace: str = "company-workspace"
    jira_default_team: str = "Engineering"
    
    # Slack configuration
    slack_workspace: str = "company-workspace"
    slack_channels: List[str] = field(default_factory=lambda: ["#general", "#engineering"])
    slack_welcome_channel: str = "#general"
    
    # Email template customization
    notion_base_url: str = "https://notion.company.com"
    culture_handbook_url: str = "https://notion.company.com/culture-handbook"
    
    # Contact information
    it_contact: str = "it@company.com"
    hr_contact: str = "hr@company.com"
    
    @classmethod
    def from_json(cls, config_path: str) -> 'CompanyConfig':
        """Load company configuration from JSON file."""
        with open(config_path, 'r') as f:
            data = json.load(f)
        
        return cls(
            company_name=data.get('company_name', 'Your Company'),
            company_domain=data.get('company_domain', 'company.com'),
            email_from_address=data.get('email_from_address', 'onboarding@company.com'),
            email_groups=data.get('email_groups', []),
            jira_workspace=data.get('jira_workspace', 'company-workspace'),
            jira_default_team=data.get('jira_default_team', 'Engineering'),
            slack_workspace=data.get('slack_workspace', 'company-workspace'),
            slack_channels=data.get('slack_channels', ['#general', '#engineering']),
            slack_welcome_channel=data.get('slack_welcome_channel', '#general'),
            notion_base_url=data.get('notion_base_url', 'https://notion.company.com'),
            culture_handbook_url=data.get('culture_handbook_url', 'https://notion.company.com/culture-handbook'),
            it_contact=data.get('it_contact', 'it@company.com'),
            hr_contact=data.get('hr_contact', 'hr@company.com')
        )


@dataclass
class OnboardingConfig:
    """Configuration dataclass for onboarding workflow."""
    
    # API Keys
    gsuite_api_key: str
    gsuite_service_account: str
    jira_api_token: str
    jira_admin_email: str
    google_calendar_api_key: str
    gmail_api_key: str
    slack_api_token: str
    
    # Company configuration
    company: CompanyConfig = field(default_factory=CompanyConfig)
    
    # Optional Configuration
    log_level: str = "INFO"
    log_file: str = "onboarding.log"
    retry_attempts: int = 2
    
    @classmethod
    def from_environment(cls, company_config_path: Optional[str] = None) -> 'OnboardingConfig':
        """
        Load configuration from environment variables.
        
        Args:
            company_config_path: Optional path to company configuration JSON
        
        Required environment variables:
            - GSUITE_API_KEY: G Suite Admin API key
            - GSUITE_SERVICE_ACCOUNT: Service account email for G Suite
            - JIRA_API_TOKEN: Jira API token
            - JIRA_ADMIN_EMAIL: Jira admin email
            - GOOGLE_CALENDAR_API_KEY: Google Calendar API key
            - GMAIL_API_KEY: Gmail API key
            - SLACK_API_TOKEN: Slack API token
        
        Optional environment variables:
            - COMPANY_CONFIG_PATH: Path to company configuration JSON
            - LOG_LEVEL: Logging level (default: INFO)
            - LOG_FILE: Log file path (default: onboarding.log)
            - RETRY_ATTEMPTS: Number of retry attempts (default: 2)
        
        Returns:
            OnboardingConfig instance
        
        Raises:
            EnvironmentError: If required environment variables are missing
        """
        missing_vars = []
        
        # Required environment variables
        required_vars = {
            'GSUITE_API_KEY': 'G Suite Admin API key',
            'GSUITE_SERVICE_ACCOUNT': 'G Suite service account email',
            'JIRA_API_TOKEN': 'Jira API token',
            'JIRA_ADMIN_EMAIL': 'Jira admin email',
            'GOOGLE_CALENDAR_API_KEY': 'Google Calendar API key',
            'GMAIL_API_KEY': 'Gmail API key',
            'SLACK_API_TOKEN': 'Slack API token'
        }
        
        # Check for missing required variables
        for var_name, description in required_vars.items():
            if not os.environ.get(var_name):
                missing_vars.append(f"  - {var_name}: {description}")
        
        if missing_vars:
            error_msg = (
                "\n❌ CONFIGURATION ERROR: Missing required environment variables\n\n"
                + "\n".join(missing_vars) + "\n\n"
                "Please set these environment variables before running the workflow.\n"
                "See README.md or .env.template for configuration instructions.\n"
            )
            logger.error(error_msg)
            raise EnvironmentError(error_msg)
        
        # Load company configuration
        config_path = company_config_path or os.environ.get('COMPANY_CONFIG_PATH')
        if config_path and Path(config_path).exists():
            company = CompanyConfig.from_json(config_path)
            logger.info(f"✅ Loaded company configuration from: {config_path}")
        else:
            company = CompanyConfig()
            logger.warning("⚠️  No company configuration found, using defaults")
        
        # Load configuration
        config = cls(
            gsuite_api_key=os.environ['GSUITE_API_KEY'],
            gsuite_service_account=os.environ['GSUITE_SERVICE_ACCOUNT'],
            jira_api_token=os.environ['JIRA_API_TOKEN'],
            jira_admin_email=os.environ['JIRA_ADMIN_EMAIL'],
            google_calendar_api_key=os.environ['GOOGLE_CALENDAR_API_KEY'],
            gmail_api_key=os.environ['GMAIL_API_KEY'],
            slack_api_token=os.environ['SLACK_API_TOKEN'],
            company=company,
            log_level=os.environ.get('LOG_LEVEL', 'INFO'),
            log_file=os.environ.get('LOG_FILE', 'onboarding.log'),
            retry_attempts=int(os.environ.get('RETRY_ATTEMPTS', '2'))
        )
        
        logger.info("✅ Configuration loaded successfully from environment")
        logger.debug(f"Configuration: log_level={config.log_level}, "
                    f"log_file={config.log_file}, retry_attempts={config.retry_attempts}")
        
        return config
    
    def mask_sensitive_data(self) -> Dict[str, str]:
        """
        Return configuration with masked sensitive values for logging.
        
        Returns:
            Dict with masked API keys
        """
        def mask(value: str) -> str:
            if len(value) <= 8:
                return "***"
            return f"{value[:4]}...{value[-4:]}"
        
        return {
            'gsuite_api_key': mask(self.gsuite_api_key),
            'gsuite_service_account': self.gsuite_service_account,
            'jira_api_token': mask(self.jira_api_token),
            'jira_admin_email': self.jira_admin_email,
            'google_calendar_api_key': mask(self.google_calendar_api_key),
            'gmail_api_key': mask(self.gmail_api_key),
            'slack_api_token': mask(self.slack_api_token),
            'company_name': self.company.company_name,
            'log_level': self.log_level,
            'log_file': self.log_file,
            'retry_attempts': str(self.retry_attempts)
        }


def setup_logging(config: OnboardingConfig) -> None:
    """
    Configure structured logging to both console and file.
    
    Args:
        config: OnboardingConfig with logging settings
    """
    # Determine numeric log level
    numeric_level = getattr(logging, config.log_level.upper(), logging.INFO)
    
    # Create formatters
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler (INFO level)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    
    # File handler (DEBUG level for detailed logs)
    file_handler = logging.FileHandler(config.log_file, mode='a')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Capture all levels
    root_logger.handlers.clear()  # Remove any existing handlers
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    logger.info(f"Logging initialized: console={logging.getLevelName(console_handler.level)}, "
                f"file={config.log_file} ({logging.getLevelName(file_handler.level)})")

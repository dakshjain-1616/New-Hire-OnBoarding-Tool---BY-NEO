"""
Command-line interface for Generic Onboarding workflow orchestrator.
"""

import sys
import json
import argparse
from pathlib import Path
import logging
from datetime import datetime
import re

from . import __version__
from .config import OnboardingConfig, setup_logging
from .orchestrator import OnboardingOrchestrator, load_employee_data, load_employee_data_from_dict

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_date(date_str: str) -> bool:
    """Validate date format (YYYY-MM-DD)."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def validate_datetime(datetime_str: str) -> bool:
    """Validate datetime format (YYYY-MM-DDTHH:MM:SS)."""
    try:
        datetime.fromisoformat(datetime_str)
        return True
    except ValueError:
        return False


def get_input_with_validation(prompt: str, validator=None, default=None, required=True) -> str:
    """
    Get user input with optional validation.
    
    Args:
        prompt: The prompt to display
        validator: Optional validation function that returns True if valid
        default: Default value if user provides empty input
        required: Whether input is required
    
    Returns:
        Validated user input
    """
    while True:
        if default:
            user_input = input(f"{prompt} [{default}]: ").strip()
            if not user_input:
                user_input = default
        else:
            user_input = input(f"{prompt}: ").strip()
        
        if not user_input and not required:
            return ""
        
        if not user_input and required:
            print("❌ This field is required. Please provide a value.")
            continue
        
        if validator and not validator(user_input):
            print("❌ Invalid input format. Please try again.")
            continue
        
        return user_input


def get_list_input(prompt: str, separator: str = ",") -> list:
    """
    Get comma-separated list input from user.
    
    Args:
        prompt: The prompt to display
        separator: Separator character (default: comma)
    
    Returns:
        List of items
    """
    user_input = input(f"{prompt} (comma-separated): ").strip()
    if not user_input:
        return []
    return [item.strip() for item in user_input.split(separator) if item.strip()]


def get_dict_input(prompt: str, key_name: str, value_name: str) -> dict:
    """
    Get dictionary input from user (key:value pairs).
    
    Args:
        prompt: The prompt to display
        key_name: Name of the key field
        value_name: Name of the value field
    
    Returns:
        Dictionary of key-value pairs
    """
    result = {}
    print(f"\n{prompt}")
    print(f"Enter {key_name}:{value_name} pairs (one per line, empty line to finish)")
    
    while True:
        user_input = input(f"{key_name}:{value_name} > ").strip()
        if not user_input:
            break
        
        if ':' not in user_input:
            print("❌ Please use format: key:value")
            continue
        
        key, value = user_input.split(':', 1)
        result[key.strip()] = value.strip()
    
    return result


def interactive_wizard() -> dict:
    """
    Interactive wizard to collect employee onboarding data.
    
    Returns:
        Complete employee data dictionary
    """
    print("\n" + "="*60)
    print("INTERACTIVE ONBOARDING WIZARD")
    print("="*60)
    print("\nThis wizard will guide you through entering employee details")
    print("for the automated onboarding workflow.\n")
    
    # Employee Information
    print("📋 EMPLOYEE INFORMATION")
    print("-" * 60)
    first_name = get_input_with_validation("First Name", required=True)
    last_name = get_input_with_validation("Last Name", required=True)
    display_name = get_input_with_validation("Display Name", default=f"{first_name} {last_name}")
    personal_email = get_input_with_validation("Personal Email", validator=validate_email, required=True)
    role = get_input_with_validation("Role/Job Title", default="Engineer")
    start_date = get_input_with_validation("Start Date (YYYY-MM-DD)", validator=validate_date, required=True)
    org_unit = get_input_with_validation("Organization Unit", default="/Engineering")
    domain = get_input_with_validation("Company Domain (e.g., company.com)", required=True)
    
    # Email Groups
    print("\n📧 EMAIL GROUPS")
    print("-" * 60)
    print("Enter email groups the new hire should join")
    email_groups = get_list_input("Email Groups")
    if not email_groups:
        email_groups = [f"engineering@{domain}", f"all-hands@{domain}"]
        print(f"Using defaults: {', '.join(email_groups)}")
    
    # Jira Configuration
    print("\n🔧 JIRA CONFIGURATION")
    print("-" * 60)
    jira_workspace = get_input_with_validation("Jira Workspace", default="company-workspace")
    jira_role = get_input_with_validation("Jira Role", default="Developer")
    jira_team = get_input_with_validation("Jira Team", default="Engineering")
    
    print("\nJira Project Assignments")
    jira_projects = get_dict_input("Add Jira projects", "Project", "Role")
    if not jira_projects:
        jira_projects = {"ENG-CORE": "Developer"}
        print(f"Using default: {jira_projects}")
    
    # Slack Configuration
    print("\n💬 SLACK CONFIGURATION")
    print("-" * 60)
    slack_workspace = get_input_with_validation("Slack Workspace", default=jira_workspace)
    slack_channels = get_list_input("Slack Channels (e.g., #engineering, #general)")
    if not slack_channels:
        slack_channels = ["#general", "#engineering"]
        print(f"Using defaults: {', '.join(slack_channels)}")
    slack_welcome_channel = get_input_with_validation("Welcome Message Channel", default="#general")
    
    # Calendar Configuration
    print("\n📅 CALENDAR CONFIGURATION")
    print("-" * 60)
    team_leads = get_list_input("Team Leads for 1:1 meetings")
    if not team_leads:
        team_leads = ["Manager"]
        print(f"Using default: {team_leads}")
    
    # Optional: Team leads email mapping
    print("\nOptional: Provide email addresses for team leads")
    print("(Leave empty to skip - system will use name@domain)")
    team_leads_mapping = {}
    for lead in team_leads:
        email = get_input_with_validation(f"Email for {lead}", validator=validate_email, required=False)
        if email:
            team_leads_mapping[lead] = email
    
    window_start = get_input_with_validation(
        "Calendar Window Start (YYYY-MM-DDTHH:MM:SS)",
        validator=validate_datetime,
        default=f"{start_date}T00:00:00"
    )
    
    # Calculate default end date (5 business days from start)
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    default_end = start_dt.replace(hour=23, minute=59, second=59)
    # Add 5 days
    from datetime import timedelta
    default_end = default_end + timedelta(days=4)
    default_end_str = default_end.strftime('%Y-%m-%dT%H:%M:%S')
    
    window_end = get_input_with_validation(
        "Calendar Window End (YYYY-MM-DDTHH:MM:SS)",
        validator=validate_datetime,
        default=default_end_str
    )
    
    preferred_times_input = get_input_with_validation(
        "Preferred Meeting Times (hours, e.g., 10,14,15)",
        default="10,14,15"
    )
    preferred_times = [int(t.strip()) for t in preferred_times_input.split(',') if t.strip().isdigit()]
    
    # Contacts
    print("\n👤 CONTACT INFORMATION")
    print("-" * 60)
    manager_name = get_input_with_validation("Manager Name", required=True)
    it_contact = get_input_with_validation("IT Contact Email", validator=validate_email, default=f"it@{domain}")
    hr_contact = get_input_with_validation("HR Contact Email", validator=validate_email, default=f"hr@{domain}")
    
    # Construct the employee data dictionary
    employee_data = {
        "employee": {
            "first_name": first_name,
            "last_name": last_name,
            "display_name": display_name,
            "personal_email": personal_email,
            "role": role,
            "start_date": start_date,
            "org_unit": org_unit,
            "domain": domain
        },
        "email_groups": email_groups,
        "jira": {
            "workspace": jira_workspace,
            "role": jira_role,
            "team": jira_team,
            "projects": jira_projects
        },
        "slack": {
            "workspace": slack_workspace,
            "channels": slack_channels,
            "welcome_channel": slack_welcome_channel
        },
        "calendar": {
            "team_leads": team_leads,
            "window_start": window_start,
            "window_end": window_end,
            "preferred_times": preferred_times
        },
        "contacts": {
            "manager_name": manager_name,
            "it_contact": it_contact,
            "hr_contact": hr_contact
        }
    }
    
    # Add team leads mapping if provided
    if team_leads_mapping:
        employee_data["calendar"]["team_leads_mapping"] = team_leads_mapping
    
    # Display summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Employee: {display_name} ({role})")
    print(f"Email: {first_name.lower()}.{last_name.lower()}@{domain}")
    print(f"Start Date: {start_date}")
    print(f"Manager: {manager_name}")
    print(f"Jira Projects: {len(jira_projects)}")
    print(f"Slack Channels: {len(slack_channels)}")
    print(f"Team 1:1s: {len(team_leads)}")
    print("="*60 + "\n")
    
    # Ask if user wants to save the input
    save_input = input("Would you like to save this input to a JSON file? (y/n): ").strip().lower()
    if save_input == 'y':
        default_filename = f"{first_name.lower()}_{last_name.lower()}_input.json"
        filename = get_input_with_validation("Filename", default=default_filename)
        with open(filename, 'w') as f:
            json.dump(employee_data, f, indent=2)
        print(f"✅ Input saved to: {filename}\n")
    
    return employee_data


def generate_config_template(output_path: str) -> None:
    """
    Generate a template company configuration file.
    
    Args:
        output_path: Path where template should be saved
    """
    template = {
        "company_name": "Your Company",
        "company_domain": "company.com",
        "email_from_address": "onboarding@company.com",
        "email_groups": [
            "engineering@company.com",
            "all-hands@company.com",
            "team-specific@company.com"
        ],
        "jira_workspace": "company-workspace",
        "jira_default_team": "Engineering",
        "slack_workspace": "company-workspace",
        "slack_channels": [
            "#general",
            "#engineering",
            "#team-specific"
        ],
        "slack_welcome_channel": "#general",
        "notion_base_url": "https://notion.company.com",
        "culture_handbook_url": "https://notion.company.com/culture-handbook",
        "it_contact": "it@company.com",
        "hr_contact": "hr@company.com"
    }
    
    output_file = Path(output_path)
    with open(output_file, 'w') as f:
        json.dump(template, f, indent=2)
    
    print(f"\n✅ Configuration template created: {output_file}")
    print("\nNext steps:")
    print("1. Edit the configuration file with your company details")
    print("2. Set environment variable: export COMPANY_CONFIG_PATH=/path/to/config.json")
    print("3. Set required API keys in environment variables (see README.md)")
    print("4. Run onboarding workflow: onboarding-engine --input employee_data.json\n")


def validate_company_config(config_path: str) -> bool:
    """
    Validate company configuration file structure.
    
    Args:
        config_path: Path to company configuration JSON
    
    Returns:
        True if valid, False otherwise
    """
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        required_fields = [
            'company_name', 'company_domain', 'email_from_address',
            'jira_workspace', 'slack_workspace', 'it_contact', 'hr_contact'
        ]
        
        missing_fields = [field for field in required_fields if field not in config]
        
        if missing_fields:
            print(f"\n❌ Configuration validation failed!")
            print(f"Missing required fields: {', '.join(missing_fields)}\n")
            return False
        
        print(f"\n✅ Configuration validation passed!")
        print(f"Company: {config['company_name']}")
        print(f"Domain: {config['company_domain']}\n")
        return True
    
    except json.JSONDecodeError as e:
        print(f"\n❌ Invalid JSON in configuration file: {e}\n")
        return False
    except FileNotFoundError:
        print(f"\n❌ Configuration file not found: {config_path}\n")
        return False
    except Exception as e:
        print(f"\n❌ Error validating configuration: {e}\n")
        return False


def main():
    """Main CLI entry point with enhanced argument handling."""
    
    # Setup argument parser
    parser = argparse.ArgumentParser(
        prog="onboarding-engine",
        description="Generic Automated Employee Onboarding Workflow Orchestrator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate configuration template
  onboarding-engine --init-config company_config.json
  
  # Run onboarding workflow
  onboarding-engine --input employee_data.json
  
  # Use custom configuration
  onboarding-engine -i employee_data.json --config company_config.json
  
  # Verbose mode with custom output
  onboarding-engine -i data.json -o report.json --verbose

Environment Variables:
  Required: GSUITE_API_KEY, GSUITE_SERVICE_ACCOUNT, JIRA_API_TOKEN,
            JIRA_ADMIN_EMAIL, GOOGLE_CALENDAR_API_KEY, GMAIL_API_KEY, SLACK_API_TOKEN
  Optional: COMPANY_CONFIG_PATH, LOG_LEVEL, LOG_FILE, RETRY_ATTEMPTS

For more information, visit: https://github.com/onboarding-engine
        """
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    parser.add_argument(
        '--init-config',
        dest='init_config',
        type=str,
        metavar='FILE',
        help='Generate a template company configuration file and exit'
    )
    
    parser.add_argument(
        '--input', '-i',
        dest='input_file',
        type=str,
        help='Path to JSON file containing employee onboarding data'
    )
    
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Launch interactive wizard to collect employee data via terminal prompts'
    )
    
    parser.add_argument(
        '--config', '-c',
        dest='config_file',
        type=str,
        help='Path to company configuration JSON file (overrides COMPANY_CONFIG_PATH env var)'
    )
    
    parser.add_argument(
        '--output', '-o',
        dest='output_file',
        type=str,
        default='onboarding_report.json',
        help='Path for output report JSON file (default: onboarding_report.json)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose DEBUG logging to console'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Validate configuration and input without executing workflow'
    )
    
    parser.add_argument(
        '--validate-config',
        dest='validate_config',
        type=str,
        metavar='FILE',
        help='Validate company configuration file and exit'
    )
    
    args = parser.parse_args()
    
    # Handle --init-config
    if args.init_config:
        generate_config_template(args.init_config)
        sys.exit(0)
    
    # Handle --validate-config
    if args.validate_config:
        valid = validate_company_config(args.validate_config)
        sys.exit(0 if valid else 1)
    
    # Handle interactive mode or require input file
    if args.interactive:
        # Launch interactive wizard
        employee_data = interactive_wizard()
    elif not args.input_file:
        parser.error("Either --input or --interactive is required for workflow execution (or use --init-config to generate template)")
    else:
        employee_data = None
    
    try:
        # Load configuration from environment
        print("\n" + "="*60)
        print("ONBOARDING ENGINE - WORKFLOW ORCHESTRATOR")
        print(f"Version {__version__}")
        print("="*60 + "\n")
        
        if args.dry_run:
            print("🔍 DRY RUN MODE - Validation only\n")
        
        print("Loading configuration from environment...")
        
        # Use --config argument if provided, otherwise use environment variable
        config_path = args.config_file
        config = OnboardingConfig.from_environment(company_config_path=config_path)
        
        # Override log level if verbose flag is set
        if args.verbose:
            config.log_level = "DEBUG"
        
        # Setup logging with configuration
        setup_logging(config)
        
        logger.info("Configuration loaded successfully")
        logger.debug(f"Masked configuration: {config.mask_sensitive_data()}")
        
        # Load employee data from input file or interactive mode
        if employee_data:
            # Interactive mode - convert to orchestrator format
            logger.info("Using employee data from interactive wizard")
            new_hire_data = load_employee_data_from_dict(employee_data)
        else:
            # File-based mode
            new_hire_data = load_employee_data(args.input_file)
        
        logger.info(f"Successfully loaded data for: {new_hire_data['display_name']}")
        
        if args.dry_run:
            print("\n✅ DRY RUN SUCCESSFUL")
            print(f"   - Configuration: Valid")
            print(f"   - Company: {config.company.company_name}")
            print(f"   - Input file: {args.input_file} (Valid)")
            print(f"   - New hire: {new_hire_data['display_name']} ({new_hire_data['role']})")
            print(f"   - Start date: {new_hire_data['start_date']}")
            print("\nWorkflow NOT executed (dry-run mode).\n")
            sys.exit(0)
        
        # Execute onboarding workflow
        orchestrator = OnboardingOrchestrator(config)
        report = orchestrator.execute_onboarding(new_hire_data)
        
        # Determine output path
        output_path = Path(args.output_file)
        if not output_path.is_absolute():
            output_path = Path.cwd() / output_path
        
        # Save report to file
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"ONBOARDING WORKFLOW COMPLETED")
        logger.info(f"Status: {report['onboarding_status']}")
        logger.info(f"Total Time: {report['workflow_execution']['total_time_seconds']}s")
        logger.info(f"Report saved to: {output_path}")
        logger.info(f"{'='*60}\n")
        
        # Print summary
        print("\n" + "="*60)
        print("ONBOARDING SUMMARY")
        print("="*60)
        print(f"New Hire: {report['new_hire']}")
        print(f"Email: {report['email']}")
        print(f"Overall Status: {report['onboarding_status']}")
        print(f"\nPhase Results:")
        for phase_key, phase_data in report['phases'].items():
            status = phase_data.get('status', 'UNKNOWN')
            emoji = "✅" if status == "SUCCESS" else "⚠️" if status == "PARTIAL" else "❌"
            print(f"  {emoji} {phase_data.get('phase', phase_key)}: {status}")
        
        if report['errors']:
            print(f"\n⚠️  Errors Encountered: {len(report['errors'])}")
            for error in report['errors']:
                print(f"  - [{error['phase']}] {error['error']}")
        
        print(f"\n📊 Report: {output_path}")
        print("="*60 + "\n")
        
        # Exit with appropriate code
        if report['onboarding_status'] == 'COMPLETE':
            sys.exit(0)
        elif report['onboarding_status'] == 'PARTIAL':
            sys.exit(1)
        else:
            sys.exit(2)
    
    except EnvironmentError as e:
        print(f"\n{e}")
        sys.exit(3)
    except FileNotFoundError as e:
        logger.error(f"ERROR: {e}")
        sys.exit(4)
    except json.JSONDecodeError as e:
        logger.error(f"ERROR: Invalid JSON in input file: {e}")
        sys.exit(5)
    except KeyError as e:
        logger.error(f"ERROR: Missing required field in input file: {e}")
        sys.exit(6)
    except Exception as e:
        logger.error(f"ERROR: Unexpected error: {e}", exc_info=True)
        sys.exit(99)


if __name__ == "__main__":
    main()

# Onboarding Engine – Generic Employee Onboarding Orchestrator

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/onboarding-engine/onboarding-engine)
[![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A production-ready, **configuration-driven** automated employee onboarding workflow system that orchestrates multi-phase provisioning across G Suite, Jira, Google Calendar, Gmail, and Slack with parallel execution, dependency management, and comprehensive error handling.

**🎯 Designed to be company-agnostic**: Configure once, use anywhere.

---

## 🌟 Key Features

✅ **Configuration-Driven**: No hardcoded company names or domains – customize via JSON config  
✅ **Production-Ready**: Full package structure with CLI, tests, and comprehensive logging  
✅ **Parallel Execution**: Phases 1 & 2 run concurrently with thread-safe state management  
✅ **Dependency Management**: Automatic phase orchestration based on completion signals  
✅ **Error Resilience**: Single phase failures don't halt the entire workflow  
✅ **Multi-Service Integration**: G Suite, Jira, Calendar, Gmail, and Slack  
✅ **Secure by Default**: Environment-based API keys with sensitive data masking  
✅ **Professional CLI**: Template generation, validation, dry-run support  
✅ **Audit Trail**: Complete logging with timestamps and structured error reporting  

---

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- API credentials for: G Suite Admin, Jira, Google Calendar, Gmail, Slack

### Install from Source

```bash
# Clone or navigate to the repository
cd /path/to/onboarding-engine

# Install in development mode
pip install -e .

# Verify installation
onboarding-engine --version
```

### Install as Package

```bash
pip install .

# Verify
onboarding-engine --version
# Output: onboarding-engine 1.0.0
```

---

## 🚀 Quick Start Guide

### Two Ways to Run Onboarding

#### Option 1: Interactive Mode (Recommended for First-Time Users)

Launch the interactive wizard to enter employee details via terminal prompts:

```bash
onboarding-engine --interactive
```

The wizard will guide you through all required fields:
- Employee information (name, email, role, start date)
- Email groups
- Jira configuration (workspace, projects, roles)
- Slack configuration (channels, workspace)
- Calendar scheduling (team leads, meeting times)
- Contact information (manager, IT, HR)

**Benefits:**
- ✅ No JSON file needed
- ✅ Step-by-step validation
- ✅ Optional: Save input for future use
- ✅ Immediate execution after data entry

#### Option 2: File-Based Mode (Recommended for Automation)

Use a JSON file for employee data (ideal for batch processing or integration):

```bash
onboarding-engine --input employee_data.json
```

### Step 1: Generate Configuration Template

```bash
onboarding-engine --init-config company_config.json
```

This creates a template configuration file with all customizable parameters:

```json
{
  "company_name": "Your Company",
  "company_domain": "company.com",
  "email_from_address": "onboarding@company.com",
  "email_groups": [
    "engineering@company.com",
    "all-hands@company.com"
  ],
  "jira_workspace": "company-workspace",
  "jira_default_team": "Engineering",
  "slack_workspace": "company-workspace",
  "slack_channels": ["#general", "#engineering"],
  "slack_welcome_channel": "#general",
  "notion_base_url": "https://notion.company.com",
  "culture_handbook_url": "https://notion.company.com/culture",
  "it_contact": "it@company.com",
  "hr_contact": "hr@company.com"
}
```

### Step 2: Customize Configuration

Edit `company_config.json` with your organization's details:

```json
{
  "company_name": "Acme Corp",
  "company_domain": "acmecorp.com",
  "email_from_address": "onboarding@acmecorp.com",
  "email_groups": [
    "engineering@acmecorp.com",
    "all-staff@acmecorp.com"
  ],
  "jira_workspace": "acme-workspace",
  ...
}
```

### Step 3: Validate Configuration

```bash
onboarding-engine --validate-config company_config.json
```

### Step 4: Set Up Environment Variables

Create a `.env` file with your API credentials:

```bash
# Required API Keys
export GSUITE_API_KEY="your-gsuite-admin-api-key"
export GSUITE_SERVICE_ACCOUNT="service-account@project.iam.gserviceaccount.com"
export JIRA_API_TOKEN="your-jira-api-token"
export JIRA_ADMIN_EMAIL="admin@yourcompany.com"
export GOOGLE_CALENDAR_API_KEY="your-google-calendar-api-key"
export GMAIL_API_KEY="your-gmail-api-key"
export SLACK_API_TOKEN="xoxb-your-slack-bot-token"

# Optional: Point to your company config
export COMPANY_CONFIG_PATH="/path/to/company_config.json"

# Optional Configuration
export LOG_LEVEL="INFO"
export LOG_FILE="onboarding.log"
export RETRY_ATTEMPTS="2"
```

Load the environment:

```bash
source .env
```

### Step 5: Prepare Employee Data

Create an `employee_data.json` file:

```json
{
  "employee": {
    "first_name": "Jane",
    "last_name": "Doe",
    "display_name": "Jane Doe",
    "personal_email": "jane.doe@personal.com",
    "role": "Senior Software Engineer",
    "start_date": "2025-04-01",
    "org_unit": "/Engineering",
    "domain": "acmecorp.com"
  },
  "email_groups": [
    "engineering@acmecorp.com",
    "all-staff@acmecorp.com"
  ],
  "jira": {
    "workspace": "acme-workspace",
    "role": "Developer",
    "team": "Engineering",
    "projects": {
      "ENG-CORE": "Developer",
      "INFRA": "Developer",
      "DOCS": "Viewer"
    }
  },
  "slack": {
    "workspace": "acme-workspace",
    "channels": ["#general", "#engineering"],
    "welcome_channel": "#general"
  },
  "calendar": {
    "team_leads": ["Alice Smith", "Bob Johnson"],
    "team_leads_mapping": {
      "Alice Smith": "alice.smith@acmecorp.com",
      "Bob Johnson": "bob.johnson@acmecorp.com"
    },
    "window_start": "2025-04-01T00:00:00",
    "window_end": "2025-04-05T23:59:59",
    "preferred_times": [10, 14, 15]
  },
  "contacts": {
    "manager_name": "Alice Smith",
    "it_contact": "it@acmecorp.com",
    "hr_contact": "hr@acmecorp.com"
  }
}
```

### Step 6: Run Onboarding Workflow

```bash
# Basic execution
onboarding-engine --input employee_data.json

# With custom config file
onboarding-engine -i employee_data.json --config company_config.json

# Dry run (validate without executing)
onboarding-engine -i employee_data.json --dry-run

# Verbose mode
onboarding-engine -i employee_data.json --verbose
```

---

## 📖 Configuration Schema

### Company Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `company_name` | string | Yes | Your company name (e.g., "Acme Corp") |
| `company_domain` | string | Yes | Email domain (e.g., "acmecorp.com") |
| `email_from_address` | string | Yes | Sender address for onboarding emails |
| `email_groups` | array | No | Default email groups for new hires |
| `jira_workspace` | string | Yes | Jira workspace name |
| `jira_default_team` | string | Yes | Default Jira team name |
| `slack_workspace` | string | Yes | Slack workspace name |
| `slack_channels` | array | No | Default Slack channels |
| `slack_welcome_channel` | string | Yes | Channel for welcome messages |
| `notion_base_url` | string | Yes | Base URL for internal documentation |
| `culture_handbook_url` | string | Yes | Link to culture/values handbook |
| `it_contact` | string | Yes | IT support email |
| `hr_contact` | string | Yes | HR contact email |

### Employee Data Schema

```json
{
  "employee": {
    "first_name": "string",
    "last_name": "string",
    "display_name": "string",
    "personal_email": "email",
    "role": "string",
    "start_date": "YYYY-MM-DD",
    "org_unit": "/Department",
    "domain": "company.com"
  },
  "email_groups": ["group@company.com"],
  "jira": {
    "workspace": "workspace-name",
    "role": "Developer|Viewer|Admin",
    "team": "Team Name",
    "projects": {
      "PROJECT-KEY": "Developer|Viewer|Admin"
    }
  },
  "slack": {
    "workspace": "workspace-name",
    "channels": ["#channel1", "#channel2"],
    "welcome_channel": "#general"
  },
  "calendar": {
    "team_leads": ["Name 1", "Name 2"],
    "team_leads_mapping": {
      "Name 1": "name1@company.com",
      "Name 2": "name2@company.com"
    },
    "window_start": "YYYY-MM-DDTHH:MM:SS",
    "window_end": "YYYY-MM-DDTHH:MM:SS",
    "preferred_times": [10, 14, 15]
  },
  "contacts": {
    "manager_name": "Manager Name",
    "it_contact": "it@company.com",
    "hr_contact": "hr@company.com"
  }
}
```

---

## 🔧 Command-Line Interface

### Available Commands

```bash
# Generate configuration template
onboarding-engine --init-config <filename>

# Validate configuration file
onboarding-engine --validate-config <filename>

# Run onboarding workflow
onboarding-engine --input <employee_file> [OPTIONS]

# Show version
onboarding-engine --version

# Show help
onboarding-engine --help
```

### Options

| Option | Description |
|--------|-------------|
| `-i, --input FILE` | Employee data JSON file (required) |
| `-c, --config FILE` | Company config file (overrides COMPANY_CONFIG_PATH) |
| `-o, --output FILE` | Output report path (default: onboarding_report.json) |
| `--verbose` | Enable DEBUG-level console logging |
| `--dry-run` | Validate without executing workflow |
| `--init-config FILE` | Generate config template and exit |
| `--validate-config FILE` | Validate config file and exit |
| `-v, --version` | Show version and exit |

### Exit Codes

| Code | Status | Description |
|------|--------|-------------|
| 0 | SUCCESS | All phases completed successfully |
| 1 | PARTIAL | Some phases succeeded |
| 2 | FAILED | All phases failed |
| 3 | CONFIG_ERROR | Missing environment variables |
| 4 | FILE_NOT_FOUND | Input file not found |
| 5 | JSON_ERROR | Invalid JSON format |
| 6 | VALIDATION_ERROR | Missing required fields |
| 99 | UNEXPECTED_ERROR | Unexpected system error |

---

## 🔄 Workflow Architecture

The onboarding workflow executes in 5 phases with automatic dependency management:

```
Phase 1 (Identity Setup)     Phase 2 (Jira Permissions)
        ↓                            ↓
        └──────────┬─────────────────┘
                   ↓
        Phase 2.5 (Slack)    Phase 3 (Calendar)
                   ↓                  ↓
                   └────────┬─────────┘
                            ↓
                    Phase 4 (Welcome Email)
```

### Phase Details

**Phase 1 — Identity Setup (G Suite)**
- Create user account with secure temporary password
- Set "must change password" flag
- Add user to email groups

**Phase 2 — Jira Permissions** (runs in parallel with Phase 1)
- Create Jira user account
- Assign to projects with specified roles
- Add to team groups

**Phase 2.5 — Slack Provisioning** (depends on Phase 1)
- Create Slack user account
- Add to channels
- Post welcome message

**Phase 3 — Calendar Scheduling** (depends on Phase 1)
- Find available slots with team leads
- Schedule 1:1 meetings
- Generate Google Meet links

**Phase 4 — Welcome Email** (depends on Phase 1 & 3)
- Generate personalized reading list
- Compose comprehensive email with credentials, schedule, contacts
- Send to corporate and personal email

---

## 📊 Output Report

The workflow generates a JSON report with complete execution details:

```json
{
  "onboarding_status": "COMPLETE",
  "new_hire": "Jane Doe",
  "email": "jane.doe@acmecorp.com",
  "start_date": "2025-04-01",
  "workflow_execution": {
    "start_time": "2025-03-15T10:00:00Z",
    "end_time": "2025-03-15T10:02:15Z",
    "total_time_seconds": 135.42
  },
  "phases": {
    "phase1_identity": {
      "status": "SUCCESS",
      "email": "jane.doe@acmecorp.com",
      "temp_password": "SecurePass123!@#",
      "groups": ["engineering@acmecorp.com"]
    },
    "phase2_jira": { "status": "SUCCESS", ... },
    "phase2_5_slack": { "status": "SUCCESS", ... },
    "phase3_calendar": { "status": "SUCCESS", ... },
    "phase4_email": { "status": "SUCCESS", ... }
  },
  "errors": [],
  "audit_log": [...]
}
```

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=onboarding_engine --cov-report=term-missing

# Run specific test file
pytest tests/test_config.py -v
```

### Test Structure

- `test_config.py`: Configuration loading and validation
- `test_services.py`: Service mocking and API simulation
- `test_orchestrator.py`: Workflow orchestration and threading

---

## 🔐 Security Best Practices

✅ **Never commit API keys** – Use `.env` files excluded by `.gitignore`  
✅ **Rotate credentials regularly** – Especially after team changes  
✅ **Use service accounts** with minimal required permissions  
✅ **Secure log files** – They contain temporary passwords  
✅ **Review audit logs** for suspicious activity  
✅ **Validate input data** before processing  
✅ **Transmit passwords securely** – Encrypted channels only  

---

## 🐛 Troubleshooting

### Configuration Errors

**Problem**: Missing environment variables

```
❌ CONFIGURATION ERROR: Missing required environment variables
  - JIRA_API_TOKEN: Jira API token
```

**Solution**:
1. Verify `.env` file contains all required variables
2. Load environment: `source .env`
3. Verify: `echo $JIRA_API_TOKEN`

### Company Config Not Loading

**Problem**: Using default values instead of custom config

**Solution**:
```bash
# Option 1: Set environment variable
export COMPANY_CONFIG_PATH=/path/to/company_config.json

# Option 2: Use CLI argument
onboarding-engine -i employee.json --config company_config.json
```

### Phase Dependencies

**Problem**: Phase 3 or 4 shows "SKIPPED" status

**Solution**: Check Phase 1 status first. If Phase 1 fails, dependent phases are automatically skipped. Fix Phase 1 errors and retry.

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass: `pytest tests/ -v`
5. Format code: `black onboarding_engine/ tests/`
6. Submit a pull request

---

## 📄 License

MIT License - See LICENSE file for details.

---

## 📞 Support

- **Documentation**: [GitHub Repository](https://github.com/onboarding-engine/onboarding-engine)
- **Issues**: [Issue Tracker](https://github.com/onboarding-engine/onboarding-engine/issues)
- **Email**: support@onboarding-engine.dev

---

## 🎉 Example: Running for "Acme Corp"

```bash
# 1. Generate config template
onboarding-engine --init-config acme_config.json

# 2. Edit acme_config.json (set company_name to "Acme Corp", etc.)

# 3. Validate configuration
onboarding-engine --validate-config acme_config.json
# Output: ✅ Configuration validation passed!
#         Company: Acme Corp
#         Domain: acmecorp.com

# 4. Set environment variables
source .env
export COMPANY_CONFIG_PATH=acme_config.json

# 5. Run onboarding for Jane Doe
onboarding-engine --input jane_doe.json

# Output:
# ONBOARDING SUMMARY
# ==================
# New Hire: Jane Doe
# Email: jane.doe@acmecorp.com
# Overall Status: COMPLETE
```

---

**Built with ❤️ by the Onboarding Engine community**

**Last Updated**: 2025-03-15  
**Version**: 1.0.0

---

## 🖥️ Interactive Mode Usage

### Starting Interactive Mode

```bash
# Launch interactive wizard
onboarding-engine --interactive

# With dry-run (validate without executing)
onboarding-engine --interactive --dry-run

# With custom output location
onboarding-engine --interactive --output /path/to/report.json
```

### Interactive Wizard Flow

The wizard prompts for all required information in logical sections:

**1. Employee Information**
- First Name, Last Name, Display Name
- Personal Email (for welcome packet)
- Role/Job Title
- Start Date (YYYY-MM-DD format)
- Organization Unit (e.g., /Engineering)
- Company Domain (e.g., company.com)

**2. Email Groups**
- Comma-separated list of email groups
- Example: `engineering@company.com, all-hands@company.com`

**3. Jira Configuration**
- Workspace name
- Default role (Developer, Admin, etc.)
- Team assignment
- Project assignments (Project:Role pairs)
  - Example: `ENG-CORE:Developer`
  - Enter one per line, empty line to finish

**4. Slack Configuration**
- Workspace name
- Channels to join (comma-separated with #)
  - Example: `#engineering, #general, #backend-team`
- Welcome message channel

**5. Calendar Configuration**
- Team leads for 1:1 meetings (comma-separated)
- Optional: Email addresses for team leads
- Meeting window start/end (ISO 8601 format)
- Preferred meeting times (hours, e.g., 10,14,15)

**6. Contact Information**
- Manager name
- IT contact email
- HR contact email

### Field Validation

The wizard validates inputs in real-time:
- ✅ Email format validation
- ✅ Date format validation (YYYY-MM-DD)
- ✅ DateTime format validation (YYYY-MM-DDTHH:MM:SS)
- ✅ Required field enforcement
- ❌ Invalid inputs prompt re-entry with clear error messages

### Saving Input Data

At the end of the wizard, you can optionally save the collected data to a JSON file:

```
Would you like to save this input to a JSON file? (y/n): y
Filename [john_doe_input.json]: 
✅ Input saved to: john_doe_input.json
```

This allows you to:
- Reuse the data with `--input` flag later
- Review/edit the data before execution
- Use as template for similar employees

### Example Interactive Session

```bash
$ onboarding-engine --interactive

============================================================
INTERACTIVE ONBOARDING WIZARD
============================================================

📋 EMPLOYEE INFORMATION
------------------------------------------------------------
First Name: Sarah
Last Name: Johnson
Display Name [Sarah Johnson]: 
Personal Email: sarah.j.personal@gmail.com
Role/Job Title [Engineer]: Senior Frontend Engineer
Start Date (YYYY-MM-DD): 2025-04-15
Organization Unit [/Engineering]: 
Company Domain (e.g., company.com): acmecorp.com

📧 EMAIL GROUPS
------------------------------------------------------------
Email Groups (comma-separated): engineering@acmecorp.com, frontend-team@acmecorp.com, all-hands@acmecorp.com

🔧 JIRA CONFIGURATION
------------------------------------------------------------
Jira Workspace [company-workspace]: acme-workspace
Jira Role [Developer]: 
Jira Team [Engineering]: Frontend

Jira Project Assignments
Add Jira projects
Enter Project:Role pairs (one per line, empty line to finish)
Project:Role > FRONTEND:Developer
Project:Role > UI-LIB:Developer
Project:Role > 

💬 SLACK CONFIGURATION
------------------------------------------------------------
Slack Workspace [acme-workspace]: 
Slack Channels (e.g., #engineering, #general) (comma-separated): #engineering, #frontend, #general
Welcome Message Channel [#general]: 

📅 CALENDAR CONFIGURATION
------------------------------------------------------------
Team Leads for 1:1 meetings (comma-separated): Alex Chen, Maria Garcia, Tom Wilson

Optional: Provide email addresses for team leads
(Leave empty to skip - system will use name@domain)
Email for Alex Chen: alex.chen@acmecorp.com
Email for Maria Garcia: 
Email for Tom Wilson: 

Calendar Window Start (YYYY-MM-DDTHH:MM:SS) [2025-04-15T00:00:00]: 
Calendar Window End (YYYY-MM-DDTHH:MM:SS) [2025-04-19T23:59:59]: 
Preferred Meeting Times (hours, e.g., 10,14,15) [10,14,15]: 

👤 CONTACT INFORMATION
------------------------------------------------------------
Manager Name: Alex Chen
IT Contact Email [it@acmecorp.com]: 
HR Contact Email [hr@acmecorp.com]: 

============================================================
SUMMARY
============================================================
Employee: Sarah Johnson (Senior Frontend Engineer)
Email: sarah.johnson@acmecorp.com
Start Date: 2025-04-15
Manager: Alex Chen
Jira Projects: 2
Slack Channels: 3
Team 1:1s: 3
============================================================

Would you like to save this input to a JSON file? (y/n): y
Filename [sarah_johnson_input.json]: 
✅ Input saved to: sarah_johnson_input.json

============================================================
ONBOARDING ENGINE - WORKFLOW ORCHESTRATOR
Version 1.0.0
============================================================

[Workflow executes...]
```

### Benefits of Interactive Mode

✅ **Beginner-Friendly**: No need to understand JSON structure  
✅ **Validation**: Real-time input validation prevents errors  
✅ **Guided Experience**: Clear prompts with examples and defaults  
✅ **Flexible**: Optional save for reuse or immediate execution  
✅ **Error Prevention**: Required fields enforced, format validated  
✅ **Time-Saving**: No context switching between editor and terminal  

### When to Use Each Mode

| Use Case | Recommended Mode |
|----------|------------------|
| First-time setup | 🖥️ Interactive |
| One-off onboarding | 🖥️ Interactive |
| Batch processing | 📄 File-based |
| Automation/CI/CD | 📄 File-based |
| Template creation | 🖥️ Interactive (with save) |
| Quick testing | 🖥️ Interactive + --dry-run |


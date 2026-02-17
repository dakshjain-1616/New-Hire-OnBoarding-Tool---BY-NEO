<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f62fe,100:4589ff&height=160&section=header&text=Onboarding%20Engine&fontSize=42&fontColor=ffffff&fontAlignY=38&desc=Generic%20Employee%20Onboarding%20Orchestrator&descAlignY=58&descSize=16" width="100%"/>

[![Version](https://img.shields.io/badge/version-1.0.0-0f62fe.svg)](https://github.com/dakshjain-1616/New-Hire-OnBoarding-Tool---BY-NEO)
[![Python](https://img.shields.io/badge/python-3.8+-3d7eff.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Built by NEO](https://img.shields.io/badge/built%20by-NEO-0f62fe.svg)](https://heyneo.so/)

</div>
Built autonomously by [**NEO**](https://heyneo.so/) · an autonomous ML agent

A production-ready, **configuration-driven** automated employee onboarding workflow system that orchestrates multi-phase provisioning across G Suite, Jira, Google Calendar, Gmail, and Slack — with parallel execution, dependency management, and comprehensive error handling.


> **Company-agnostic by design**: Configure once, deploy anywhere.

---

## Features

- **Configuration-Driven** — No hardcoded company names or domains; customize via JSON config
- **Parallel Execution** — Phases 1 & 2 run concurrently with thread-safe state management
- **Dependency Management** — Automatic phase orchestration based on completion signals
- **Error Resilience** — Single phase failures don't halt the entire workflow
- **Multi-Service Integration** — G Suite, Jira, Calendar, Gmail, and Slack
- **Secure by Default** — Environment-based API keys with sensitive data masking
- **Professional CLI** — Template generation, validation, and dry-run support
- **Audit Trail** — Complete logging with timestamps and structured error reporting

---

## Installation

**Prerequisites:** Python 3.8+, API credentials for G Suite Admin, Jira, Google Calendar, Gmail, and Slack.
```bash
git clone https://github.com/dakshjain-1616/New-Hire-OnBoarding-Tool---BY-NEO
cd New-Hire-OnBoarding-Tool---BY-NEO
pip install -e .
onboarding-engine --version
```

---

## Quick Start

### Option 1: Interactive Mode *(recommended for first-time users)*
```bash
onboarding-engine --interactive
```

The wizard walks you through employee info, Jira, Slack, Calendar, and contact details step-by-step — no JSON file needed.

### Option 2: File-Based Mode *(recommended for automation)*
```bash
onboarding-engine --input employee_data.json
```

### Setup Steps

**1. Generate config template**
```bash
onboarding-engine --init-config company_config.json
```

**2. Edit `company_config.json`** with your org details:
```json
{
  "company_name": "Acme Corp",
  "company_domain": "acmecorp.com",
  "email_from_address": "onboarding@acmecorp.com",
  "jira_workspace": "acme-workspace",
  "slack_workspace": "acme-workspace",
  "slack_welcome_channel": "#general",
  "it_contact": "it@acmecorp.com",
  "hr_contact": "hr@acmecorp.com"
}
```

**3. Set environment variables** in a `.env` file:
```bash
export GSUITE_API_KEY="your-gsuite-admin-api-key"
export JIRA_API_TOKEN="your-jira-api-token"
export JIRA_ADMIN_EMAIL="admin@yourcompany.com"
export GOOGLE_CALENDAR_API_KEY="your-google-calendar-api-key"
export GMAIL_API_KEY="your-gmail-api-key"
export SLACK_API_TOKEN="xoxb-your-slack-bot-token"
export COMPANY_CONFIG_PATH="/path/to/company_config.json"
```

**4. Prepare employee data** (`employee_data.json`):
```json
{
  "employee": {
    "first_name": "Jane",
    "last_name": "Doe",
    "personal_email": "jane.doe@personal.com",
    "role": "Senior Software Engineer",
    "start_date": "2025-04-01",
    "org_unit": "/Engineering",
    "domain": "acmecorp.com"
  },
  "jira": { "workspace": "acme-workspace", "role": "Developer", "team": "Engineering" },
  "slack": { "workspace": "acme-workspace", "channels": ["#general", "#engineering"] },
  "calendar": { "team_leads": ["Alice Smith"], "preferred_times": [10, 14, 15] },
  "contacts": { "manager_name": "Alice Smith", "it_contact": "it@acmecorp.com" }
}
```

**5. Run the workflow:**
```bash
onboarding-engine --input employee_data.json --config company_config.json

# Dry run (validate without executing)
onboarding-engine --input employee_data.json --dry-run
```

---

## Workflow Architecture

The engine executes in 5 phases with automatic dependency resolution:
```
Phase 1 (G Suite Identity)    Phase 2 (Jira — parallel)
         ↓                              ↓
         └─────────────┬────────────────┘
                       ↓
          Phase 2.5 (Slack)    Phase 3 (Calendar)
                       ↓                ↓
                       └───────┬────────┘
                               ↓
                    Phase 4 (Welcome Email)
```

| Phase | Service | Description |
|-------|---------|-------------|
| 1 | G Suite | Create account, set temp password, add to email groups |
| 2 | Jira | Create user, assign projects & roles *(parallel with Phase 1)* |
| 2.5 | Slack | Provision user, add to channels, post welcome message |
| 3 | Calendar | Schedule 1:1s with team leads, generate Meet links |
| 4 | Gmail | Send personalized welcome email to corporate & personal address |

---

## CLI Reference
```bash
onboarding-engine --init-config <file>      # Generate config template
onboarding-engine --validate-config <file>  # Validate config file
onboarding-engine --input <file> [OPTIONS]  # Run onboarding workflow
onboarding-engine --interactive             # Launch interactive wizard
onboarding-engine --version                 # Show version
```

| Option | Description |
|--------|-------------|
| `-i, --input FILE` | Employee data JSON file |
| `-c, --config FILE` | Company config file |
| `-o, --output FILE` | Output report path |
| `--dry-run` | Validate without executing |
| `--verbose` | Enable debug logging |

**Exit codes:** `0` Success · `1` Partial · `2` Failed · `3` Config error · `4` File not found · `5` JSON error · `6` Validation error

---

## Output Report

The workflow generates a JSON report at completion:
```json
{
  "onboarding_status": "COMPLETE",
  "new_hire": "Jane Doe",
  "email": "jane.doe@acmecorp.com",
  "start_date": "2025-04-01",
  "workflow_execution": {
    "start_time": "2025-03-15T10:00:00Z",
    "total_time_seconds": 135.42
  },
  "phases": {
    "phase1_identity": { "status": "SUCCESS" },
    "phase2_jira": { "status": "SUCCESS" },
    "phase2_5_slack": { "status": "SUCCESS" },
    "phase3_calendar": { "status": "SUCCESS" },
    "phase4_email": { "status": "SUCCESS" }
  }
}
```

---

## Testing
```bash
pytest tests/ -v
pytest tests/ --cov=onboarding_engine --cov-report=term-missing
```

---

## Security

- Never commit API keys — use `.env` excluded via `.gitignore`
- Use service accounts with minimal required permissions
- Secure log files — they may contain temporary passwords
- Rotate credentials regularly, especially after team changes

---

## Troubleshooting

**Missing environment variables**
```bash
source .env && echo $JIRA_API_TOKEN
```

**Custom config not loading**
```bash
onboarding-engine -i employee.json --config company_config.json
# or: export COMPANY_CONFIG_PATH=/path/to/company_config.json
```

**Phase SKIPPED status** — Check Phase 1 first. Dependent phases are automatically skipped if Phase 1 fails.

---

## Contributing

1. Fork the repository
2. Create a feature branch and write tests
3. Run `pytest tests/ -v` and `black onboarding_engine/ tests/`
4. Submit a pull request

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:4589ff,100:0f62fe&height=100&section=footer" width="100%"/>

Built autonomously by [**NEO**](https://heyneo.so/) · an autonomous ML agent

[![NEO](https://img.shields.io/badge/🤖%20Built%20by-NEO-0f62fe?style=for-the-badge)](https://heyneo.so/)

*Issues & support → [GitHub Issue Tracker](https://github.com/dakshjain-1616/New-Hire-OnBoarding-Tool---BY-NEO/issues)*

</div>

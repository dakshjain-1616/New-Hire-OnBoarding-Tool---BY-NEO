"""
Mock service implementations for onboarding workflow automation.
Simulates G Suite, Jira, Google Calendar, Gmail, and Slack APIs.
"""

import secrets
import string
import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import random
import logging

logger = logging.getLogger(__name__)


class IdentityService:
    """Mock G Suite Admin service for user identity management."""
    
    def __init__(self, config):
        """
        Initialize Identity Service with configuration.
        
        Args:
            config: OnboardingConfig instance with API credentials
        """
        self.config = config
        self.users = {}
        self.groups = {}
        logger.debug(f"IdentityService initialized with API key: {config.gsuite_api_key[:8]}...")
    
    def generate_secure_password(self, length: int = 16) -> str:
        """Generate cryptographically secure temporary password."""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        logger.debug(f"Generated secure password of length {length}")
        return password
    
    def create_user(
        self,
        first_name: str,
        last_name: str,
        org_unit: str,
        domain: str
    ) -> Dict:
        """
        Create G Suite user account.
        
        Returns:
            Dict with email, temp_password, must_change_password flag
        """
        email = f"{first_name.lower()}.{last_name.lower()}@{domain}"
        temp_password = self.generate_secure_password()
        
        logger.info(f"Creating G Suite user: {email}")
        logger.debug(f"Using API key: {self.config.gsuite_api_key[:8]}... and service account: {self.config.gsuite_service_account}")
        
        # Simulate API delay
        time.sleep(0.3)
        
        user_data = {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "org_unit": org_unit,
            "temp_password": temp_password,
            "must_change_password": True,
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        self.users[email] = user_data
        logger.info(f"Successfully created G Suite user: {email}")
        return user_data
    
    def add_to_groups(self, email: str, groups: List[str]) -> Dict:
        """
        Add user to email groups.
        
        Returns:
            Dict with group memberships
        """
        logger.info(f"Adding {email} to {len(groups)} groups")
        time.sleep(0.2)
        
        memberships = []
        for group in groups:
            # Initialize group if it doesn't exist
            if group not in self.groups:
                self.groups[group] = []
            
            self.groups[group].append(email)
            memberships.append({
                "group": group,
                "status": "active",
                "added_at": datetime.utcnow().isoformat() + "Z"
            })
            logger.debug(f"Added {email} to group: {group}")
        
        logger.info(f"Successfully added {email} to {len(memberships)} groups")
        return {
            "email": email,
            "groups": memberships
        }


class JiraService:
    """Mock Jira Admin service for user and project management."""
    
    def __init__(self, config):
        """
        Initialize Jira Service with configuration.
        
        Args:
            config: OnboardingConfig instance with API credentials
        """
        self.config = config
        self.users = {}
        self.projects = {}
        self.teams = {}
        logger.debug(f"JiraService initialized with API token: {config.jira_api_token[:8]}... for admin: {config.jira_admin_email}")
    
    def create_user(
        self,
        email: str,
        display_name: str,
        workspace: str,
        default_role: str
    ) -> Dict:
        """
        Create Jira user account.
        
        Returns:
            Dict with user creation confirmation
        """
        logger.info(f"Creating Jira user: {email} in workspace {workspace}")
        logger.debug(f"Using API token: {self.config.jira_api_token[:8]}...")
        time.sleep(0.3)
        
        user_data = {
            "email": email,
            "display_name": display_name,
            "workspace": workspace,
            "default_role": default_role,
            "account_id": f"jira-{secrets.token_hex(8)}",
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        self.users[email] = user_data
        logger.info(f"Successfully created Jira user: {email} (ID: {user_data['account_id']})")
        return user_data
    
    def assign_to_projects(
        self,
        email: str,
        project_roles: Dict[str, str]
    ) -> Dict:
        """
        Assign user to Jira projects with specific roles.
        
        Args:
            project_roles: Dict mapping project keys to roles
                          e.g., {"ENG-CORE": "Developer", "ML-OPS": "Viewer"}
        
        Returns:
            Dict with project assignments
        """
        logger.info(f"Assigning {email} to {len(project_roles)} projects")
        time.sleep(0.2)
        
        assignments = []
        for project_key, role in project_roles.items():
            # Initialize project if it doesn't exist
            if project_key not in self.projects:
                self.projects[project_key] = {"members": []}
            
            self.projects[project_key]["members"].append({
                "email": email,
                "role": role
            })
            assignments.append({
                "project": project_key,
                "role": role,
                "assigned_at": datetime.utcnow().isoformat() + "Z"
            })
            logger.debug(f"Assigned {email} to project {project_key} as {role}")
        
        logger.info(f"Successfully assigned {email} to {len(assignments)} projects")
        return {
            "email": email,
            "project_assignments": assignments
        }
    
    def add_to_team(self, email: str, team_name: str) -> Dict:
        """Add user to Jira team group."""
        logger.info(f"Adding {email} to team: {team_name}")
        time.sleep(0.1)
        
        # Initialize team if it doesn't exist
        if team_name not in self.teams:
            self.teams[team_name] = []
        
        self.teams[team_name].append(email)
        
        logger.info(f"Successfully added {email} to team {team_name}")
        return {
            "email": email,
            "team": team_name,
            "added_at": datetime.utcnow().isoformat() + "Z"
        }


class CalendarService:
    """Mock Google Calendar service for meeting scheduling."""
    
    def __init__(self, config):
        """
        Initialize Calendar Service with configuration.
        
        Args:
            config: OnboardingConfig instance with API credentials
        """
        self.config = config
        self.events = []
        self.team_leads = {}
        # Simulate existing calendar commitments
        self.blocked_slots = self._generate_random_blocks()
        logger.debug(f"CalendarService initialized with API key: {config.google_calendar_api_key[:8]}...")
    
    def set_team_leads(self, team_leads: Dict[str, str]):
        """Set team leads mapping (name -> email)."""
        self.team_leads = team_leads
        logger.debug(f"Team leads configured: {list(team_leads.keys())}")
    
    def _generate_random_blocks(self) -> List[Tuple[datetime, datetime]]:
        """Generate random blocked time slots for realism."""
        blocks = []
        base_date = datetime(2025, 3, 3, 9, 0)
        
        for day_offset in range(5):
            # Random 2-3 blocks per day
            for _ in range(random.randint(2, 3)):
                hour = random.choice([9, 11, 13, 16])
                start = base_date + timedelta(days=day_offset, hours=hour)
                end = start + timedelta(minutes=30)
                blocks.append((start, end))
        
        logger.debug(f"Generated {len(blocks)} random blocked calendar slots")
        return blocks
    
    def _is_slot_available(self, start_time: datetime) -> bool:
        """Check if time slot conflicts with existing events."""
        end_time = start_time + timedelta(minutes=30)
        
        for blocked_start, blocked_end in self.blocked_slots:
            if (start_time < blocked_end and end_time > blocked_start):
                return False
        
        return True
    
    def find_available_slot(
        self,
        lead_name: str,
        calendar_window_start: datetime,
        calendar_window_end: datetime,
        preferred_times: List[int],
        slot_duration: int = 30
    ) -> Optional[datetime]:
        """
        Find first available mutual calendar slot.
        
        Args:
            lead_name: Team lead name
            calendar_window_start: Search start date
            calendar_window_end: Search end date
            preferred_times: List of preferred hours (e.g., [10, 14, 15])
            slot_duration: Meeting duration in minutes
        
        Returns:
            datetime object for available slot or None
        """
        logger.debug(f"Searching for available slot for {lead_name}")
        current_date = calendar_window_start
        
        while current_date <= calendar_window_end:
            # Skip weekends
            if current_date.weekday() >= 5:
                current_date += timedelta(days=1)
                continue
            
            for hour in preferred_times:
                slot_time = current_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                
                if slot_time > calendar_window_end:
                    break
                
                if self._is_slot_available(slot_time):
                    logger.debug(f"Found available slot for {lead_name}: {slot_time}")
                    return slot_time
            
            current_date += timedelta(days=1)
        
        logger.warning(f"No available slot found for {lead_name} in window")
        return None
    
    def create_meeting(
        self,
        title: str,
        attendees: List[str],
        start_time: datetime,
        duration_minutes: int,
        description: str
    ) -> Dict:
        """
        Create calendar event with Google Meet link.
        
        Returns:
            Dict with event details and Meet link
        """
        logger.info(f"Creating meeting: {title}")
        logger.debug(f"Using Calendar API key: {self.config.google_calendar_api_key[:8]}...")
        time.sleep(0.2)
        
        event_id = f"event-{secrets.token_hex(8)}"
        meet_link = f"https://meet.google.com/{secrets.token_urlsafe(9)}"
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        event_data = {
            "event_id": event_id,
            "title": title,
            "start_time": start_time.isoformat() + "Z",
            "end_time": end_time.isoformat() + "Z",
            "attendees": attendees,
            "description": description,
            "meet_link": meet_link,
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        self.events.append(event_data)
        
        # Block this slot for future searches
        self.blocked_slots.append((start_time, end_time))
        
        logger.info(f"Successfully created meeting: {title} at {start_time}")
        return event_data
    
    def schedule_team_meetings(
        self,
        new_hire_email: str,
        new_hire_name: str,
        team_leads: List[str],
        calendar_window_start: datetime,
        calendar_window_end: datetime,
        preferred_times: List[int]
    ) -> List[Dict]:
        """
        Schedule 1:1 meetings with all team leads.
        
        Returns:
            List of scheduled meeting details
        """
        logger.info(f"Scheduling {len(team_leads)} team meetings for {new_hire_name}")
        scheduled_meetings = []
        extended_window = False
        
        for lead_name in team_leads:
            lead_email = self.team_leads.get(lead_name)
            if not lead_email:
                logger.warning(f"Unknown team lead: {lead_name}")
                continue
            
            # Try to find slot in primary window
            slot = self.find_available_slot(
                lead_name,
                calendar_window_start,
                calendar_window_end,
                preferred_times
            )
            
            # Fallback: Extend window by 3 business days
            if not slot:
                logger.warning(f"No slot in primary window for {lead_name}, extending search")
                extended_end = calendar_window_end + timedelta(days=5)  # 3 business days buffer
                slot = self.find_available_slot(
                    lead_name,
                    calendar_window_end + timedelta(days=1),
                    extended_end,
                    preferred_times
                )
                extended_window = True
            
            if slot:
                meeting = self.create_meeting(
                    title=f"Welcome 1:1 — {new_hire_name} x {lead_name}",
                    attendees=[new_hire_email, lead_email],
                    start_time=slot,
                    duration_minutes=30,
                    description=f"Intro call for {new_hire_name}'s first week. No prep needed — just a friendly chat!"
                )
                
                scheduled_meetings.append({
                    "lead_name": lead_name,
                    "lead_email": lead_email,
                    "start_time": meeting["start_time"],
                    "meet_link": meeting["meet_link"],
                    "extended_window": extended_window
                })
        
        logger.info(f"Successfully scheduled {len(scheduled_meetings)} meetings")
        return scheduled_meetings


class EmailService:
    """Mock Gmail service for sending emails."""
    
    def __init__(self, config):
        """
        Initialize Email Service with configuration.
        
        Args:
            config: OnboardingConfig instance with API credentials
        """
        self.config = config
        self.sent_emails = []
        logger.debug(f"EmailService initialized with API key: {config.gmail_api_key[:8]}...")
    
    def generate_reading_list(self, role: str, company_config) -> List[Dict[str, str]]:
        """
        Generate personalized first-week reading list.
        
        Args:
            role: Job role/title
            company_config: CompanyConfig instance for customization
        
        Returns:
            List of dicts with title, url, description
        """
        logger.info(f"Generating reading list for role: {role}")
        
        notion_base = company_config.notion_base_url
        
        reading_list = [
            # Internal documentation
            {
                "title": "Engineering Onboarding Guide",
                "url": f"{notion_base}/engineering-onboarding",
                "description": "Complete engineering onboarding checklist and first-week expectations"
            },
            {
                "title": f"{company_config.company_name} Architecture Overview",
                "url": f"{notion_base}/system-architecture",
                "description": "High-level system design, microservices map, and data flow diagrams"
            },
            {
                "title": "Backend Services Documentation",
                "url": f"{notion_base}/backend-services",
                "description": "API specs, deployment procedures, and service dependencies"
            },
            {
                "title": "Development Workflow & Best Practices",
                "url": f"{notion_base}/dev-workflow",
                "description": "Git workflow, code review process, testing standards, and CI/CD pipeline"
            },
            {
                "title": "On-Call Procedures & Incident Response",
                "url": f"{notion_base}/oncall-runbook",
                "description": "Escalation protocols, monitoring dashboards, and common incident playbooks"
            },
            
            # Technical reads
            {
                "title": "Designing Data-Intensive Applications",
                "url": "https://dataintensive.net",
                "description": "Essential read on distributed systems, consistency, and scalability patterns"
            },
            {
                "title": "The Twelve-Factor App Methodology",
                "url": "https://12factor.net",
                "description": "Best practices for building modern, scalable backend services"
            },
            {
                "title": "MLOps: Continuous Delivery for ML",
                "url": "https://ml-ops.org/content/mlops-principles",
                "description": "Overview of ML system deployment, monitoring, and lifecycle management"
            },
            
            # Culture
            {
                "title": f"{company_config.company_name} Values & Culture Handbook",
                "url": company_config.culture_handbook_url,
                "description": "Our mission, core values, and how we work together as a team"
            }
        ]
        
        logger.info(f"Generated reading list with {len(reading_list)} items")
        return reading_list
    
    def compose_welcome_email(
        self,
        new_hire_name: str,
        role: str,
        start_date: str,
        corporate_email: str,
        temp_password: str,
        jira_workspace: str,
        meetings_schedule: List[Dict],
        reading_list: List[Dict],
        manager_name: str,
        it_contact: str,
        hr_contact: str,
        company_config
    ) -> str:
        """
        Compose comprehensive welcome email with all required sections.
        
        Args:
            company_config: CompanyConfig instance for branding
        
        Returns:
            HTML-formatted email body
        """
        logger.info(f"Composing welcome email for {new_hire_name}")
        
        company_name = company_config.company_name
        
        # Build meetings schedule table
        meetings_table_rows = ""
        for meeting in meetings_schedule:
            # Extract lead role from name (simplified - can be customized per company)
            lead_name = meeting["lead_name"]
            # Default role extraction
            lead_role = "Team Lead"
            
            meetings_table_rows += f"""
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd;">{lead_name}</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{lead_role}</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{meeting["start_time"]}</td>
                <td style="padding: 8px; border: 1px solid #ddd;"><a href="{meeting["meet_link"]}">Join Meeting</a></td>
            </tr>
            """
        
        # Build reading list
        reading_list_items = ""
        for idx, item in enumerate(reading_list, 1):
            reading_list_items += f"""
            <li style="margin-bottom: 10px;">
                <strong><a href="{item['url']}">{item['title']}</a></strong><br>
                <span style="color: #555;">{item['description']}</span>
            </li>
            """
        
        email_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 700px; margin: 0 auto; padding: 20px; }}
                h2 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th {{ background-color: #3498db; color: white; padding: 10px; text-align: left; }}
                .credentials {{ background-color: #f8f9fa; padding: 15px; border-left: 4px solid #3498db; margin: 15px 0; }}
                .contact-info {{ background-color: #e8f4f8; padding: 15px; border-radius: 5px; margin: 15px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1 style="color: #3498db;">Welcome to {company_name}, {new_hire_name}! 🎉</h1>
                
                <p>We're thrilled to have you joining our team as a <strong>{role}</strong> starting on <strong>{start_date}</strong>!</p>
                
                <p>Your onboarding has been completed, and you're all set to hit the ground running. Below you'll find everything you need to get started.</p>
                
                <h2>🔐 Login Credentials</h2>
                <div class="credentials">
                    <p><strong>Corporate Email:</strong> {corporate_email}</p>
                    <p><strong>Temporary Password:</strong> <code style="background: #fff; padding: 3px 6px; border: 1px solid #ddd;">{temp_password}</code></p>
                    <p><em>⚠️ You will be required to change this password on your first login.</em></p>
                    <br>
                    <p><strong>Jira Workspace:</strong> <a href="https://{jira_workspace}.atlassian.net">{jira_workspace}.atlassian.net</a></p>
                    <p><em>Use your corporate email credentials to log in to Jira.</em></p>
                </div>
                
                <h2>📅 Your First Week 1:1 Schedule</h2>
                <p>We've scheduled introductory meetings with your team leads. Looking forward to you meeting everyone!</p>
                <table style="border: 1px solid #ddd;">
                    <thead>
                        <tr style="background-color: #3498db; color: white;">
                            <th style="padding: 10px; border: 1px solid #ddd;">Lead Name</th>
                            <th style="padding: 10px; border: 1px solid #ddd;">Role</th>
                            <th style="padding: 10px; border: 1px solid #ddd;">Date/Time (UTC)</th>
                            <th style="padding: 10px; border: 1px solid #ddd;">Meet Link</th>
                        </tr>
                    </thead>
                    <tbody>
                        {meetings_table_rows}
                    </tbody>
                </table>
                
                <h2>📚 First Week Reading List</h2>
                <p>Take your time going through these materials during your first week. They'll help you understand our systems, processes, and culture.</p>
                <ol style="line-height: 1.8;">
                    {reading_list_items}
                </ol>
                
                <h2>📞 Quick Reference Contacts</h2>
                <div class="contact-info">
                    <p><strong>Your Manager:</strong> {manager_name} ({manager_name.lower().replace(' ', '.')}.@{company_config.company_domain})</p>
                    <p><strong>IT Support:</strong> {it_contact}</p>
                    <p><strong>HR Team:</strong> {hr_contact}</p>
                </div>
                
                <p style="margin-top: 30px;">If you have any questions or need assistance, don't hesitate to reach out. We're here to help!</p>
                
                <p style="margin-top: 20px;">Welcome aboard! 🚀</p>
                
                <p><strong>The {company_name} Team</strong></p>
            </div>
        </body>
        </html>
        """
        
        logger.info(f"Successfully composed welcome email (length: {len(email_body)} chars)")
        return email_body
    
    def send_email(
        self,
        recipients: List[str],
        subject: str,
        body: str,
        from_address: Optional[str] = None
    ) -> Dict:
        """
        Send email to recipients.
        
        Args:
            from_address: Optional sender address (uses config default if None)
        
        Returns:
            Dict with delivery confirmation
        """
        if from_address is None:
            from_address = self.config.company.email_from_address
        
        logger.info(f"Sending email to {len(recipients)} recipients")
        logger.debug(f"Using Gmail API key: {self.config.gmail_api_key[:8]}...")
        time.sleep(0.3)
        
        email_record = {
            "from": from_address,
            "to": recipients,
            "subject": subject,
            "body": body,
            "sent_at": datetime.utcnow().isoformat() + "Z",
            "message_id": f"msg-{secrets.token_hex(16)}"
        }
        
        self.sent_emails.append(email_record)
        
        logger.info(f"Successfully sent email (message_id: {email_record['message_id']})")
        return {
            "status": "sent",
            "recipients": recipients,
            "message_id": email_record["message_id"],
            "sent_at": email_record["sent_at"]
        }


class SlackService:
    """Mock Slack service for workspace user provisioning."""
    
    def __init__(self, config):
        """
        Initialize Slack Service with configuration.
        
        Args:
            config: OnboardingConfig instance with API credentials
        """
        self.config = config
        self.users = {}
        self.channels = {}
        logger.debug(f"SlackService initialized with API token: {config.slack_api_token[:8]}...")
    
    def create_user(
        self,
        email: str,
        display_name: str,
        first_name: str,
        last_name: str
    ) -> Dict:
        """
        Create Slack user account.
        
        Args:
            email: User's email address
            display_name: Full display name
            first_name: First name
            last_name: Last name
        
        Returns:
            Dict with user creation confirmation
        """
        logger.info(f"Creating Slack user: {email}")
        logger.debug(f"Using Slack API token: {self.config.slack_api_token[:8]}...")
        time.sleep(0.3)
        
        user_id = f"U{secrets.token_hex(8).upper()}"
        
        user_data = {
            "user_id": user_id,
            "email": email,
            "display_name": display_name,
            "first_name": first_name,
            "last_name": last_name,
            "status": "active",
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        self.users[email] = user_data
        logger.info(f"Successfully created Slack user: {email} (ID: {user_id})")
        return user_data
    
    def add_to_channels(self, email: str, channels: List[str]) -> Dict:
        """
        Add user to Slack channels.
        
        Args:
            email: User's email address
            channels: List of channel names (with or without # prefix)
        
        Returns:
            Dict with channel memberships
        """
        logger.info(f"Adding {email} to {len(channels)} Slack channels")
        time.sleep(0.2)
        
        memberships = []
        for channel in channels:
            # Normalize channel name (ensure # prefix)
            channel_name = channel if channel.startswith("#") else f"#{channel}"
            
            # Initialize channel if it doesn't exist
            if channel_name not in self.channels:
                self.channels[channel_name] = []
            
            self.channels[channel_name].append(email)
            memberships.append({
                "channel": channel_name,
                "status": "joined",
                "joined_at": datetime.utcnow().isoformat() + "Z"
            })
            logger.debug(f"Added {email} to channel: {channel_name}")
        
        logger.info(f"Successfully added {email} to {len(memberships)} Slack channels")
        return {
            "email": email,
            "channels": memberships
        }
    
    def post_welcome_message(
        self,
        channel: str,
        new_hire_name: str,
        role: str,
        start_date: str,
        company_name: str
    ) -> Dict:
        """
        Post welcome message to Slack channel.
        
        Args:
            channel: Target channel name
            new_hire_name: New hire's display name
            role: Job role/title
            start_date: Start date string
            company_name: Company name for branding
        
        Returns:
            Dict with message posting confirmation
        """
        logger.info(f"Posting welcome message to {channel}")
        time.sleep(0.2)
        
        # Normalize channel name
        channel_name = channel if channel.startswith("#") else f"#{channel}"
        
        message_text = (
            f"🎉 *Welcome to {company_name}, {new_hire_name}!* 🎉\n\n"
            f"We're excited to have you joining us as a *{role}* starting on *{start_date}*.\n\n"
            f"Feel free to introduce yourself and don't hesitate to ask questions. "
            f"We're all here to help! 🚀"
        )
        
        message_data = {
            "channel": channel_name,
            "message_id": f"msg-{secrets.token_hex(8)}",
            "text": message_text,
            "posted_at": datetime.utcnow().isoformat() + "Z",
            "status": "posted"
        }
        
        logger.info(f"Successfully posted welcome message to {channel_name}")
        return message_data

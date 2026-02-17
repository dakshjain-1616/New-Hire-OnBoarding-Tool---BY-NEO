"""
Onboarding workflow orchestrator with parallel execution and dependency management.
Executes a 5-phase onboarding process for new hires with error handling and retry logic.
Includes Slack workspace provisioning as a modern onboarding feature.
"""

import json
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging
from pathlib import Path

from .services import IdentityService, JiraService, CalendarService, EmailService, SlackService
from .config import OnboardingConfig

logger = logging.getLogger(__name__)


class OnboardingOrchestrator:
    """Orchestrates multi-phase onboarding workflow with parallel execution."""
    
    def __init__(self, config: OnboardingConfig):
        """
        Initialize orchestrator with configuration.
        
        Args:
            config: OnboardingConfig instance with API keys and settings
        """
        self.config = config
        
        # Initialize services with configuration
        self.identity_service = IdentityService(config)
        self.jira_service = JiraService(config)
        self.calendar_service = CalendarService(config)
        self.email_service = EmailService(config)
        self.slack_service = SlackService(config)
        
        # Workflow state
        self.phase_results = {}
        self.errors = []
        self.audit_log = []
        self.start_time = None
        self.end_time = None
        
        # Thread synchronization
        self.phase1_complete = threading.Event()
        self.phase2_5_complete = threading.Event()  # Slack phase
        self.phase3_complete = threading.Event()
        self.lock = threading.Lock()
        
        logger.debug("OnboardingOrchestrator initialized with configuration")
        logger.info(f"Retry attempts configured: {config.retry_attempts}")
    
    def log_action(self, phase: str, action: str, status: str, details: Any = None):
        """Thread-safe audit logging."""
        with self.lock:
            log_entry = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "phase": phase,
                "action": action,
                "status": status,
                "details": details
            }
            self.audit_log.append(log_entry)
            logger.info(f"[{phase}] {action}: {status}")
            if details:
                logger.debug(f"[{phase}] Details: {details}")
    
    def log_error(self, phase: str, error_msg: str, exception: Optional[Exception] = None):
        """Thread-safe error logging."""
        with self.lock:
            error_entry = {
                "phase": phase,
                "error": error_msg,
                "exception": str(exception) if exception else None,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
            self.errors.append(error_entry)
            logger.error(f"[{phase}] ERROR: {error_msg}")
            if exception:
                logger.debug(f"[{phase}] Exception details: {exception}", exc_info=True)
    
    def retry_operation(self, operation_name: str, operation_func, *args, **kwargs):
        """
        Execute operation with retry logic (configurable attempts).
        
        Returns:
            Tuple of (success: bool, result: Any)
        """
        max_attempts = self.config.retry_attempts
        logger.debug(f"Starting retry operation: {operation_name} (max_attempts={max_attempts})")
        
        for attempt in range(1, max_attempts + 1):
            try:
                logger.debug(f"{operation_name} - Attempt {attempt}/{max_attempts}")
                result = operation_func(*args, **kwargs)
                logger.debug(f"{operation_name} - Succeeded on attempt {attempt}")
                return True, result
            except Exception as e:
                if attempt < max_attempts:
                    logger.warning(f"{operation_name} attempt {attempt} failed: {str(e)}, retrying...")
                    time.sleep(0.5)
                else:
                    logger.error(f"{operation_name} failed after {max_attempts} attempts: {str(e)}")
                    return False, str(e)
        
        return False, "Max retries exceeded"
    
    def execute_phase1_identity(self, new_hire_data: Dict) -> Dict:
        """
        Phase 1: Identity Setup (G Suite).
        Creates user account, generates password, assigns to groups.
        """
        phase_name = "Phase 1 - Identity Setup"
        self.log_action(phase_name, "Started", "IN_PROGRESS")
        
        result = {
            "phase": "Phase 1",
            "status": "FAILED",
            "start_time": datetime.utcnow().isoformat() + "Z",
            "steps": {}
        }
        
        try:
            # Step 1: Create user account
            self.log_action(phase_name, "Creating G Suite user", "IN_PROGRESS")
            success, user_data = self.retry_operation(
                "Create G Suite User",
                self.identity_service.create_user,
                first_name=new_hire_data["first_name"],
                last_name=new_hire_data["last_name"],
                org_unit=new_hire_data["org_unit"],
                domain=new_hire_data["domain"]
            )
            
            if not success:
                raise Exception(f"Failed to create user: {user_data}")
            
            result["steps"]["user_creation"] = {
                "status": "SUCCESS",
                "data": user_data
            }
            self.log_action(phase_name, "User created", "SUCCESS", user_data["email"])
            
            # Step 2: Add to groups
            self.log_action(phase_name, "Adding to email groups", "IN_PROGRESS")
            success, group_data = self.retry_operation(
                "Add to Groups",
                self.identity_service.add_to_groups,
                email=user_data["email"],
                groups=new_hire_data["email_groups"]
            )
            
            if not success:
                raise Exception(f"Failed to add to groups: {group_data}")
            
            result["steps"]["group_assignment"] = {
                "status": "SUCCESS",
                "data": group_data
            }
            self.log_action(phase_name, "Groups assigned", "SUCCESS", 
                          [g["group"] for g in group_data["groups"]])
            
            # Success
            result["status"] = "SUCCESS"
            result["email"] = user_data["email"]
            result["temp_password"] = user_data["temp_password"]
            result["groups"] = [g["group"] for g in group_data["groups"]]
            
        except Exception as e:
            self.log_error(phase_name, str(e), e)
            result["error"] = str(e)
        
        result["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.log_action(phase_name, "Completed", result["status"])
        
        return result
    
    def execute_phase2_jira(self, new_hire_data: Dict) -> Dict:
        """
        Phase 2: Jira Permissions.
        Creates Jira user, assigns to projects with roles.
        """
        phase_name = "Phase 2 - Jira Permissions"
        self.log_action(phase_name, "Started", "IN_PROGRESS")
        
        result = {
            "phase": "Phase 2",
            "status": "FAILED",
            "start_time": datetime.utcnow().isoformat() + "Z",
            "steps": {}
        }
        
        try:
            # Step 1: Create Jira user
            self.log_action(phase_name, "Creating Jira user", "IN_PROGRESS")
            success, jira_user = self.retry_operation(
                "Create Jira User",
                self.jira_service.create_user,
                email=new_hire_data["email"],
                display_name=new_hire_data["display_name"],
                workspace=new_hire_data["jira_workspace"],
                default_role=new_hire_data["jira_role"]
            )
            
            if not success:
                raise Exception(f"Failed to create Jira user: {jira_user}")
            
            result["steps"]["user_creation"] = {
                "status": "SUCCESS",
                "data": jira_user
            }
            self.log_action(phase_name, "Jira user created", "SUCCESS", jira_user["account_id"])
            
            # Step 2: Assign to projects
            self.log_action(phase_name, "Assigning to projects", "IN_PROGRESS")
            success, project_assignments = self.retry_operation(
                "Assign to Projects",
                self.jira_service.assign_to_projects,
                email=new_hire_data["email"],
                project_roles=new_hire_data["jira_projects"]
            )
            
            if not success:
                raise Exception(f"Failed to assign projects: {project_assignments}")
            
            result["steps"]["project_assignment"] = {
                "status": "SUCCESS",
                "data": project_assignments
            }
            self.log_action(phase_name, "Projects assigned", "SUCCESS",
                          [p["project"] for p in project_assignments["project_assignments"]])
            
            # Step 3: Add to team
            self.log_action(phase_name, "Adding to team", "IN_PROGRESS")
            success, team_data = self.retry_operation(
                "Add to Team",
                self.jira_service.add_to_team,
                email=new_hire_data["email"],
                team_name=new_hire_data["jira_team"]
            )
            
            if not success:
                raise Exception(f"Failed to add to team: {team_data}")
            
            result["steps"]["team_assignment"] = {
                "status": "SUCCESS",
                "data": team_data
            }
            self.log_action(phase_name, "Team assigned", "SUCCESS", team_data["team"])
            
            # Success
            result["status"] = "SUCCESS"
            result["jira_account"] = jira_user["account_id"]
            result["projects"] = [p["project"] + " (" + p["role"] + ")" 
                                for p in project_assignments["project_assignments"]]
            
        except Exception as e:
            self.log_error(phase_name, str(e), e)
            result["error"] = str(e)
        
        result["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.log_action(phase_name, "Completed", result["status"])
        
        return result
    
    def execute_phase3_calendar(self, new_hire_data: Dict, phase1_result: Dict) -> Dict:
        """
        Phase 3: Schedule Team Meetings.
        Finds available slots and schedules 1:1 meetings with team leads.
        Depends on Phase 1 completion.
        """
        phase_name = "Phase 3 - Calendar Scheduling"
        
        if phase1_result.get("status") != "SUCCESS":
            result = {
                "phase": "Phase 3",
                "status": "SKIPPED",
                "reason": "Phase 1 failed - email not available",
                "start_time": datetime.utcnow().isoformat() + "Z",
                "end_time": datetime.utcnow().isoformat() + "Z"
            }
            self.log_action(phase_name, "Skipped", "SKIPPED", "Phase 1 dependency failed")
            return result
        
        self.log_action(phase_name, "Started after Phase 1 completion", "IN_PROGRESS")
        
        result = {
            "phase": "Phase 3",
            "status": "FAILED",
            "start_time": datetime.utcnow().isoformat() + "Z",
            "steps": {}
        }
        
        try:
            new_hire_email = phase1_result["email"]
            
            # Parse calendar window
            calendar_start = datetime.fromisoformat(new_hire_data["calendar_window_start"])
            calendar_end = datetime.fromisoformat(new_hire_data["calendar_window_end"])
            
            # Configure team leads mapping
            team_leads_mapping = new_hire_data.get("team_leads_mapping", {})
            if team_leads_mapping:
                self.calendar_service.set_team_leads(team_leads_mapping)
            
            # Schedule meetings with all team leads
            self.log_action(phase_name, "Scheduling 1:1 meetings", "IN_PROGRESS")
            success, meetings = self.retry_operation(
                "Schedule Team Meetings",
                self.calendar_service.schedule_team_meetings,
                new_hire_email=new_hire_email,
                new_hire_name=new_hire_data["display_name"],
                team_leads=new_hire_data["team_leads"],
                calendar_window_start=calendar_start,
                calendar_window_end=calendar_end,
                preferred_times=new_hire_data["preferred_meeting_times"]
            )
            
            if not success:
                raise Exception(f"Failed to schedule meetings: {meetings}")
            
            result["steps"]["meeting_scheduling"] = {
                "status": "SUCCESS",
                "data": meetings
            }
            
            # Check if any meetings used extended window
            extended_used = any(m.get("extended_window", False) for m in meetings)
            
            self.log_action(phase_name, "Meetings scheduled", "SUCCESS",
                          f"{len(meetings)} meetings scheduled" + 
                          (" (extended window used)" if extended_used else ""))
            
            # Success
            result["status"] = "SUCCESS"
            result["meetings_scheduled"] = len(meetings)
            result["meetings"] = meetings
            result["extended_window_used"] = extended_used
            
        except Exception as e:
            self.log_error(phase_name, str(e), e)
            result["error"] = str(e)
        
        result["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.log_action(phase_name, "Completed", result["status"])
        
        return result
    
    def execute_phase2_5_slack(self, new_hire_data: Dict, phase1_result: Dict) -> Dict:
        """
        Phase 2.5: Slack Workspace Provisioning.
        Creates Slack user, adds to channels, posts welcome message.
        Depends on Phase 1 completion (needs email).
        Runs in parallel with Phase 2 (Jira) and Phase 3 (Calendar).
        """
        phase_name = "Phase 2.5 - Slack Provisioning"
        
        if phase1_result.get("status") != "SUCCESS":
            result = {
                "phase": "Phase 2.5",
                "status": "SKIPPED",
                "reason": "Phase 1 failed - email not available",
                "start_time": datetime.utcnow().isoformat() + "Z",
                "end_time": datetime.utcnow().isoformat() + "Z"
            }
            self.log_action(phase_name, "Skipped", "SKIPPED", "Phase 1 dependency failed")
            return result
        
        self.log_action(phase_name, "Started after Phase 1 completion", "IN_PROGRESS")
        
        result = {
            "phase": "Phase 2.5",
            "status": "FAILED",
            "start_time": datetime.utcnow().isoformat() + "Z",
            "steps": {}
        }
        
        try:
            email = phase1_result["email"]
            
            # Step 1: Create Slack user
            self.log_action(phase_name, "Creating Slack user", "IN_PROGRESS")
            success, slack_user = self.retry_operation(
                "Create Slack User",
                self.slack_service.create_user,
                email=email,
                display_name=new_hire_data["display_name"],
                first_name=new_hire_data["first_name"],
                last_name=new_hire_data["last_name"]
            )
            
            if not success:
                raise Exception(f"Failed to create Slack user: {slack_user}")
            
            result["steps"]["user_creation"] = {
                "status": "SUCCESS",
                "data": slack_user
            }
            self.log_action(phase_name, "Slack user created", "SUCCESS", slack_user["user_id"])
            
            # Step 2: Add to channels
            self.log_action(phase_name, "Adding to Slack channels", "IN_PROGRESS")
            success, channel_data = self.retry_operation(
                "Add to Slack Channels",
                self.slack_service.add_to_channels,
                email=email,
                channels=new_hire_data["slack_channels"]
            )
            
            if not success:
                raise Exception(f"Failed to add to channels: {channel_data}")
            
            result["steps"]["channel_assignment"] = {
                "status": "SUCCESS",
                "data": channel_data
            }
            self.log_action(phase_name, "Channels assigned", "SUCCESS",
                          [c["channel"] for c in channel_data["channels"]])
            
            # Step 3: Post welcome message
            self.log_action(phase_name, "Posting welcome message", "IN_PROGRESS")
            success, welcome_msg = self.retry_operation(
                "Post Welcome Message",
                self.slack_service.post_welcome_message,
                channel=new_hire_data["slack_welcome_channel"],
                new_hire_name=new_hire_data["display_name"],
                role=new_hire_data["role"],
                start_date=new_hire_data["start_date"],
                company_name=self.config.company.company_name
            )
            
            if not success:
                raise Exception(f"Failed to post welcome message: {welcome_msg}")
            
            result["steps"]["welcome_message"] = {
                "status": "SUCCESS",
                "data": welcome_msg
            }
            self.log_action(phase_name, "Welcome message posted", "SUCCESS", 
                          welcome_msg["channel"])
            
            # Success
            result["status"] = "SUCCESS"
            result["slack_user_id"] = slack_user["user_id"]
            result["channels"] = [c["channel"] for c in channel_data["channels"]]
            result["welcome_posted"] = True
            
        except Exception as e:
            self.log_error(phase_name, str(e), e)
            result["error"] = str(e)
        
        result["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.log_action(phase_name, "Completed", result["status"])
        
        return result
    
    def execute_phase4_email(
        self,
        new_hire_data: Dict,
        phase1_result: Dict,
        phase3_result: Dict
    ) -> Dict:
        """
        Phase 4: Welcome Email.
        Composes and sends comprehensive welcome packet.
        Depends on Phase 1 and Phase 3 completion.
        """
        phase_name = "Phase 4 - Welcome Email"
        
        # Check if dependencies succeeded
        if phase1_result.get("status") != "SUCCESS":
            result = {
                "phase": "Phase 4",
                "status": "SKIPPED",
                "reason": "Phase 1 failed - credentials not available",
                "start_time": datetime.utcnow().isoformat() + "Z",
                "end_time": datetime.utcnow().isoformat() + "Z"
            }
            self.log_action(phase_name, "Skipped", "SKIPPED", "Phase 1 dependency failed")
            return result
        
        if phase3_result.get("status") != "SUCCESS":
            result = {
                "phase": "Phase 4",
                "status": "PARTIAL",
                "reason": "Phase 3 failed - schedule not available",
                "start_time": datetime.utcnow().isoformat() + "Z",
            }
            self.log_action(phase_name, "Started with missing schedule", "WARNING")
        else:
            result = {
                "phase": "Phase 4",
                "status": "FAILED",
                "start_time": datetime.utcnow().isoformat() + "Z",
            }
            self.log_action(phase_name, "Started after Phase 1 and Phase 3 completion", "IN_PROGRESS")
        
        result["steps"] = {}
        
        try:
            # Step 1: Generate reading list
            self.log_action(phase_name, "Generating reading list", "IN_PROGRESS")
            reading_list = self.email_service.generate_reading_list(
                new_hire_data["role"],
                self.config.company
            )
            result["steps"]["reading_list_generation"] = {
                "status": "SUCCESS",
                "count": len(reading_list)
            }
            
            # Step 2: Compose email
            self.log_action(phase_name, "Composing welcome email", "IN_PROGRESS")
            
            meetings_schedule = phase3_result.get("meetings", [])
            
            email_body = self.email_service.compose_welcome_email(
                new_hire_name=new_hire_data["display_name"],
                role=new_hire_data["role"],
                start_date=new_hire_data["start_date"],
                corporate_email=phase1_result["email"],
                temp_password=phase1_result["temp_password"],
                jira_workspace=new_hire_data["jira_workspace"],
                meetings_schedule=meetings_schedule,
                reading_list=reading_list,
                manager_name=new_hire_data["manager_name"],
                it_contact=new_hire_data["it_contact"],
                hr_contact=new_hire_data["hr_contact"],
                company_config=self.config.company
            )
            
            result["steps"]["email_composition"] = {
                "status": "SUCCESS",
                "body_length": len(email_body)
            }
            
            # Step 3: Send email
            self.log_action(phase_name, "Sending welcome email", "IN_PROGRESS")
            
            recipients = [
                phase1_result["email"],
                new_hire_data["personal_email"]
            ]
            
            success, send_result = self.retry_operation(
                "Send Welcome Email",
                self.email_service.send_email,
                recipients=recipients,
                subject=f"Welcome to {self.config.company.company_name}, {new_hire_data['display_name']}! 🎉",
                body=email_body
            )
            
            if not success:
                raise Exception(f"Failed to send email: {send_result}")
            
            result["steps"]["email_sending"] = {
                "status": "SUCCESS",
                "data": send_result
            }
            
            self.log_action(phase_name, "Email sent", "SUCCESS",
                          f"Sent to {len(recipients)} recipients")
            
            # Success
            if result["status"] != "PARTIAL":
                result["status"] = "SUCCESS"
            result["recipients"] = recipients
            result["message_id"] = send_result["message_id"]
            result["email_includes"] = {
                "credentials": True,
                "schedule": len(meetings_schedule) > 0,
                "reading_list": True
            }
            
        except Exception as e:
            self.log_error(phase_name, str(e), e)
            result["error"] = str(e)
            result["status"] = "FAILED"
        
        result["end_time"] = datetime.utcnow().isoformat() + "Z"
        self.log_action(phase_name, "Completed", result["status"])
        
        return result
    
    def run_phase1_thread(self, new_hire_data: Dict):
        """Thread wrapper for Phase 1."""
        result = self.execute_phase1_identity(new_hire_data)
        with self.lock:
            self.phase_results["phase1"] = result
        self.phase1_complete.set()
    
    def run_phase2_thread(self, new_hire_data: Dict):
        """Thread wrapper for Phase 2."""
        result = self.execute_phase2_jira(new_hire_data)
        with self.lock:
            self.phase_results["phase2"] = result
    
    def run_phase2_5_thread(self, new_hire_data: Dict):
        """Thread wrapper for Phase 2.5 (Slack)."""
        # Wait for Phase 1 to signal completion
        self.phase1_complete.wait()
        # Now safely read Phase 1 result
        with self.lock:
            phase1_result = self.phase_results.get("phase1", {})
        result = self.execute_phase2_5_slack(new_hire_data, phase1_result)
        with self.lock:
            self.phase_results["phase2_5"] = result
        self.phase2_5_complete.set()
    
    def run_phase3_thread(self, new_hire_data: Dict):
        """Thread wrapper for Phase 3."""
        # Wait for Phase 1 to signal completion
        self.phase1_complete.wait()
        # Now safely read Phase 1 result
        with self.lock:
            phase1_result = self.phase_results.get("phase1", {})
        result = self.execute_phase3_calendar(new_hire_data, phase1_result)
        with self.lock:
            self.phase_results["phase3"] = result
        self.phase3_complete.set()
    
    def run_phase4_thread(self, new_hire_data: Dict):
        """Thread wrapper for Phase 4."""
        # Wait for both Phase 1 and Phase 3 to complete
        self.phase1_complete.wait()
        self.phase3_complete.wait()
        # Now safely read results
        with self.lock:
            phase1_result = self.phase_results.get("phase1", {})
            phase3_result = self.phase_results.get("phase3", {})
        result = self.execute_phase4_email(new_hire_data, phase1_result, phase3_result)
        with self.lock:
            self.phase_results["phase4"] = result
    
    def execute_onboarding(self, new_hire_data: Dict) -> Dict:
        """
        Execute complete onboarding workflow with parallel execution.
        
        Returns:
            Complete onboarding report as dict
        """
        self.start_time = datetime.utcnow()
        logger.info(f"Starting onboarding workflow for {new_hire_data['display_name']}")
        logger.info("="*60)
        
        # Create threads for all phases
        # Phase 1 & 2 run in parallel
        # Phase 2.5 (Slack) waits for Phase 1, runs in parallel with Phase 2 & 3
        # Phase 3 waits for Phase 1
        # Phase 4 waits for Phase 1 & 3
        
        thread1 = threading.Thread(target=self.run_phase1_thread, args=(new_hire_data,))
        thread2 = threading.Thread(target=self.run_phase2_thread, args=(new_hire_data,))
        thread2_5 = threading.Thread(target=self.run_phase2_5_thread, args=(new_hire_data,))
        thread3 = threading.Thread(target=self.run_phase3_thread, args=(new_hire_data,))
        thread4 = threading.Thread(target=self.run_phase4_thread, args=(new_hire_data,))
        
        # Start Phase 1 & 2 in parallel
        thread1.start()
        thread2.start()
        
        # Start Phase 2.5 (Slack - will wait internally for Phase 1)
        thread2_5.start()
        
        # Start Phase 3 (will wait internally for Phase 1)
        thread3.start()
        
        # Start Phase 4 (will wait internally for Phase 1 & 3)
        thread4.start()
        
        # Wait for all threads to complete
        thread1.join()
        thread2.join()
        thread2_5.join()
        thread3.join()
        thread4.join()
        
        self.end_time = datetime.utcnow()
        
        # Generate final report
        report = self.generate_report(new_hire_data)
        
        logger.info("="*60)
        logger.info(f"Onboarding workflow completed with status: {report['onboarding_status']}")
        
        return report
    
    def generate_report(self, new_hire_data: Dict) -> Dict:
        """Generate comprehensive onboarding completion report."""
        
        # Determine overall status
        phase_statuses = [
            self.phase_results.get("phase1", {}).get("status", "FAILED"),
            self.phase_results.get("phase2", {}).get("status", "FAILED"),
            self.phase_results.get("phase2_5", {}).get("status", "FAILED"),
            self.phase_results.get("phase3", {}).get("status", "FAILED"),
            self.phase_results.get("phase4", {}).get("status", "FAILED")
        ]
        
        if all(s == "SUCCESS" for s in phase_statuses):
            onboarding_status = "COMPLETE"
        elif any(s in ["SUCCESS", "PARTIAL"] for s in phase_statuses):
            onboarding_status = "PARTIAL"
        else:
            onboarding_status = "FAILED"
        
        # Calculate total time
        total_seconds = (self.end_time - self.start_time).total_seconds()
        
        report = {
            "onboarding_status": onboarding_status,
            "new_hire": new_hire_data["display_name"],
            "email": self.phase_results.get("phase1", {}).get("email", new_hire_data["email"]),
            "start_date": new_hire_data["start_date"],
            "workflow_execution": {
                "start_time": self.start_time.isoformat() + "Z",
                "end_time": self.end_time.isoformat() + "Z",
                "total_time_seconds": round(total_seconds, 2)
            },
            "phases": {
                "phase1_identity": self.phase_results.get("phase1", {}),
                "phase2_jira": self.phase_results.get("phase2", {}),
                "phase2_5_slack": self.phase_results.get("phase2_5", {}),
                "phase3_calendar": self.phase_results.get("phase3", {}),
                "phase4_email": self.phase_results.get("phase4", {})
            },
            "errors": self.errors,
            "audit_log": self.audit_log
        }
        
        logger.debug(f"Generated final report with {len(self.audit_log)} audit entries and {len(self.errors)} errors")
        
        return report


def load_employee_data_from_dict(data: Dict) -> Dict:
    """
    Transform employee data dictionary to workflow format.
    Used for interactive mode where data is already in dict format.
    
    Args:
        data: Dictionary containing employee data
    
    Returns:
        Dict in the format expected by execute_onboarding()
    """
    logger.info("Transforming employee data from dictionary")
    
    # Transform dictionary structure to workflow format
    new_hire_data = {
        "first_name": data["employee"]["first_name"],
        "last_name": data["employee"]["last_name"],
        "display_name": data["employee"]["display_name"],
        "email": f"{data['employee']['first_name'].lower()}.{data['employee']['last_name'].lower()}@{data['employee']['domain']}",
        "personal_email": data["employee"]["personal_email"],
        "role": data["employee"]["role"],
        "start_date": data["employee"]["start_date"],
        "org_unit": data["employee"]["org_unit"],
        "domain": data["employee"]["domain"],
        
        # Email groups
        "email_groups": data["email_groups"],
        
        # Jira configuration
        "jira_workspace": data["jira"]["workspace"],
        "jira_role": data["jira"]["role"],
        "jira_team": data["jira"]["team"],
        "jira_projects": data["jira"]["projects"],
        
        # Slack configuration
        "slack_workspace": data["slack"]["workspace"],
        "slack_channels": data["slack"]["channels"],
        "slack_welcome_channel": data["slack"]["welcome_channel"],
        
        # Calendar configuration
        "team_leads": data["calendar"]["team_leads"],
        "team_leads_mapping": data["calendar"].get("team_leads_mapping", {}),
        "calendar_window_start": data["calendar"]["window_start"],
        "calendar_window_end": data["calendar"]["window_end"],
        "preferred_meeting_times": data["calendar"]["preferred_times"],
        
        # Contacts
        "manager_name": data["contacts"]["manager_name"],
        "it_contact": data["contacts"]["it_contact"],
        "hr_contact": data["contacts"]["hr_contact"]
    }
    
    logger.debug(f"Transformed data for: {new_hire_data['display_name']} ({new_hire_data['role']})")
    
    return new_hire_data


def load_employee_data(input_file: str) -> Dict:
    """
    Load employee data from JSON input file and transform to workflow format.
    
    Args:
        input_file: Path to JSON file containing employee data
    
    Returns:
        Dict in the format expected by execute_onboarding()
    """
    file_path = Path(input_file)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    logger.info(f"Loading employee data from: {input_file}")
    
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    # Transform JSON structure to workflow format
    new_hire_data = {
        "first_name": data["employee"]["first_name"],
        "last_name": data["employee"]["last_name"],
        "display_name": data["employee"]["display_name"],
        "email": f"{data['employee']['first_name'].lower()}.{data['employee']['last_name'].lower()}@{data['employee']['domain']}",
        "personal_email": data["employee"]["personal_email"],
        "role": data["employee"]["role"],
        "start_date": data["employee"]["start_date"],
        "org_unit": data["employee"]["org_unit"],
        "domain": data["employee"]["domain"],
        
        # Email groups
        "email_groups": data["email_groups"],
        
        # Jira configuration
        "jira_workspace": data["jira"]["workspace"],
        "jira_role": data["jira"]["role"],
        "jira_team": data["jira"]["team"],
        "jira_projects": data["jira"]["projects"],
        
        # Slack configuration
        "slack_workspace": data["slack"]["workspace"],
        "slack_channels": data["slack"]["channels"],
        "slack_welcome_channel": data["slack"]["welcome_channel"],
        
        # Calendar configuration
        "team_leads": data["calendar"]["team_leads"],
        "team_leads_mapping": data["calendar"].get("team_leads_mapping", {}),
        "calendar_window_start": data["calendar"]["window_start"],
        "calendar_window_end": data["calendar"]["window_end"],
        "preferred_meeting_times": data["calendar"]["preferred_times"],
        
        # Contacts
        "manager_name": data["contacts"]["manager_name"],
        "it_contact": data["contacts"]["it_contact"],
        "hr_contact": data["contacts"]["hr_contact"]
    }
    
    logger.debug(f"Loaded data for: {new_hire_data['display_name']} ({new_hire_data['role']})")
    
    return new_hire_data

"""
TekydoCT Content Calendar — Google Sheets integration.

Sheet structure (one row per content item):
ID | Title/Topic | Format | Platform | Status | Scheduled Date | Posted Date | Content (truncated) | Notes | Created At

Status values: drafted | pending_approval | approved | scheduled | posted | rejected
"""

import os
import json
from datetime import datetime
from typing import Optional
import gspread
from google.oauth2.service_account import Credentials


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

SHEET_HEADERS = [
    "ID", "Topic", "Format", "Platform", "Status",
    "Scheduled Date", "Posted Date", "Content Preview",
    "Full Content", "Notes", "Created At"
]

STATUS_OPTIONS = ["drafted", "pending_approval", "approved", "scheduled", "posted", "rejected"]


def get_credentials() -> Credentials:
    """Load Google service account credentials from env or file."""
    creds_json = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    if creds_json:
        info = json.loads(creds_json)
        return Credentials.from_service_account_info(info, scopes=SCOPES)

    creds_file = os.environ.get("GOOGLE_CREDENTIALS_FILE", "google_credentials.json")
    return Credentials.from_service_account_file(creds_file, scopes=SCOPES)


class ContentCalendar:
    def __init__(self):
        creds = get_credentials()
        self.gc = gspread.authorize(creds)
        self.spreadsheet_id = os.environ["GOOGLE_SHEET_ID"]
        self._sheet = None

    @property
    def sheet(self):
        if self._sheet is None:
            spreadsheet = self.gc.open_by_key(self.spreadsheet_id)
            try:
                self._sheet = spreadsheet.worksheet("Content Calendar")
            except gspread.WorksheetNotFound:
                self._sheet = spreadsheet.add_worksheet(
                    title="Content Calendar", rows=500, cols=len(SHEET_HEADERS)
                )
                self._sheet.append_row(SHEET_HEADERS)
                self._format_header()
        return self._sheet

    def _format_header(self):
        """Bold and freeze the header row."""
        try:
            self.sheet.format("A1:K1", {
                "textFormat": {"bold": True},
                "backgroundColor": {"red": 0.2, "green": 0.4, "blue": 0.8}
            })
            self.sheet.freeze(rows=1)
        except Exception:
            pass  # Formatting is cosmetic — don't fail on it

    def _generate_id(self) -> str:
        """Generate a simple sequential ID."""
        existing = self.get_all_items()
        return f"TC-{len(existing) + 1:04d}"

    def add_item(self, content_dict: dict, notes: str = "") -> str:
        """Add a new content item to the calendar. Returns the ID."""
        item_id = self._generate_id()
        content_text = content_dict.get("content", "")
        preview = content_text[:200].replace("\n", " ") + ("..." if len(content_text) > 200 else "")

        row = [
            item_id,
            content_dict.get("topic", ""),
            content_dict.get("format_label", content_dict.get("format", "")),
            content_dict.get("platform", ""),
            content_dict.get("status", "drafted"),
            "",  # Scheduled Date
            "",  # Posted Date
            preview,
            content_text,
            notes,
            content_dict.get("timestamp", datetime.now().isoformat())
        ]
        self.sheet.append_row(row)
        return item_id

    def get_all_items(self) -> list[dict]:
        """Return all content items as a list of dicts."""
        records = self.sheet.get_all_records(expected_headers=SHEET_HEADERS)
        return records

    def find_row_by_id(self, item_id: str) -> Optional[int]:
        """Find the 1-based row index for a given ID."""
        id_col = self.sheet.col_values(1)  # Column A = ID
        for i, val in enumerate(id_col):
            if val == item_id:
                return i + 1  # gspread is 1-indexed
        return None

    def update_status(self, item_id: str, status: str) -> bool:
        """Update the status of a content item."""
        row = self.find_row_by_id(item_id)
        if row is None:
            return False
        status_col = SHEET_HEADERS.index("Status") + 1
        self.sheet.update_cell(row, status_col, status)
        if status == "posted":
            posted_col = SHEET_HEADERS.index("Posted Date") + 1
            self.sheet.update_cell(row, posted_col, datetime.now().strftime("%Y-%m-%d"))
        return True

    def update_content(self, item_id: str, new_content: str) -> bool:
        """Update the full content (after human edit)."""
        row = self.find_row_by_id(item_id)
        if row is None:
            return False
        content_col = SHEET_HEADERS.index("Full Content") + 1
        preview_col = SHEET_HEADERS.index("Content Preview") + 1
        self.sheet.update_cell(row, content_col, new_content)
        preview = new_content[:200].replace("\n", " ") + ("..." if len(new_content) > 200 else "")
        self.sheet.update_cell(row, preview_col, preview)
        return True

    def set_scheduled_date(self, item_id: str, date_str: str) -> bool:
        """Set the scheduled publish date (YYYY-MM-DD)."""
        row = self.find_row_by_id(item_id)
        if row is None:
            return False
        sched_col = SHEET_HEADERS.index("Scheduled Date") + 1
        self.sheet.update_cell(row, sched_col, date_str)
        self.update_status(item_id, "scheduled")
        return True

    def update_notes(self, item_id: str, notes: str) -> bool:
        """Append or update notes for an item."""
        row = self.find_row_by_id(item_id)
        if row is None:
            return False
        notes_col = SHEET_HEADERS.index("Notes") + 1
        self.sheet.update_cell(row, notes_col, notes)
        return True

    def get_by_status(self, status: str) -> list[dict]:
        """Filter items by status."""
        all_items = self.get_all_items()
        return [item for item in all_items if item.get("Status", "").lower() == status.lower()]

    def get_pending_approval(self) -> list[dict]:
        return self.get_by_status("pending_approval")

    def get_recent_topics(self, n: int = 10) -> list[str]:
        """Return last N topics to avoid repetition."""
        all_items = self.get_all_items()
        topics = [item.get("Topic", "") for item in all_items if item.get("Topic")]
        return topics[-n:]

    def get_calendar_summary(self) -> dict:
        """Return counts by status for dashboard."""
        all_items = self.get_all_items()
        summary = {s: 0 for s in STATUS_OPTIONS}
        for item in all_items:
            status = item.get("Status", "").lower()
            if status in summary:
                summary[status] += 1
        summary["total"] = len(all_items)
        return summary

    def delete_item(self, item_id: str) -> bool:
        """Mark item as rejected (soft delete)."""
        return self.update_status(item_id, "rejected")


# ─── Singleton ───────────────────────────────────────────────────────────────

_calendar_instance = None

def get_calendar() -> ContentCalendar:
    global _calendar_instance
    if _calendar_instance is None:
        _calendar_instance = ContentCalendar()
    return _calendar_instance

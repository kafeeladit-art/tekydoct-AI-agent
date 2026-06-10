"""
TekydoCT Content Calendar — DEMO MODE
Uses in-memory storage. No Google Sheets or API keys required.
"""

from datetime import datetime

STATUS_OPTIONS = ["drafted", "pending_approval", "approved", "scheduled", "posted", "rejected"]

# In-memory store
_items = []
_counter = [0]

# Pre-loaded demo data so the calendar looks populated on first open
_DEMO_SEED = [
    {
        "ID": "TC-0001",
        "Topic": "Why Brunei SMEs should automate invoicing in 2025",
        "Format": "LinkedIn Post (Short)",
        "Platform": "LinkedIn",
        "Status": "posted",
        "Scheduled Date": "2025-06-01",
        "Posted Date": "2025-06-01",
        "Content Preview": "Most Brunei SMEs are still manually processing invoices. Here's what automation actually looks like in practice...",
        "Full Content": "Most Brunei SMEs are still manually processing invoices — copying data from emails into spreadsheets, chasing approvals over WhatsApp, and reconciling at month end.\n\nWe helped a logistics company automate their entire AR process in 3 weeks. Result: 80% reduction in manual data entry, invoices sent same-day instead of 3-5 days later.\n\nThe tools? Nothing exotic. A simple integration between their accounting software and WhatsApp Business API.\n\nDigital transformation doesn't have to mean massive budgets and 12-month projects.\n\nStart with one process. Measure it. Then expand.\n\n#BruneiSME #DigitalTransformation #ProcessAutomation #TekyDoct",
        "Notes": "",
        "Created At": "2025-05-28T10:00:00"
    },
    {
        "ID": "TC-0002",
        "Topic": "Government digital transformation failure patterns",
        "Format": "LinkedIn Article (Long)",
        "Platform": "LinkedIn",
        "Status": "approved",
        "Scheduled Date": "2025-06-10",
        "Posted Date": "",
        "Content Preview": "After working with 5 government agencies in Brunei and Malaysia, we've identified the 3 patterns that consistently kill digital transformation projects...",
        "Full Content": "After working with 5 government agencies in Brunei and Malaysia, we've identified the 3 patterns that consistently kill digital transformation projects before they deliver value.\n\n[Full article content here]",
        "Notes": "Strong performance expected — share in morning slot",
        "Created At": "2025-06-01T09:15:00"
    },
    {
        "ID": "TC-0003",
        "Topic": "Q3 email campaign — IT audit services",
        "Format": "Email Campaign",
        "Platform": "Email",
        "Status": "pending_approval",
        "Scheduled Date": "",
        "Posted Date": "",
        "Content Preview": "SUBJECT: Is your IT infrastructure ready for 2025? | Most SMEs discover gaps only when something breaks...",
        "Full Content": "SUBJECT: Is your IT infrastructure ready for 2025?\nPREVIEW: Most SMEs discover gaps only when something breaks.\n---\nDear [Name],\n\nMost SMEs discover gaps in their IT infrastructure only when something breaks — a server goes down, a key employee leaves and takes system access with them, or an audit reveals compliance issues.\n\nAt TekyDoct, we offer a structured IT Health Check that gives you a clear picture of where you stand before a problem forces the conversation.\n\nWhat's included:\n✓ Infrastructure audit (cloud + on-premise)\n✓ Security posture assessment\n✓ Capacity and performance review\n✓ Plain-English report with prioritised recommendations\n\nWe have 3 slots available in July. Reply to book yours.\n\nKafeel | TekyDoct",
        "Notes": "",
        "Created At": "2025-06-05T14:30:00"
    },
    {
        "ID": "TC-0004",
        "Topic": "Tender intro — Ministry of Finance IT modernisation",
        "Format": "Tender Intro Letter",
        "Platform": "Tender / Proposal",
        "Status": "approved",
        "Scheduled Date": "2025-06-15",
        "Posted Date": "",
        "Content Preview": "Re: IT Modernisation Initiative — TekyDoct respectfully submits this expression of interest...",
        "Full Content": "Re: IT Modernisation Initiative\n\nDear Tender Committee,\n\nTekyDoct respectfully submits this expression of interest for the IT Modernisation initiative.\n\nWe understand the core objective is to modernise legacy systems while ensuring continuity of critical operations. This requires not just technical capability, but deep familiarity with government procurement norms and the operational realities of public sector environments.\n\nTekyDoct brings both.\n\n[Full letter content]",
        "Notes": "Submit by June 14",
        "Created At": "2025-06-06T11:00:00"
    },
    {
        "ID": "TC-0005",
        "Topic": "Follow-up after Digital Economy Forum meeting",
        "Format": "Follow-up Message",
        "Platform": "Email / LinkedIn DM",
        "Status": "posted",
        "Scheduled Date": "",
        "Posted Date": "2025-06-03",
        "Content Preview": "Hi [Name], great connecting at the forum yesterday. As discussed, I'll send over our capability deck by Friday...",
        "Full Content": "Hi [Name],\n\nGreat connecting at the Digital Economy Forum yesterday. Really appreciated the conversation about procurement automation — it's a topic we're seeing a lot of demand for.\n\nAs promised, I'll send over our capability deck and the case study I mentioned by Friday.\n\nLooking forward to staying in touch.\n\nKafeel | TekyDoct",
        "Notes": "",
        "Created At": "2025-06-03T08:00:00"
    }
]


def _init_demo_data():
    global _items, _counter
    if not _items:
        _items = [dict(item) for item in _DEMO_SEED]
        _counter[0] = len(_DEMO_SEED)


class ContentCalendarDemo:
    def __init__(self):
        _init_demo_data()

    def add_item(self, content_dict: dict, notes: str = "") -> str:
        _counter[0] += 1
        item_id = f"TC-{_counter[0]:04d}"
        content_text = content_dict.get("content", "")
        preview = content_text[:200].replace("\n", " ") + ("..." if len(content_text) > 200 else "")
        item = {
            "ID": item_id,
            "Topic": content_dict.get("topic", ""),
            "Format": content_dict.get("format_label", ""),
            "Platform": content_dict.get("platform", ""),
            "Status": content_dict.get("status", "pending_approval"),
            "Scheduled Date": "",
            "Posted Date": "",
            "Content Preview": preview,
            "Full Content": content_text,
            "Notes": notes,
            "Created At": content_dict.get("timestamp", datetime.now().isoformat())
        }
        _items.append(item)
        return item_id

    def get_all_items(self) -> list:
        return list(_items)

    def find_item(self, item_id: str):
        return next((i for i in _items if i["ID"] == item_id), None)

    def update_status(self, item_id: str, status: str) -> bool:
        item = self.find_item(item_id)
        if not item:
            return False
        item["Status"] = status
        if status == "posted":
            item["Posted Date"] = datetime.now().strftime("%Y-%m-%d")
        return True

    def update_content(self, item_id: str, new_content: str) -> bool:
        item = self.find_item(item_id)
        if not item:
            return False
        item["Full Content"] = new_content
        item["Content Preview"] = new_content[:200].replace("\n", " ") + "..."
        return True

    def set_scheduled_date(self, item_id: str, date_str: str) -> bool:
        item = self.find_item(item_id)
        if not item:
            return False
        item["Scheduled Date"] = date_str
        item["Status"] = "scheduled"
        return True

    def update_notes(self, item_id: str, notes: str) -> bool:
        item = self.find_item(item_id)
        if not item:
            return False
        item["Notes"] = notes
        return True

    def get_by_status(self, status: str) -> list:
        return [i for i in _items if i.get("Status", "").lower() == status.lower()]

    def get_pending_approval(self) -> list:
        return self.get_by_status("pending_approval")

    def get_recent_topics(self, n: int = 10) -> list:
        return [i.get("Topic", "") for i in _items[-n:] if i.get("Topic")]

    def get_calendar_summary(self) -> dict:
        summary = {s: 0 for s in STATUS_OPTIONS}
        for item in _items:
            s = item.get("Status", "").lower()
            if s in summary:
                summary[s] += 1
        summary["total"] = len(_items)
        return summary

    def delete_item(self, item_id: str) -> bool:
        return self.update_status(item_id, "rejected")


_calendar_instance = None

def get_calendar():
    global _calendar_instance
    if _calendar_instance is None:
        _calendar_instance = ContentCalendarDemo()
    return _calendar_instance

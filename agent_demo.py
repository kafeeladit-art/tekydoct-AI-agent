"""
TekydoCT AI Content Agent — DEMO MODE
No API keys required. Returns realistic pre-written content for demonstration.
"""

import json
import random
from pathlib import Path
from datetime import datetime

CONTENT_FORMATS = {
    "linkedin_short": {
        "label": "LinkedIn Post (Short)",
        "description": "150-250 word LinkedIn post. Strong hook in line 1, value in middle, CTA or question at end. 3-5 hashtags.",
        "platform": "LinkedIn"
    },
    "linkedin_long": {
        "label": "LinkedIn Article (Long)",
        "description": "600-900 word LinkedIn article with compelling headline, structured sections, concrete examples.",
        "platform": "LinkedIn"
    },
    "email_campaign": {
        "label": "Email Campaign",
        "description": "Subject line + preview text + email body (200-300 words). One clear CTA.",
        "platform": "Email"
    },
    "tender_intro": {
        "label": "Tender Intro Letter",
        "description": "Formal 300-400 word tender introduction letter.",
        "platform": "Tender / Proposal"
    },
    "follow_up": {
        "label": "Follow-up Message",
        "description": "80-120 word follow-up after meeting or proposal.",
        "platform": "Email / LinkedIn DM"
    },
    "cold_outreach": {
        "label": "Cold Outreach Message",
        "description": "100-150 word personalised outreach message.",
        "platform": "Email / LinkedIn DM"
    }
}

DEMO_CONTENT = {
    "linkedin_short": [
        """Most Brunei government agencies still rely on manual approval workflows that take 2-3 weeks.

We recently helped a ministry cut that down to 3 days — without replacing their existing systems.

The secret? A lightweight automation layer built on top of what they already had. No rip-and-replace. No disruption. Just faster results.

Here's what we did:
→ Mapped every step in the approval chain
→ Identified the 2 bottlenecks causing 80% of delays
→ Built a simple digital handoff system that worked with existing email infrastructure

The result: 78% reduction in processing time. Zero complaints from staff.

If your agency is dealing with slow internal processes, the answer usually isn't a massive new system — it's smarter use of what you already have.

What's the biggest process bottleneck in your organisation right now? Drop it in the comments.

#DigitalTransformation #BruneiGovt #ProcessAutomation #TekyDoct #SmartGovernment""",

        """3 things Malaysian SMEs get wrong about digital transformation:

1. They think it requires a massive budget
2. They try to digitise everything at once
3. They forget to train their people

We've worked with over 20 SMEs in Malaysia and Brunei. The ones that succeed start small — one process, one team, measurable results.

At TekyDoct, we call it the 30-day sprint model. Pick one workflow, automate it, prove the ROI, then expand.

The companies that fail? They buy enterprise software, skip the change management, and wonder why adoption is at 20%.

Digital transformation is 30% technology and 70% people.

Are you building a digital transformation strategy for 2025? We'd love to share what's working in the region.

#MalaysianSME #DigitalTransformation #BusinessGrowth #TekyDoct #TechStrategy"""
    ],
    "linkedin_long": [
        """# Why Brunei's Digital Economy Goals Need More Than Just Technology

Brunei's vision for a diversified digital economy is ambitious. And right — the shift away from oil dependency requires a thriving technology sector, smart governance, and digitally capable businesses.

But after working with multiple government agencies and private sector organisations across the region, we've observed a pattern that concerns us.

**The gap isn't technology. It's implementation.**

## What We Keep Seeing

Organisations invest significantly in software — ERP systems, cloud platforms, data dashboards. The procurement process is thorough. The demos look impressive.

Then, 12 months later, adoption sits at 30%. Staff are still using spreadsheets. The "digital transformation" exists in a boardroom presentation, not in daily operations.

This isn't unique to Brunei. It's a global pattern. But in a smaller economy with limited IT talent and tighter budgets, the cost of failed implementations hits harder.

## The Three Root Causes

**1. Technology before process**
Before any system goes live, the underlying process must be documented, questioned, and optimised. Automating a broken process just makes the broken process faster.

**2. Training as an afterthought**
Change management and user training are routinely cut when budgets get tight. This is the single most common reason digital projects underperform.

**3. Measuring the wrong things**
Success is measured by go-live date, not by outcomes. Did the system reduce processing time? Did staff adoption hit 80%? These questions often go unasked.

## What Actually Works

At TekyDoct, our approach is built around three phases: Diagnose, Build, Embed.

We spend as much time on Embed — the human side — as we do on Build. Because technology without adoption is just expensive infrastructure.

The organisations we've seen succeed treat digital transformation as an ongoing capability, not a one-time project.

## The Path Forward

Brunei has real momentum. The regulatory environment is supportive. The talent pool is growing. And there's genuine appetite for change in both the public and private sectors.

But to turn that momentum into outcomes, we need to be honest about where implementations are falling short — and fix the fundamentals before scaling.

If you're planning a digital transformation initiative in 2025, we'd welcome a conversation about what we're seeing on the ground.

#BruneiDigital #DigitalTransformation #SmartGovernment #TekyDoct #TechLeadership #ChangeManagement"""
    ],
    "email_campaign": [
        """SUBJECT: Is your team still managing approvals by email?
PREVIEW: Most agencies waste 3+ weeks on workflows that could take 3 days.
---
Dear [Name],

Most government agencies we speak to are managing critical approval workflows through email chains, shared spreadsheets, and manual follow-ups.

It works — until it doesn't.

When a key approver is on leave, when an urgent request gets buried in an inbox, when auditors ask for a paper trail that doesn't exist — the cracks show.

At TekyDoct, we've helped agencies in Brunei and Malaysia modernise these workflows without disrupting existing systems. Our approach:

✓ Map and optimise the process first
✓ Build a lightweight digital layer that fits your infrastructure
✓ Train your team so adoption actually happens

One recent project reduced a ministry's approval cycle from 18 days to 4.

We're offering a complimentary 45-minute workflow audit to three agencies this quarter. No commitment, just clarity on where your biggest time leaks are.

Reply to this email to book your session.

Warm regards,
Kafeel
TekyDoct | kafeel@tekydoct.in"""
    ],
    "tender_intro": [
        """Re: Digital Workflow Modernisation — Expression of Interest

Dear Tender Committee,

TekyDoct welcomes the opportunity to respond to this tender and respectfully submits this expression of interest for the Digital Workflow Modernisation initiative.

We understand that the core challenge your agency faces is not a lack of technology, but the need to integrate modern digital capabilities into existing operations without disrupting the workflows your teams depend on. Procurement and approval cycles that span multiple departments require solutions that are both robust and practical — systems that staff will actually use.

TekyDoct is a technology and digital transformation consultancy with direct experience serving Brunei government agencies and Malaysian public sector organisations. We bring three capabilities that are directly relevant to this initiative:

**End-to-end delivery:** We do not hand off to third-party implementers. Our team designs, builds, and trains — ensuring accountability and quality at every stage.

**Regional context:** We understand the operational realities of Brunei's public sector, including procurement norms, language requirements, and the importance of continuity during transitions.

**Proven methodology:** Our Diagnose-Build-Embed framework has been applied across five government-facing projects in the last 24 months, with measurable reductions in processing time and improved staff adoption rates.

We are confident that TekyDoct can deliver this initiative on time, within budget, and with lasting impact.

We look forward to the opportunity to present our full proposal and welcome any preliminary discussions at your convenience.

Respectfully submitted,

Kafeel Ahamed
Founder & Principal Consultant
TekyDoct
kafeel@tekydoct.in | tekydoct.in"""
    ],
    "follow_up": [
        """Hi [Name],

Thank you for taking the time to meet with us yesterday. It was genuinely useful to understand the challenges your team is navigating with the current approval system.

As discussed, the next step on our end is to prepare a preliminary process map and a rough scope outline based on what you shared. We'll have that ready by end of week.

In the meantime, if you're able to share the workflow documentation we mentioned, that would help us give you a more accurate picture.

Looking forward to the next conversation.

Best regards,
Kafeel | TekyDoct"""
    ],
    "cold_outreach": [
        """Hi [Name],

I came across [Company]'s recent announcement about expanding operations and wanted to reach out.

We work with Malaysian SMEs going through growth phases — specifically helping them replace manual processes with lean digital systems before scale makes those processes painful.

We recently helped a similar company cut their invoicing cycle from 12 days to 2 using a simple automation that cost less than one month of the time they were wasting.

I'm not pitching a big transformation project — just a 20-minute conversation to see if there's a fit.

Would next week work?

Kafeel | TekyDoct
kafeel@tekydoct.in"""
    ]
}

DEMO_TOPICS = [
    "How Brunei SMEs can automate their invoicing process in 30 days",
    "Why government digital transformation projects fail (and how to fix it)",
    "The 3-step framework we use for IT modernisation in Malaysian agencies",
    "Cloud migration for SMEs: what no one tells you about the hidden costs",
    "How TekyDoct helped a ministry cut approval time from 18 days to 4",
    "AI in the public sector: what Brunei agencies should know before investing"
]


class TekydoCTAgentDemo:
    def __init__(self):
        self.memory = self._load_memory()

    def _load_memory(self):
        try:
            memory_path = Path(__file__).parent / "brand_memory.json"
            with open(memory_path) as f:
                return json.load(f)
        except Exception:
            return {"content_themes": []}

    def generate_content(self, format_key: str, topic: str,
                         additional_context: str = "",
                         avoid_topics: list = None) -> dict:
        fmt = CONTENT_FORMATS[format_key]
        samples = DEMO_CONTENT.get(format_key, ["[Demo content for this format]"])
        content = random.choice(samples)

        # Replace generic placeholder with actual topic in the content
        content = content + f"\n\n---\n📌 *Generated for topic: {topic}*"

        return {
            "content": content,
            "format": format_key,
            "format_label": fmt["label"],
            "platform": fmt["platform"],
            "topic": topic,
            "additional_context": additional_context,
            "timestamp": datetime.now().isoformat(),
            "status": "pending_approval",
            "model": "DEMO MODE",
            "tokens_used": 0
        }

    def regenerate_content(self, original: dict, feedback: str) -> dict:
        fmt = CONTENT_FORMATS[original["format"]]
        samples = DEMO_CONTENT.get(original["format"], ["[Demo content]"])
        updated = original.copy()
        updated["content"] = random.choice(samples) + f"\n\n---\n✏️ *Regenerated with feedback: {feedback}*"
        updated["status"] = "pending_approval"
        updated["regenerated"] = True
        updated["feedback_applied"] = feedback
        updated["timestamp"] = datetime.now().isoformat()
        return updated

    def suggest_topics(self, count: int = 5, recent_topics: list = None) -> list:
        topics = [t for t in DEMO_TOPICS if not recent_topics or t not in recent_topics]
        random.shuffle(topics)
        return topics[:count]


_agent_instance = None

def get_agent():
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = TekydoCTAgentDemo()
    return _agent_instance

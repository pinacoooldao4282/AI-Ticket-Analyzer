import re
import json
from typing import Tuple, List, Dict
from app.models.ticket import TicketPriority, TicketCategory
from app.schemas.ticket import AIAnalysisResult
from app.logger import logger
from app.config import get_settings

settings = get_settings()

class AITicketAnalyzer:
    """
    AI Analysis Engine for Support Tickets.
    Uses Strategy Pattern:
    - Primary: Smart Rule & Keyword Heuristic Engine (100% offline, zero-cost, reproducible).
    - Secondary: LLM / OpenAI Provider (optional, enabled via environment variables).
    """

    # Keyword dictionaries for Category determination
    CATEGORY_KEYWORDS: Dict[TicketCategory, List[str]] = {
        TicketCategory.TECHNICAL: [
            "bug", "error", "crash", "database", "api", "server", "timeout", 
            "exception", "deploy", "stacktrace", "python", "latency", "500", 
            "404", "memory", "connection", "fail", "slow", "cluster", "system"
        ],
        TicketCategory.BILLING: [
            "invoice", "charge", "subscription", "refund", "payment", "card", 
            "cost", "plan", "price", "receipt", "overcharge", "billing", "credit", 
            "stripe", "money", "renew", "cancel"
        ],
        TicketCategory.FEATURE_REQUEST: [
            "feature", "request", "suggest", "add", "option", "would be great", 
            "enhance", "improve", "dark mode", "export", "integration", "wish", 
            "allow us to", "capability", "new button"
        ],
        TicketCategory.GENERAL: [
            "question", "help", "how to", "info", "support", "account", "login", 
            "password", "access", "guide", "docs", "documentation", "contact"
        ]
    }

    # Urgency signals for Priority determination
    URGENCY_KEYWORDS = {
        TicketPriority.URGENT: [
            "down", "critical", "outage", "production", "urgent", "asap", 
            "emergency", "data loss", "security breach", "p1", "system failure"
        ],
        TicketPriority.HIGH: [
            "error", "failed", "cannot login", "stuck", "high", "important", 
            "blocking", "severe", "broken", "offline"
        ],
        TicketPriority.MEDIUM: [
            "issue", "bug", "question", "help", "standard", "problem", "slow", "delay"
        ],
        TicketPriority.LOW: [
            "typo", "minor", "cosmetic", "suggestion", "whenever", "low", 
            "small", "nice to have"
        ]
    }

    def analyze_ticket(self, title: str, description: str) -> AIAnalysisResult:
        """
        Main entry point to perform AI analysis on a ticket.
        """
        logger.info(f"Running AI analysis for ticket title: '{title[:40]}...'")

        if settings.ai_mode == "openai" and settings.openai_api_key:
            try:
                return self._analyze_with_openai(title, description)
            except Exception as e:
                logger.warning(f"OpenAI analysis failed fallback to heuristics: {str(e)}")
                return self._analyze_with_heuristics(title, description)
        else:
            return self._analyze_with_heuristics(title, description)

    def _analyze_with_heuristics(self, title: str, description: str) -> AIAnalysisResult:
        """Rule-based heuristic NLP algorithm."""
        combined_text = f"{title} {description}".lower()

        # 1. Category Classification
        suggested_category = self._detect_category(combined_text)

        # 2. Priority Classification
        suggested_priority = self._detect_priority(combined_text)

        # 3. Extract Key Phrases
        key_phrases = self._extract_key_phrases(combined_text)

        # 4. Generate Short Summary
        summary = self._generate_summary(title, description)

        # 5. Generate Suggested Response
        suggested_response = self._generate_response(
            title=title, 
            category=suggested_category, 
            priority=suggested_priority, 
            key_phrases=key_phrases
        )

        return AIAnalysisResult(
            suggested_category=suggested_category,
            suggested_priority=suggested_priority,
            summary=summary,
            suggested_response=suggested_response,
            confidence_score=0.92,
            key_phrases=key_phrases
        )

    def _detect_category(self, text: str) -> TicketCategory:
        scores: Dict[TicketCategory, int] = {cat: 0 for cat in TicketCategory}

        for cat, keywords in self.CATEGORY_KEYWORDS.items():
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', text):
                    scores[cat] += 2
                elif kw in text:
                    scores[cat] += 1

        best_category = max(scores, key=scores.get)
        return best_category if scores[best_category] > 0 else TicketCategory.GENERAL

    def _detect_priority(self, text: str) -> TicketPriority:
        for priority in [TicketPriority.URGENT, TicketPriority.HIGH, TicketPriority.LOW]:
            keywords = self.URGENCY_KEYWORDS[priority]
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', text):
                    return priority

        return TicketPriority.MEDIUM

    def _extract_key_phrases(self, text: str) -> List[str]:
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text)
        stopwords = {
            "this", "that", "there", "with", "from", "have", "been", "were", 
            "what", "when", "where", "please", "about", "would", "could", "should"
        }
        filtered_words = [w for w in words if w not in stopwords]
        
        # Simple frequency calculation
        freq = {}
        for w in filtered_words:
            freq[w] = freq.get(w, 0) + 1
            
        sorted_phrases = sorted(freq.keys(), key=lambda w: freq[w], reverse=True)
        return sorted_phrases[:5]

    def _generate_summary(self, title: str, description: str) -> str:
        """Synthesizes a clean 1-2 sentence executive summary."""
        clean_desc = description.strip().replace("\n", " ")
        sentences = [s.strip() for s in re.split(r'[.!?]', clean_desc) if len(s.strip()) > 5]
        
        first_sentence = sentences[0] if sentences else title
        if len(first_sentence) > 120:
            first_sentence = first_sentence[:117] + "..."
            
        return f"Issue regarding '{title}'. {first_sentence}"

    def _generate_response(self, title: str, category: TicketCategory, priority: TicketPriority, key_phrases: List[str]) -> str:
        """Drafts a professional customer service response based on ticket context."""
        phrases_str = ", ".join(key_phrases[:3]) if key_phrases else "your inquiry"

        if category == TicketCategory.TECHNICAL:
            response = (
                f"Hello,\n\nThank you for reaching out regarding '{title}'. "
                f"Our engineering team has received your report concerning {phrases_str}. "
            )
            if priority == TicketPriority.URGENT:
                response += "Given the critical nature of this issue, an on-call senior developer is investigating the system logs now.\n\n"
            else:
                response += "We are currently reviewing the server logs and will update you shortly with a resolution plan.\n\n"
            response += "Best regards,\nTechnical Support Team"

        elif category == TicketCategory.BILLING:
            response = (
                f"Hello,\n\nThank you for contacting billing support regarding '{title}'. "
                f"We have flagged your ticket for immediate review by our finance department. "
                f"Please rest assured that any incorrect charges or subscription queries related to {phrases_str} will be adjusted.\n\n"
                f"Sincerely,\nBilling Department"
            )

        elif category == TicketCategory.FEATURE_REQUEST:
            response = (
                f"Hello,\n\nThank you for taking the time to share your feedback and suggestion regarding '{title}'. "
                f"We love hearing ideas from our users! I have logged this feature request ({phrases_str}) with our product manager for roadmap evaluation.\n\n"
                f"Best regards,\nProduct Team"
            )

        else:
            response = (
                f"Hello,\n\nThank you for contacting customer support. We have received your inquiry regarding '{title}' "
                f"and are reviewing your request. A team member will follow up with you within 24 hours.\n\n"
                f"Best regards,\nCustomer Care Team"
            )

        return response

    def _analyze_with_openai(self, title: str, description: str) -> AIAnalysisResult:
        """Fallback adapter for OpenAI API integration."""
        import urllib.request
        
        prompt = f"""Analyze this support ticket and respond in raw JSON format only with keys:
- category: one of ["Technical", "Billing", "Feature Request", "General"]
- priority: one of ["Low", "Medium", "High", "Urgent"]
- summary: concise summary (1-2 sentences)
- suggested_response: professional response draft

Title: {title}
Description: {description}
"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.openai_api_key}"
        }
        data = json.dumps({
            "model": settings.openai_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3
        }).encode('utf-8')

        req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=data, headers=headers)
        with urllib.request.urlopen(req) as resp:
            res_body = json.loads(resp.read().decode('utf-8'))
            content = res_body['choices'][0]['message']['content']
            parsed = json.loads(content)

            return AIAnalysisResult(
                suggested_category=TicketCategory(parsed.get('category', 'General')),
                suggested_priority=TicketPriority(parsed.get('priority', 'Medium')),
                summary=parsed.get('summary', title),
                suggested_response=parsed.get('suggested_response', 'Thank you for contacting support.'),
                confidence_score=0.98,
                key_phrases=[]
            )

ai_analyzer = AITicketAnalyzer()

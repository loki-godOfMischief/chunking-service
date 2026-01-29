"""TOC (Table of Contents) extraction service using LLM."""
import json
from typing import List, Dict
from llama_index.llms.openai import OpenAI
from llama_index.core import PromptTemplate
from app.config import settings


class TOCExtractionService:
    """Service for extracting Table of Contents from book markdown."""
    
    def __init__(self):
        """Initialize the TOC extraction service with OpenAI LLM."""
        self.llm = OpenAI(
            model="gpt-4o",
            api_key=settings.openai_api_key,
            temperature=0.1
        )
    
    def extract_toc(
        self,
        markdown_text: str,
        max_pages: int = 10
    ) -> List[Dict[str, any]]:
        """
        Extract Table of Contents from the first N pages of markdown.
        
        Args:
            markdown_text: Full markdown text from PDF
            max_pages: Maximum number of pages to analyze (default: 10)
        
        Returns:
            List of dictionaries with keys: topic_name, start_page, end_page
        """
        # Extract first N pages (approximate by splitting on page markers or limiting text)
        # Assuming markdown has page breaks or we can estimate by character count
        # For now, we'll take first portion of text (approximately first 10 pages)
        # In production, you might want to parse actual page numbers from markdown
        
        # Estimate: ~2000 characters per page, so max_pages * 2000
        chars_per_page = 2000
        text_sample = markdown_text[:max_pages * chars_per_page]
        
        # Create prompt for TOC extraction
        prompt_template = PromptTemplate(
            """You are analyzing a History book's Table of Contents. 
            Analyze the following text (from the first {max_pages} pages) and extract 
            all major topics/chapters with their page ranges.
            
            Text to analyze:
            {text_sample}
            
            Return a JSON array of topics. Each topic should have:
            - topic_name: The name/title of the topic/chapter
            - start_page: The starting page number (integer)
            - end_page: The ending page number (integer)
            
            If page numbers are not explicitly mentioned, estimate them based on 
            the content structure and typical book formatting.
            
            Return ONLY valid JSON, no additional text. Format:
            [
                {{"topic_name": "Introduction", "start_page": 1, "end_page": 15}},
                {{"topic_name": "Ancient Civilizations", "start_page": 16, "end_page": 45}},
                ...
            ]
            """
        )
        
        prompt = prompt_template.format(
            max_pages=max_pages,
            text_sample=text_sample
        )
        
        # Get LLM response
        response = self.llm.complete(prompt)
        response_text = str(response).strip()
        
        # Clean response (remove markdown code blocks if present)
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        # Parse JSON
        try:
            topics = json.loads(response_text)
            if not isinstance(topics, list):
                raise ValueError("Response is not a list")
            
            # Validate structure
            for topic in topics:
                if not all(key in topic for key in ["topic_name", "start_page", "end_page"]):
                    raise ValueError(f"Invalid topic structure: {topic}")
            
            return topics
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}. Response: {response_text}")
        except Exception as e:
            raise ValueError(f"Error processing TOC extraction: {e}")

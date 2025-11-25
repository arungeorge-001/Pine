"""
AI-powered content generation service using OpenAI or Anthropic
"""
import json
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
from loguru import logger

from app.config import settings
from app.models.schemas import ContentType, LearningLevel


class AIProvider(ABC):
    """Abstract base class for AI providers"""

    @abstractmethod
    def generate_completion(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate text completion"""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI GPT provider"""

    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def generate_completion(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=4000
            )

            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise


class AnthropicProvider(AIProvider):
    """Anthropic Claude provider"""

    def __init__(self):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model

    def generate_completion(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                system=system_prompt or "You are an expert educational content generator.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise


class ContentGenerator:
    """Generates various types of study materials using AI"""

    def __init__(self):
        self.provider = self._initialize_provider()

    def _initialize_provider(self) -> AIProvider:
        """Initialize the configured AI provider"""
        if settings.ai_provider == "openai":
            logger.info("Using OpenAI provider")
            return OpenAIProvider()
        elif settings.ai_provider == "anthropic":
            logger.info("Using Anthropic provider")
            return AnthropicProvider()
        else:
            raise ValueError(f"Unsupported AI provider: {settings.ai_provider}")

    def generate_content(
        self,
        content_type: ContentType,
        source_text: str,
        learning_level: LearningLevel,
        num_items: int = 10,
        custom_instructions: Optional[str] = None
    ) -> List[Dict]:
        """
        Generate study materials based on source text

        Args:
            content_type: Type of content to generate
            source_text: Source material text
            learning_level: Target learning level
            num_items: Number of items to generate
            custom_instructions: Additional instructions

        Returns:
            List of generated items
        """
        generators = {
            ContentType.MCQ: self._generate_mcq,
            ContentType.SHORT_ANSWER: self._generate_short_answer,
            ContentType.FLASHCARDS: self._generate_flashcards,
            ContentType.SUMMARY: self._generate_summary,
            ContentType.NOTES: self._generate_notes,
            ContentType.EXAM_QUESTIONS: self._generate_exam_questions,
            ContentType.KEY_CONCEPTS: self._generate_key_concepts,
        }

        generator = generators.get(content_type)
        if not generator:
            raise ValueError(f"Unsupported content type: {content_type}")

        return generator(source_text, learning_level, num_items, custom_instructions)

    def _generate_mcq(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate multiple choice questions"""

        level_descriptions = {
            LearningLevel.BEGINNER: "basic recall and understanding",
            LearningLevel.INTERMEDIATE: "application and analysis",
            LearningLevel.ADVANCED: "evaluation and synthesis"
        }

        system_prompt = """You are an expert educator creating high-quality multiple choice questions.
Create questions that test understanding, not just memorization.
Always return your response as valid JSON array format."""

        prompt = f"""Based on the following educational content, create {num_items} multiple choice questions
at a {level.value} level (focusing on {level_descriptions[level]}).

Content:
{source_text[:3000]}

Requirements:
- Each question should have 4 options (A, B, C, D)
- Only one correct answer
- Include clear explanations for the correct answer
- Questions should test comprehension, not just memorization
- Avoid trick questions or ambiguous wording
{f"- {custom_instructions}" if custom_instructions else ""}

Return the response as a JSON array with this exact structure:
[
  {{
    "question": "The question text",
    "options": [
      {{"option": "A", "text": "First option"}},
      {{"option": "B", "text": "Second option"}},
      {{"option": "C", "text": "Third option"}},
      {{"option": "D", "text": "Fourth option"}}
    ],
    "correct_answer": "A",
    "explanation": "Explanation of why this is correct",
    "difficulty": "{level.value}",
    "topic": "Main topic of this question"
  }}
]

Return ONLY the JSON array, no additional text."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            questions = self._parse_json_response(response)
            logger.info(f"Generated {len(questions)} MCQs")
            return questions[:num_items]
        except Exception as e:
            logger.error(f"Error generating MCQs: {e}")
            raise

    def _generate_short_answer(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate short answer questions"""

        system_prompt = """You are an expert educator creating thought-provoking short answer questions.
Focus on understanding and application. Return responses as valid JSON."""

        prompt = f"""Create {num_items} short answer questions at a {level.value} level from this content:

Content:
{source_text[:3000]}

Requirements:
- Questions should require 2-4 sentence answers
- Include sample answers and key points to cover
- Focus on understanding and application
{f"- {custom_instructions}" if custom_instructions else ""}

Return as JSON array:
[
  {{
    "question": "The question",
    "sample_answer": "A complete sample answer",
    "key_points": ["Point 1", "Point 2", "Point 3"],
    "difficulty": "{level.value}",
    "topic": "Topic name"
  }}
]

Return ONLY the JSON array."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            questions = self._parse_json_response(response)
            logger.info(f"Generated {len(questions)} short answer questions")
            return questions[:num_items]
        except Exception as e:
            logger.error(f"Error generating short answer questions: {e}")
            raise

    def _generate_flashcards(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate flashcards"""

        system_prompt = """You are creating effective flashcards for active recall learning.
Keep fronts concise, backs informative. Return as valid JSON."""

        prompt = f"""Create {num_items} flashcards at a {level.value} level from this content:

Content:
{source_text[:3000]}

Requirements:
- Front: Clear, concise question or term
- Back: Comprehensive answer or definition
- Focus on key concepts and relationships
{f"- {custom_instructions}" if custom_instructions else ""}

Return as JSON array:
[
  {{
    "front": "Question or term",
    "back": "Answer or definition",
    "topic": "Topic name"
  }}
]

Return ONLY the JSON array."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            flashcards = self._parse_json_response(response)
            logger.info(f"Generated {len(flashcards)} flashcards")
            return flashcards[:num_items]
        except Exception as e:
            logger.error(f"Error generating flashcards: {e}")
            raise

    def _generate_summary(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate summaries"""

        system_prompt = """You are an expert at creating clear, concise summaries of educational content.
Focus on main ideas and key takeaways. Return as valid JSON."""

        prompt = f"""Create a comprehensive summary at a {level.value} level from this content:

Content:
{source_text[:4000]}

Requirements:
- Include main points, key concepts, and important details
- Appropriate depth for {level.value} level understanding
- Clear and well-structured
{f"- {custom_instructions}" if custom_instructions else ""}

Return as JSON array with one summary object:
[
  {{
    "title": "Summary Title",
    "main_points": ["Point 1", "Point 2", "Point 3"],
    "detailed_explanation": "Detailed explanation paragraph",
    "examples": ["Example 1", "Example 2"],
    "summary": "Brief overall summary"
  }}
]

Return ONLY the JSON array."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            summaries = self._parse_json_response(response)
            logger.info(f"Generated summary")
            return summaries
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            raise

    def _generate_notes(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate structured study notes"""
        return self._generate_summary(source_text, level, num_items, custom_instructions)

    def _generate_exam_questions(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Generate exam-style questions"""

        system_prompt = """You are creating comprehensive exam questions that test deep understanding.
Include both theoretical and applied questions. Return as valid JSON."""

        prompt = f"""Create {num_items} exam-style questions at a {level.value} level from this content:

Content:
{source_text[:3000]}

Requirements:
- Mix of question types (explain, compare, analyze, solve)
- Appropriate complexity for {level.value} level
- Include sample answers and grading rubrics
{f"- {custom_instructions}" if custom_instructions else ""}

Return as JSON array:
[
  {{
    "question": "The exam question",
    "sample_answer": "Complete sample answer",
    "key_points": ["Point 1", "Point 2"],
    "difficulty": "{level.value}",
    "topic": "Topic name"
  }}
]

Return ONLY the JSON array."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            questions = self._parse_json_response(response)
            logger.info(f"Generated {len(questions)} exam questions")
            return questions[:num_items]
        except Exception as e:
            logger.error(f"Error generating exam questions: {e}")
            raise

    def _generate_key_concepts(
        self,
        source_text: str,
        level: LearningLevel,
        num_items: int,
        custom_instructions: Optional[str]
    ) -> List[Dict]:
        """Extract and explain key concepts"""

        system_prompt = """You are identifying and explaining key concepts from educational content.
Focus on fundamental ideas and their relationships. Return as valid JSON."""

        prompt = f"""Identify and explain {num_items} key concepts at a {level.value} level from this content:

Content:
{source_text[:3000]}

Requirements:
- Clear definitions of each concept
- Explanation of importance and relevance
- Examples and related concepts
{f"- {custom_instructions}" if custom_instructions else ""}

Return as JSON array:
[
  {{
    "concept": "Concept name",
    "definition": "Clear definition",
    "importance": "Why this is important",
    "examples": ["Example 1", "Example 2"],
    "related_concepts": ["Related concept 1", "Related concept 2"]
  }}
]

Return ONLY the JSON array."""

        try:
            response = self.provider.generate_completion(prompt, system_prompt)
            concepts = self._parse_json_response(response)
            logger.info(f"Generated {len(concepts)} key concepts")
            return concepts[:num_items]
        except Exception as e:
            logger.error(f"Error generating key concepts: {e}")
            raise

    def _parse_json_response(self, response: str) -> List[Dict]:
        """Parse JSON from AI response, handling code blocks and extra text"""
        try:
            # Remove markdown code blocks if present
            response = response.strip()
            if response.startswith("```"):
                # Extract content between code blocks
                lines = response.split("\n")
                response = "\n".join(lines[1:-1]) if len(lines) > 2 else response
                response = response.replace("```json", "").replace("```", "").strip()

            # Try to parse JSON
            parsed = json.loads(response)

            # Ensure it's a list
            if isinstance(parsed, dict):
                parsed = [parsed]

            return parsed
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Response was: {response[:500]}")
            # Return empty list on parse failure
            return []


# Singleton instance
content_generator = ContentGenerator()

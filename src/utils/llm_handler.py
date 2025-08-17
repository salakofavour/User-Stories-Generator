import openai
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class LLMHandler:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def generate_user_stories(self, prompt: str, context: str = "", previous_stories: List[Dict] = None) -> List[Dict]:
        system_prompt = """You are an expert product manager and user story writer. Generate well-structured user stories following the format:
        "As a [persona], I want [functionality], so that [benefit/value]."
        
        Guidelines:
        - Make personas specific and realistic
        - Ensure the 'want' is clear and actionable
        - The 'so that' should provide clear business/user value
        - Include acceptance criteria when appropriate
        - Generate multiple related stories when applicable
        - Use the INVEST model (Independent, Negotiable, Valuable, Estimable, Small, Testable)
        - The INVEST acronym is a helpful checklist for writing good user stories: 
            I: ndependent: The story should be self-contained and not dependent on other stories. 
            N: egotiable: The details can be discussed and refined. 
            V: aluable: The story should deliver value to the user. 
            E: stimable: The team should be able to estimate the effort required to complete the story. 
            S: mall: The story should be small enough to be completed within a sprint. 
            T: estable: The story should have clear acceptance criteria.  
        
        Return the response as a JSON array with objects containing:
        - title: A brief title for the story
        - persona: The user persona
        - want: What they want to accomplish
        - so_that: The reason/benefit
        - full_story: The complete formatted story
        - acceptance_criteria: List of acceptance criteria (optional)
        """
        
        user_prompt = f"Request: {prompt}"
        
        if context:
            user_prompt += f"\n\nAdditional Context:\n{context}"
        
        if previous_stories:
            user_prompt += f"\n\nPrevious stories for reference:\n"
            for story in previous_stories[-3:]:
                user_prompt += f"- {story.get('full_story', '')}\n"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            
            import json
            stories_data = json.loads(response.choices[0].message.content)
            return stories_data if isinstance(stories_data, list) else [stories_data]
            
        except Exception as e:
            return [{"error": f"Failed to generate stories: {str(e)}"}]
    
    def estimate_user_stories(self, stories: List[Dict], team_config: Dict, timeframe: str, epic_context: str = "") -> List[Dict]:
        system_prompt = """You are an expert software development estimator. Given user stories, team composition, and timeframe, provide realistic estimates.
        
        Consider:
        - Story complexity and scope
        - Team size and composition
        - Dependencies between stories
        - Available timeframe
        - Testing and review time
        
        Return estimates in hours for each story, along with reasoning.
        """
        
        stories_text = "\n".join([f"- {story.get('full_story', '')}" for story in stories])
        team_text = f"Team: {team_config.get('developers', 0)} developers, {team_config.get('ui_ux_designers', 0)} UI/UX, {team_config.get('testers', 0)} testers"
        
        user_prompt = f"""
        User Stories:
        {stories_text}
        
        {team_text}
        Timeframe: {timeframe}
        
        Epic Context: {epic_context}
        
        Provide estimates for each story in JSON format with story index and estimated hours.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3
            )
            
            import json
            estimates = json.loads(response.choices[0].message.content)
            return estimates
            
        except Exception as e:
            return [{"error": f"Failed to generate estimates: {str(e)}"}]
import openai
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class LLMHandler:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def generate_epics_from_prd(self, prompt: str, context: str = "") -> List[Dict]:
        """Generate multiple Epics from a PRD or large requirement document"""
        system_prompt = """You are an expert product manager who breaks down large requirements into well-structured epics.
        
        CRITICAL: You MUST return MULTIPLE epics (minimum 2, maximum 5) as a JSON array.
        
        Based on Agile best practices:
        - A single PRD/requirement should generate MULTIPLE epics (2-5 epics)
        - Each epic should represent a distinct business capability or user outcome
        - Epics should be sized to be completed in 2-12 weeks
        - Related features should be grouped into separate epics
        - Each epic should have independent business value
        - Look for natural boundaries: user types, workflows, technical domains
        
        IMPORTANT: Always break down requirements into AT LEAST 2 separate epics. Never return just 1 epic.
        
        Example breakdown patterns:
        - User Management + Core Features + Admin Panel
        - Frontend Experience + Backend API + Data Analytics
        - Authentication + Main Functionality + Reporting
        
        Return ONLY a JSON array (no other text) with epic objects containing:
        - title: A clear, concise title for the epic
        - description: Detailed description of what the epic encompasses  
        - business_objective: The specific business goal this epic addresses
        - acceptance_criteria: List of high-level acceptance criteria
        - priority: High/Medium/Low priority based on business value
        - estimated_weeks: Rough estimate in weeks (2-12)
        - dependencies: List of other epic titles this depends on (if any)
        """
        
        user_prompt = f"PRD/Requirements: {prompt}"
        
        if context:
            user_prompt += f"\n\nAdditional Context:\n{context}"
        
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
            response_content = response.choices[0].message.content.strip()
            
            # Debug: log what we received
            print(f"AI Response length: {len(response_content)} characters")
            print(f"AI Response starts with: {response_content[:100]}...")
            
            epics_data = json.loads(response_content)
            
            # Ensure we have a list
            if not isinstance(epics_data, list):
                print(f"Warning: AI returned single epic instead of array, wrapping it")
                epics_data = [epics_data]
            
            # Validate we got multiple epics
            if len(epics_data) == 1:
                print(f"Warning: Only got 1 epic, but requested multiple. Epic title: {epics_data[0].get('title', 'Unknown')}")
            else:
                print(f"Success: Generated {len(epics_data)} epics")
                for i, epic in enumerate(epics_data):
                    print(f"  Epic {i+1}: {epic.get('title', 'Unknown')}")
            
            return epics_data
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw response: {response.choices[0].message.content[:500]}...")
            return [{"error": f"Failed to parse AI response as JSON: {str(e)}"}]
        except Exception as e:
            return [{"error": f"Failed to generate epics: {str(e)}"}]
    
    def generate_epic(self, prompt: str, context: str = "") -> Dict:
        """Generate an Epic from user input"""
        system_prompt = """You are an expert product manager and epic writer. Generate well-structured epics that represent large bodies of work.
        
        An Epic should:
        - Represent a significant business capability or user outcome
        - Be broken down into multiple user stories later
        - Have clear business objectives and success criteria
        - Be estimable at a high level (weeks/months)
        - Provide value to users and the business
        
        Return the response as a JSON object containing:
        - title: A clear, concise title for the epic
        - description: Detailed description of what the epic encompasses
        - business_objective: The business goal this epic addresses
        - acceptance_criteria: List of high-level acceptance criteria
        - priority: High/Medium/Low priority
        - estimated_weeks: Rough estimate in weeks (1-12)
        """
        
        user_prompt = f"Epic Request: {prompt}"
        
        if context:
            user_prompt += f"\n\nAdditional Context:\n{context}"
        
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
            epic_data = json.loads(response.choices[0].message.content)
            return epic_data
            
        except Exception as e:
            return {"error": f"Failed to generate epic: {str(e)}"}
    
    def generate_user_stories_for_epic(self, epic: Dict, additional_context: str = "", num_stories: int = None) -> List[Dict]:
        """Generate user stories for a specific epic"""
        system_prompt = """You are an expert product manager and user story writer. Generate well-structured user stories for the given epic following the format:
        "As a [persona], I want [functionality], so that [benefit/value]."
        
        Guidelines:
        - Stories must directly contribute to the epic's objective
        - Make personas specific and realistic for the epic's domain
        - Ensure the 'want' is clear, actionable, and achievable in 1-2 sprints
        - The 'so that' should provide clear business/user value aligned with the epic
        - Include detailed acceptance criteria for each story
        - Use the INVEST model (Independent, Negotiable, Valuable, Estimable, Small, Testable)
        - Stories should be properly sized (1-8 story points)
        
        Return the response as a JSON array with objects containing:
        - title: A brief title for the story
        - persona: The user persona
        - want: What they want to accomplish
        - so_that: The reason/benefit
        - full_story: The complete formatted story
        - acceptance_criteria: List of detailed acceptance criteria
        - story_points: Estimated story points (1-8)
        - priority: High/Medium/Low priority
        """
        
        epic_context = f"""
        Epic Title: {epic.get('title', '')}
        Epic Description: {epic.get('description', '')}
        Business Objective: {epic.get('business_objective', '')}
        Epic Acceptance Criteria: {', '.join(epic.get('acceptance_criteria', []))}
        """
        
        user_prompt = f"Generate user stories for this epic:\n{epic_context}"
        
        if additional_context:
            user_prompt += f"\n\nAdditional Context:\n{additional_context}"
        
        if num_stories:
            user_prompt += f"\n\nGenerate approximately {num_stories} user stories."
        else:
            user_prompt += "\n\nGenerate 3-8 user stories that comprehensively cover this epic."
        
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
    
    def estimate_epic(self, epic: Dict, stories: List[Dict], team_config: Dict) -> Dict:
        """Estimate an epic based on its user stories and team configuration"""
        system_prompt = """You are an expert software development estimator. Given an epic, its user stories, and team composition, provide realistic epic-level estimates.
        
        Consider:
        - Epic scope and complexity
        - Story estimates and dependencies
        - Team size, composition, and experience
        - Integration and testing overhead
        - Risk factors and unknowns
        
        Return epic estimate in JSON format with:
        - total_story_points: Sum of all story points
        - estimated_weeks: Total weeks needed for the epic
        - team_velocity_assumption: Assumed story points per week
        - risk_factors: List of potential risks
        - confidence_level: High/Medium/Low confidence in estimate
        """
        
        epic_text = f"Epic: {epic.get('title', '')} - {epic.get('description', '')}"
        stories_text = "\n".join([
            f"- {story.get('title', '')}: {story.get('story_points', 0)} points"
            for story in stories if not "error" in story
        ])
        team_text = f"Team: {team_config.get('developers', 0)} developers, {team_config.get('ui_ux', 0)} UI/UX, {team_config.get('testers', 0)} testers, Experience: {team_config.get('experience_level', 'Mid-level')}"
        
        user_prompt = f"""
        {epic_text}
        
        User Stories:
        {stories_text}
        
        {team_text}
        
        Provide epic-level estimate considering team capacity and story complexity.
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
            estimate = json.loads(response.choices[0].message.content)
            return estimate
            
        except Exception as e:
            return {"error": f"Failed to generate epic estimate: {str(e)}"}
    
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
    
    def learn_from_accepted_epics_and_stories(self, accepted_epics: List[Dict], accepted_stories: List[Dict]) -> str:
        """Learn from accepted epics and stories to improve future generations"""
        system_prompt = """You are an AI learning agent that analyzes accepted epics and user stories to identify patterns and best practices.
        
        Analyze the provided accepted epics and stories to extract insights that can improve future generation quality.
        
        Focus on:
        - Epic structure and scope patterns that work well
        - User story quality and acceptance criteria patterns
        - Persona usage and value proposition patterns
        - Story sizing and complexity patterns
        - Business objective alignment
        
        Provide actionable insights in JSON format with categories:
        - epic_patterns: Successful epic structure patterns
        - story_patterns: Effective user story patterns
        - persona_insights: Common successful personas and their contexts
        - acceptance_criteria_patterns: Well-written acceptance criteria examples
        - business_value_patterns: Clear value propositions that resonate
        """
        
        epics_text = "\n".join([
            f"Epic: {epic.get('title', '')}\n"
            f"Description: {epic.get('description', '')}\n"
            f"Objective: {epic.get('business_objective', '')}\n"
            f"Criteria: {', '.join(epic.get('acceptance_criteria', []))}\n"
            for epic in accepted_epics
        ])
        
        stories_text = "\n".join([
            f"Story: {story.get('full_story', '')}\n"
            f"Persona: {story.get('persona', '')}\n"
            f"Criteria: {', '.join(story.get('acceptance_criteria', []))}\n"
            for story in accepted_stories
        ])
        
        user_prompt = f"""
        Accepted Epics:
        {epics_text}
        
        Accepted User Stories:
        {stories_text}
        
        Analyze these accepted items and provide insights for improving future epic and story generation.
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
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Failed to analyze accepted items: {str(e)}"
    
    def test_multiple_epic_generation(self, test_prd: str = None) -> List[Dict]:
        """Test method to verify multiple epic generation works"""
        if not test_prd:
            test_prd = """
            Build a comprehensive e-commerce platform that allows users to:
            - Browse and search products with advanced filtering
            - Create user accounts and manage profiles
            - Add items to shopping cart and checkout securely
            - Track orders and view order history
            - Leave product reviews and ratings
            - Admin panel for managing products, orders, and users
            - Analytics dashboard for business insights
            - Mobile responsive design
            - Integration with payment gateways and shipping providers
            """
        
        print("Testing multiple epic generation...")
        print(f"Input PRD length: {len(test_prd)} characters")
        
        result = self.generate_epics_from_prd(test_prd)
        
        print(f"Result type: {type(result)}")
        print(f"Result length: {len(result) if isinstance(result, list) else 'Not a list'}")
        
        return result
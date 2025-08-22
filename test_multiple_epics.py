#!/usr/bin/env python3
"""
Test script to verify multiple epic generation functionality
"""
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.llm_handler import LLMHandler

def test_multiple_epics():
    """Test if multiple epics are actually generated"""
    print("=== TESTING MULTIPLE EPIC GENERATION ===\n")
    
    # Check if API key is set
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key in ['test-key', 'sk-test']:
        print("❌ No valid OpenAI API key found.")
        print("Set OPENAI_API_KEY environment variable to test with real API.")
        print("Testing structure only...\n")
        
        # Test structure without API call
        llm = LLMHandler()
        print("✅ LLMHandler initialized successfully")
        print("✅ generate_epics_from_prd method exists:", hasattr(llm, 'generate_epics_from_prd'))
        print("✅ test_multiple_epic_generation method exists:", hasattr(llm, 'test_multiple_epic_generation'))
        return
    
    print(f"✅ API key found: {api_key[:10]}...")
    
    llm = LLMHandler()
    
    # Test with a comprehensive PRD
    test_prd = """
    Create a comprehensive project management platform with the following features:
    
    User Management:
    - User registration, login, and profile management
    - Role-based access control (Admin, Project Manager, Team Member)
    - Team creation and member invitations
    
    Project Management:
    - Create and manage projects with timelines
    - Task creation, assignment, and tracking
    - Kanban boards and Gantt charts
    - File sharing and document management
    
    Collaboration Features:
    - Real-time chat and comments
    - @mentions and notifications
    - Activity feeds and updates
    - Video conferencing integration
    
    Reporting & Analytics:
    - Project progress tracking
    - Time tracking and reporting
    - Performance analytics
    - Custom dashboards
    
    Integrations:
    - Calendar synchronization
    - Email notifications
    - Third-party tool integrations (Slack, GitHub, etc.)
    - API for external applications
    """
    
    print("Testing with comprehensive PRD...")
    print(f"PRD length: {len(test_prd)} characters\n")
    
    try:
        result = llm.generate_epics_from_prd(test_prd)
        
        print(f"\n=== RESULTS ===")
        print(f"Type: {type(result)}")
        print(f"Count: {len(result) if isinstance(result, list) else 'Not a list'}")
        
        if isinstance(result, list) and len(result) > 0:
            print(f"\n=== GENERATED EPICS ===")
            for i, epic in enumerate(result, 1):
                if isinstance(epic, dict):
                    print(f"\nEpic {i}:")
                    print(f"  Title: {epic.get('title', 'No title')}")
                    print(f"  Priority: {epic.get('priority', 'No priority')}")
                    print(f"  Estimated Weeks: {epic.get('estimated_weeks', 'No estimate')}")
                    print(f"  Business Objective: {epic.get('business_objective', 'No objective')[:100]}...")
                else:
                    print(f"Epic {i}: {epic}")
        
        # Verify multiple epics
        if isinstance(result, list) and len(result) >= 2:
            print(f"\n✅ SUCCESS: Generated {len(result)} epics (multiple as expected)")
        elif isinstance(result, list) and len(result) == 1:
            print(f"\n❌ ISSUE: Only generated 1 epic, but requested multiple")
            print(f"Epic title: {result[0].get('title', 'Unknown') if isinstance(result[0], dict) else result[0]}")
        else:
            print(f"\n❌ ERROR: Unexpected result format")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_multiple_epics()
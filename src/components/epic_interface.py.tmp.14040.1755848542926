import streamlit as st
from typing import List, Dict, Optional
import uuid
from datetime import datetime
import json
from src.utils.database import DatabaseManager
from src.utils.llm_handler import LLMHandler

def initialize_epic_session_state():
    """Initialize session state for epic management"""
    if 'current_epic_id' not in st.session_state:
        st.session_state.current_epic_id = None
    if 'selected_epic_id' not in st.session_state:
        st.session_state.selected_epic_id = None
    if 'epic_creation_mode' not in st.session_state:
        st.session_state.epic_creation_mode = False
    if 'story_generation_mode' not in st.session_state:
        st.session_state.story_generation_mode = False

def epic_creation_form(llm: LLMHandler, db: DatabaseManager):
    """Display form for creating a new epic"""
    st.header("🎯 Create New Epic")
    
    with st.form("epic_creation_form"):
        # Creation mode selection
        creation_mode = st.radio(
            "How would you like to create epics?",
            ["Generate Multiple Epics from PRD", "AI-Assisted Single Epic", "Manual Entry"],
            help="Choose how many epics to create from your input"
        )
        
        if creation_mode in ["Generate Multiple Epics from PRD", "AI-Assisted Single Epic"]:
            # AI-assisted epic creation
            if creation_mode == "Generate Multiple Epics from PRD":
                epic_prompt = st.text_area(
                    "Describe your requirements (PRD, feature list, etc.)",
                    placeholder="Paste your PRD, requirement document, or describe the complete feature set you want to build. The AI will break this into multiple focused epics...",
                    height=200
                )
            else:
                epic_prompt = st.text_area(
                    "Describe the single epic you want to create",
                    placeholder="Describe the high-level feature or capability you want to build as one epic...",
                    height=150
                )
            
            # Context upload
            col1, col2 = st.columns(2)
            with col1:
                uploaded_files = st.file_uploader(
                    "Upload context files (PRD, requirements, etc.)",
                    accept_multiple_files=True,
                    type=['txt', 'md', 'pdf', 'docx']
                )
            
            with col2:
                context_text = st.text_area(
                    "Additional context:",
                    height=100
                )
        
        else:
            # Manual epic creation
            epic_title = st.text_input(
                "Epic Title *",
                placeholder="Enter a clear, concise title for the epic"
            )
            
            epic_description = st.text_area(
                "Epic Description *",
                placeholder="Detailed description of what this epic encompasses...",
                height=100
            )
            
            business_objective = st.text_area(
                "Business Objective *",
                placeholder="What business goal does this epic address?",
                height=80
            )
            
            # Acceptance criteria
            st.markdown("**Epic Acceptance Criteria:**")
            acceptance_criteria_text = st.text_area(
                "Enter criteria (one per line)",
                placeholder="High-level acceptance criteria for the epic...",
                height=100
            )
            
            # Priority and estimation
            col1, col2 = st.columns(2)
            with col1:
                priority = st.selectbox(
                    "Priority",
                    ["High", "Medium", "Low"]
                )
            
            with col2:
                estimated_weeks = st.number_input(
                    "Estimated Duration (weeks)",
                    min_value=1,
                    max_value=52,
                    value=4
                )
        
        # Form submission
        if st.form_submit_button("🚀 Create Epic(s)", type="primary"):
            if creation_mode in ["Generate Multiple Epics from PRD", "AI-Assisted Single Epic"]:
                if epic_prompt:
                    # Process context
                    context = ""
                    if uploaded_files:
                        for file in uploaded_files:
                            try:
                                if file.type == "text/plain":
                                    content = str(file.read(), "utf-8")
                                    context += f"\n--- {file.name} ---\n{content}\n"
                            except Exception as e:
                                st.error(f"Error reading {file.name}: {e}")
                    
                    if context_text:
                        context += f"\n--- Additional Context ---\n{context_text}\n"
                    
                    if creation_mode == "Generate Multiple Epics from PRD":
                        with st.spinner("Analyzing requirements and generating multiple epics..."):
                            epics_data = llm.generate_epics_from_prd(epic_prompt, context)
                            
                            if epics_data and not any("error" in epic for epic in epics_data):
                                # Save all epics to database
                                created_epic_ids = []
                                for epic_data in epics_data:
                                    epic_id = db.save_epic(st.session_state.session_id, epic_data)
                                    created_epic_ids.append(epic_id)
                                
                                # Select the first created epic
                                st.session_state.selected_epic_id = created_epic_ids[0] if created_epic_ids else None
                                st.session_state.epic_creation_mode = False
                                st.success(f"✅ Created {len(epics_data)} epics successfully!")
                                
                                # Show summary of created epics
                                st.info("Created epics: " + ", ".join([epic['title'] for epic in epics_data]))
                                st.rerun()
                            else:
                                st.error("Failed to generate epics. Please try again.")
                    
                    else:  # AI-Assisted Single Epic
                        with st.spinner("Generating epic..."):
                            epic_data = llm.generate_epic(epic_prompt, context)
                            
                            if not "error" in epic_data:
                                # Save epic to database
                                epic_id = db.save_epic(st.session_state.session_id, epic_data)
                                st.session_state.selected_epic_id = epic_id
                                st.session_state.epic_creation_mode = False
                                st.success("✅ Epic created successfully!")
                                st.rerun()
                            else:
                                st.error(f"Failed to generate epic: {epic_data.get('error')}")
                else:
                    st.error("Please describe the epic(s) you want to create.")
            
            else:  # Manual creation
                if epic_title and epic_description and business_objective:
                    acceptance_criteria = [c.strip() for c in acceptance_criteria_text.split('\n') if c.strip()]
                    
                    epic_data = {
                        'title': epic_title,
                        'description': epic_description,
                        'business_objective': business_objective,
                        'acceptance_criteria': acceptance_criteria,
                        'priority': priority,
                        'estimated_weeks': estimated_weeks
                    }
                    
                    # Save epic to database
                    epic_id = db.save_epic(st.session_state.session_id, epic_data)
                    st.session_state.selected_epic_id = epic_id
                    st.session_state.epic_creation_mode = False
                    st.success("✅ Epic created successfully!")
                    st.rerun()
                else:
                    st.error("Please fill in all required fields (marked with *).")

def epic_detail_view(epic: Dict, llm: LLMHandler, db: DatabaseManager):
    """Display detailed view of an epic with its user stories"""
    
    # Epic header
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.header(f"📋 {epic['title']}")
        
        # Epic metadata
        col_meta1, col_meta2, col_meta3 = st.columns(3)
        with col_meta1:
            st.metric("Priority", epic['priority'])
        with col_meta2:
            st.metric("Status", epic.get('status', 'Draft'))
        with col_meta3:
            if epic.get('estimated_weeks'):
                st.metric("Estimated Duration", f"{epic['estimated_weeks']} weeks")
    
    with col2:
        if st.button("🏠 Back to Epics"):
            st.session_state.selected_epic_id = None
            st.rerun()
    
    st.divider()
    
    # Epic details
    with st.expander("📝 Epic Details", expanded=True):
        st.markdown("**Description:**")
        st.write(epic['description'])
        
        st.markdown("**Business Objective:**")
        st.write(epic['business_objective'])
        
        if epic.get('acceptance_criteria'):
            st.markdown("**Acceptance Criteria:**")
            for i, criterion in enumerate(epic['acceptance_criteria'], 1):
                st.markdown(f"{i}. {criterion}")
    
    # User stories section
    st.header("📖 User Stories")
    
    # Get existing stories for this epic
    stories = db.get_user_stories_by_epic(epic['id'])
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Generate User Stories", type="primary"):
            st.session_state.story_generation_mode = True
            st.rerun()
    
    with col2:
        if stories and st.button("📊 Estimate Epic"):
            st.session_state.show_epic_estimation = True
            st.rerun()
    
    with col3:
        if stories and st.button("✅ Accept Epic"):
            db.mark_epic_accepted(epic['id'])
            st.success("Epic accepted!")
            st.rerun()
    
    # Story generation form
    if st.session_state.get('story_generation_mode', False):
        with st.form("story_generation_form"):
            st.subheader("🎯 Generate User Stories")
            
            col1, col2 = st.columns(2)
            with col1:
                num_stories = st.number_input(
                    "Number of stories to generate",
                    min_value=1,
                    max_value=20,
                    value=5
                )
            
            with col2:
                include_estimates = st.checkbox("Include story point estimates")
            
            additional_context = st.text_area(
                "Additional context for story generation (optional)",
                height=100
            )
            
            col_gen, col_cancel = st.columns(2)
            with col_gen:
                if st.form_submit_button("🚀 Generate User Stories", type="primary"):
                    with st.spinner("Generating user stories..."):
                        generated_stories = llm.generate_user_stories_for_epic(
                            epic, additional_context, num_stories
                        )
                        
                        if generated_stories and not any("error" in story for story in generated_stories):
                            # Save stories to database
                            for story in generated_stories:
                                db.save_user_story(
                                    st.session_state.session_id,
                                    epic['id'],
                                    story
                                )
                            
                            st.session_state.story_generation_mode = False
                            st.success(f"✅ Generated {len(generated_stories)} user stories for this epic!")
                            st.rerun()
                        else:
                            st.error("Failed to generate user stories. Please try again.")
            
            with col_cancel:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.story_generation_mode = False
                    st.rerun()
    
    # Epic estimation
    if st.session_state.get('show_epic_estimation', False):
        with st.form("epic_estimation_form"):
            st.subheader("📊 Epic Estimation")
            
            # Team configuration
            col1, col2 = st.columns(2)
            with col1:
                team_size = st.number_input("Total team size", min_value=1, max_value=20, value=5)
                developers = st.number_input("Developers", min_value=0, max_value=team_size, value=3)
                ui_ux = st.number_input("UI/UX Designers", min_value=0, max_value=team_size, value=1)
            
            with col2:
                testers = st.number_input("Testers/QA", min_value=0, max_value=team_size, value=1)
                experience_level = st.selectbox(
                    "Team experience level",
                    ["Junior", "Mid-level", "Senior", "Mixed"]
                )
            
            team_config = {
                'team_size': team_size,
                'developers': developers,
                'ui_ux': ui_ux,
                'testers': testers,
                'experience_level': experience_level
            }
            
            col_estimate, col_cancel_est = st.columns(2)
            with col_estimate:
                if st.form_submit_button("📊 Generate Estimate", type="primary"):
                    with st.spinner("Calculating epic estimate..."):
                        epic_estimate = llm.estimate_epic(epic, stories, team_config)
                        
                        if not "error" in epic_estimate:
                            # Display estimate
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Total Story Points", epic_estimate.get('total_story_points', 0))
                            with col2:
                                st.metric("Estimated Weeks", epic_estimate.get('estimated_weeks', 0))
                            with col3:
                                st.metric("Confidence", epic_estimate.get('confidence_level', 'Medium'))
                            
                            if epic_estimate.get('risk_factors'):
                                st.markdown("**Risk Factors:**")
                                for risk in epic_estimate['risk_factors']:
                                    st.markdown(f"- {risk}")
                            
                            st.session_state.show_epic_estimation = False
                        else:
                            st.error(f"Failed to generate estimate: {epic_estimate.get('error')}")
            
            with col_cancel_est:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.show_epic_estimation = False
                    st.rerun()
    
    # Display existing stories
    if stories:
        st.divider()
        
        # Stories summary
        total_points = sum(story.get('story_points', 0) for story in stories)
        accepted_stories = sum(1 for story in stories if story.get('is_accepted'))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Stories", len(stories))
        with col2:
            st.metric("Total Story Points", total_points)
        with col3:
            st.metric("Accepted Stories", f"{accepted_stories}/{len(stories)}")
        
        st.subheader("User Stories")
        display_epic_stories(stories, db)

def display_epic_stories(stories: List[Dict], db: DatabaseManager):
    """Display user stories for an epic"""
    for i, story in enumerate(stories):
        if "error" in story:
            st.error(story["error"])
            continue
        
        # Story card
        with st.expander(f"📝 {story.get('title', f'Story {i+1}')} ({story.get('story_points', 0)} pts)"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Story:**")
                st.markdown(f"*{story.get('full_story', '')}*")
                
                if story.get('acceptance_criteria'):
                    st.markdown("**Acceptance Criteria:**")
                    for criterion in story['acceptance_criteria']:
                        st.markdown(f"- {criterion}")
                
                # Story metadata
                col_meta1, col_meta2 = st.columns(2)
                with col_meta1:
                    st.caption(f"Priority: {story.get('priority', 'Medium')}")
                with col_meta2:
                    st.caption(f"Status: {story.get('status', 'Draft')}")
            
            with col2:
                if not story.get('is_accepted'):
                    if st.button(f"✅ Accept", key=f"accept_story_{story['id']}"):
                        db.mark_story_accepted(story['id'])
                        st.success("Story accepted!")
                        st.rerun()
                else:
                    st.success("✅ Accepted")

def epics_sidebar(db: DatabaseManager):
    """Display epics in the sidebar"""
    st.sidebar.header("📋 Epics")
    
    # Create new epic button
    if st.sidebar.button("➕ Create New Epic", type="primary"):
        st.session_state.epic_creation_mode = True
        st.session_state.selected_epic_id = None
        st.rerun()
    
    st.sidebar.divider()
    
    # List existing epics
    epics = db.get_epics(st.session_state.session_id)
    
    if epics:
        for epic in epics:
            with st.sidebar.container():
                # Epic button
                if st.sidebar.button(
                    f"📋 {epic['title'][:30]}{'...' if len(epic['title']) > 30 else ''}",
                    key=f"epic_{epic['id']}",
                    use_container_width=True
                ):
                    st.session_state.selected_epic_id = epic['id']
                    st.session_state.epic_creation_mode = False
                    st.rerun()
                
                # Epic metadata
                st.sidebar.caption(f"Priority: {epic['priority']}")
                st.sidebar.caption(f"Status: {epic.get('status', 'Draft')}")
                if epic.get('estimated_weeks'):
                    st.sidebar.caption(f"Est: {epic['estimated_weeks']} weeks")
                
                # Get story count for this epic
                stories = db.get_user_stories_by_epic(epic['id'])
                st.sidebar.caption(f"Stories: {len(stories)}")
                
                st.sidebar.divider()
    else:
        st.sidebar.info("No epics yet. Create your first epic!")
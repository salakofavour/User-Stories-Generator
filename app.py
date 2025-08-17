import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.components.chat_interface import (
    initialize_session_state, 
    display_chat_history, 
    chat_input_handler,
    file_upload_section,
    story_sets_sidebar,
    display_user_stories,
    create_story_set,
    get_story_set,
    update_story_set
)
from src.components.estimation import (
    team_configuration_form,
    estimation_display,
    export_estimates
)
from src.utils.llm_handler import LLMHandler
from src.utils.database import DatabaseManager

st.set_page_config(
    page_title="User Story Generator",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

def show_generation_interface(llm, db):
    """Show the story generation interface"""
    st.header("🎯 Generate New User Stories")
    
    with st.form("story_generation_form"):
        # Story set name
        story_set_name = st.text_input(
            "Story Set Name",
            placeholder="Enter a name for this story set (e.g., 'User Authentication', 'Shopping Cart')"
        )
        
        # Description input
        user_input = st.text_area(
            "Describe the user stories you need",
            placeholder="Describe the features, functionality, or requirements you want to create user stories for...",
            height=150
        )
        
        # Context and estimation options in columns
        col1, col2 = st.columns(2)
        
        with col1:
            # Context upload
            st.markdown("**📎 Additional Context (Optional)**")
            uploaded_files = st.file_uploader(
                "Upload context files (Epic, PRD, etc.)",
                accept_multiple_files=True,
                type=['txt', 'md', 'pdf', 'docx']
            )
            
            context_text = st.text_area(
                "Or paste context here:",
                height=100
            )
        
        with col2:
            # Estimation options
            st.markdown("**⏱️ Estimation Options**")
            enable_estimation = st.checkbox("Generate estimates for these stories")
            
            team_config = None
            if enable_estimation:
                st.markdown("**Team Configuration:**")
                
                # Team size and experience
                col2a, col2b = st.columns(2)
                with col2a:
                    team_size = st.number_input("Total team size", min_value=1, max_value=20, value=5)
                with col2b:
                    experience_level = st.selectbox(
                        "Team experience",
                        ["Junior", "Mid-level", "Senior", "Mixed"]
                    )
                
                # Team composition
                st.markdown("**Team Composition:**")
                col2c, col2d = st.columns(2)
                with col2c:
                    developers = st.number_input("Developers", min_value=0, max_value=team_size, value=max(1, team_size-3))
                    ui_ux = st.number_input("UI/UX Designers", min_value=0, max_value=team_size, value=1)
                with col2d:
                    testers = st.number_input("Testers/QA", min_value=0, max_value=team_size, value=1)
                    project_managers = st.number_input("Project Managers", min_value=0, max_value=team_size, value=1)
                
                # Epic timeframe
                st.markdown("**Epic Timeframe:**")
                timeframe_type = st.selectbox(
                    "Timeframe type",
                    ["Weeks", "Months", "Sprints"]
                )
                timeframe_value = st.number_input(
                    f"Duration ({timeframe_type.lower()})",
                    min_value=1,
                    max_value=52 if timeframe_type == "Weeks" else 12 if timeframe_type == "Months" else 26,
                    value=2 if timeframe_type == "Weeks" else 1 if timeframe_type == "Months" else 4
                )
                
                # Validate team composition
                total_assigned = developers + ui_ux + testers + project_managers
                if total_assigned != team_size:
                    st.warning(f"Team composition ({total_assigned}) doesn't match total team size ({team_size})")
                
                team_config = {
                    'team_size': team_size,
                    'experience_level': experience_level,
                    'developers': developers,
                    'ui_ux': ui_ux,
                    'testers': testers,
                    'project_managers': project_managers,
                    'timeframe': f"{timeframe_value} {timeframe_type.lower()}",
                    'epic_context': context_text
                }
        
        # Generate button
        generate_clicked = st.form_submit_button("🚀 Generate Stories", type="primary")
    
    if generate_clicked and user_input and story_set_name:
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
        
        with st.spinner("Generating user stories..."):
            # Generate stories
            stories = llm.generate_user_stories(user_input, context, None)
            
            if stories and not any("error" in story for story in stories):
                # Generate estimates if requested
                estimates = None
                if enable_estimation and team_config:
                    with st.spinner("Calculating estimates..."):
                        estimates = llm.estimate_user_stories(
                            stories,
                            team_config,
                            team_config['timeframe'],
                            team_config['epic_context']
                        )
                        
                        # Add estimates to stories
                        for i, (story, estimate) in enumerate(zip(stories, estimates)):
                            if not "error" in estimate:
                                story['estimate_hours'] = estimate.get('estimated_hours', 0)
                
                # Create story set
                story_set_id = create_story_set(story_set_name, stories, estimates)
                
                # Save to database
                for story in stories:
                    db.save_user_story(
                        st.session_state.session_id,
                        story_set_id,
                        story
                    )
                
                if team_config:
                    db.save_team_config(st.session_state.session_id, team_config)
                
                st.success(f"✅ Created story set '{story_set_name}' with {len(stories)} stories!")
                st.rerun()
            else:
                st.error("Failed to generate stories. Please try again.")
    
    elif generate_clicked:
        if not story_set_name:
            st.error("Please enter a name for the story set.")
        if not user_input:
            st.error("Please describe the user stories you need.")

def show_story_set_view(llm, db):
    """Show the selected story set view"""
    story_set = get_story_set(st.session_state.selected_story_set_id)
    
    if not story_set:
        st.error("Story set not found.")
        st.session_state.selected_story_set_id = None
        st.rerun()
        return
    
    # Header with story set info
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.header(f"📂 {story_set['name']}")
        st.caption(f"Created: {story_set['created_at'].strftime('%B %d, %Y at %H:%M')}")
        st.caption(f"Last updated: {story_set['updated_at'].strftime('%B %d, %Y at %H:%M')}")
    
    with col2:
        if st.button("🏠 Back to Generation"):
            st.session_state.selected_story_set_id = None
            st.rerun()
    
    st.divider()
    
    # Story set statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Stories", len(story_set['stories']))
    with col2:
        if story_set['estimates']:
            total_hours = sum(story.get('estimate_hours', 0) for story in story_set['stories'])
            st.metric("Total Estimate", f"{total_hours} hours")
        else:
            st.metric("Estimates", "Not generated")
    with col3:
        estimated_count = sum(1 for story in story_set['stories'] if story.get('estimate_hours'))
        st.metric("Estimated Stories", f"{estimated_count}/{len(story_set['stories'])}")
    
    st.divider()
    
    # Actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⏱️ Generate Estimates" if not story_set['estimates'] else "🔄 Regenerate Estimates"):
            st.session_state.show_team_config = True
            st.rerun()
    
    # Show team configuration form if requested
    if st.session_state.get('show_team_config', False):
        st.subheader("⚙️ Team Configuration for Estimation")
        
        with st.form("team_config_form"):
            # Team size and experience
            col1, col2 = st.columns(2)
            with col1:
                team_size = st.number_input("Total team size", min_value=1, max_value=20, value=5)
            with col2:
                experience_level = st.selectbox(
                    "Team experience",
                    ["Junior", "Mid-level", "Senior", "Mixed"]
                )
            
            # Team composition
            st.markdown("**Team Composition:**")
            col3, col4 = st.columns(2)
            with col3:
                developers = st.number_input("Developers", min_value=0, max_value=team_size, value=max(1, team_size-3))
                ui_ux = st.number_input("UI/UX Designers", min_value=0, max_value=team_size, value=1)
            with col4:
                testers = st.number_input("Testers/QA", min_value=0, max_value=team_size, value=1)
                project_managers = st.number_input("Project Managers", min_value=0, max_value=team_size, value=1)
            
            # Epic timeframe
            st.markdown("**Epic Timeframe:**")
            col5, col6 = st.columns(2)
            with col5:
                timeframe_type = st.selectbox(
                    "Timeframe type",
                    ["Weeks", "Months", "Sprints"]
                )
            with col6:
                timeframe_value = st.number_input(
                    f"Duration ({timeframe_type.lower()})",
                    min_value=1,
                    max_value=52 if timeframe_type == "Weeks" else 12 if timeframe_type == "Months" else 26,
                    value=2 if timeframe_type == "Weeks" else 1 if timeframe_type == "Months" else 4
                )
            
            # Additional context
            epic_context = st.text_area(
                "Epic context (optional)",
                help="Any additional context about the epic that might affect estimation"
            )
            
            # Validate team composition
            total_assigned = developers + ui_ux + testers + project_managers
            if total_assigned != team_size:
                st.warning(f"Team composition ({total_assigned}) doesn't match total team size ({team_size})")
            
            # Form buttons
            col_submit, col_cancel = st.columns(2)
            with col_submit:
                if st.form_submit_button("📊 Generate Estimates", type="primary"):
                    team_config = {
                        'team_size': team_size,
                        'experience_level': experience_level,
                        'developers': developers,
                        'ui_ux': ui_ux,
                        'testers': testers,
                        'project_managers': project_managers,
                        'timeframe': f"{timeframe_value} {timeframe_type.lower()}",
                        'epic_context': epic_context
                    }
                    
                    with st.spinner("Calculating estimates..."):
                        estimates = llm.estimate_user_stories(
                            story_set['stories'],
                            team_config,
                            team_config.get('timeframe', '2 weeks'),
                            team_config.get('epic_context', '')
                        )
                        
                        # Update stories with estimates
                        for i, (story, estimate) in enumerate(zip(story_set['stories'], estimates)):
                            if not "error" in estimate:
                                story['estimate_hours'] = estimate.get('estimated_hours', 0)
                        
                        # Update story set
                        update_story_set(st.session_state.selected_story_set_id, estimates=estimates)
                        
                        st.session_state.show_team_config = False
                        st.success("Estimates updated!")
                        st.rerun()
            
            with col_cancel:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.show_team_config = False
                    st.rerun()
    
    with col2:
        if st.button("📝 Edit Story Set Name"):
            st.session_state.editing_story_set_name = True
            st.rerun()
    
    with col3:
        if story_set['estimates']:
            if st.button("📊 Export Estimates"):
                team_config = {'team_size': 5, 'experience_level': 'Mid-level'}  # Default config
                export_estimates(story_set['stories'], story_set['estimates'], team_config)
    
    # Edit story set name
    if st.session_state.get('editing_story_set_name', False):
        with st.form("edit_name_form"):
            new_name = st.text_input("Story Set Name", value=story_set['name'])
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 Save"):
                    update_story_set(st.session_state.selected_story_set_id, name=new_name)
                    st.session_state.editing_story_set_name = False
                    st.rerun()
            with col2:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.editing_story_set_name = False
                    st.rerun()
    
    st.divider()
    
    # Display stories with editing capability
    st.subheader("📋 User Stories")
    display_user_stories(story_set['stories'], story_set['id'], editable=True)

def main():
    st.title("📝 User Story Generator")
    st.markdown("Generate well-structured user stories with AI assistance")
    
    initialize_session_state()
    
    if 'OPENAI_API_KEY' not in os.environ and not st.session_state.get('api_key_set'):
        st.warning("⚠️ Please set your OpenAI API key")
        api_key = st.text_input("OpenAI API Key", type="password")
        if api_key and st.button("Set API Key"):
            os.environ['OPENAI_API_KEY'] = api_key
            st.session_state.api_key_set = True
            st.rerun()
        return
    
    db = DatabaseManager()
    llm = LLMHandler()
    
    # Sidebar for story sets
    story_sets_sidebar()
    
    # Main content area
    if st.session_state.selected_story_set_id:
        # Show selected story set
        show_story_set_view(llm, db)
    else:
        # Show story generation interface
        show_generation_interface(llm, db)

if __name__ == "__main__":
    main()
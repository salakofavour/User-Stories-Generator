import streamlit as st
from typing import Dict, List

def team_configuration_form():
    st.header("👥 Team Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        developers = st.number_input(
            "Number of Developers",
            min_value=0,
            max_value=50,
            value=st.session_state.get('team_developers', 3)
        )
        
        ui_ux = st.number_input(
            "Number of UI/UX Designers", 
            min_value=0,
            max_value=20,
            value=st.session_state.get('team_ui_ux', 1)
        )
    
    with col2:
        testers = st.number_input(
            "Number of Testers",
            min_value=0,
            max_value=20, 
            value=st.session_state.get('team_testers', 1)
        )
        
        project_manager = st.number_input(
            "Number of Project Managers",
            min_value=0,
            max_value=10,
            value=st.session_state.get('team_pm', 1)
        )
    
    other_roles = st.text_area(
        "Other Roles (describe)",
        value=st.session_state.get('team_other', ''),
        help="e.g., DevOps: 1, Data Analyst: 1"
    )
    
    timeframe = st.selectbox(
        "Project Timeframe",
        ["1 week", "2 weeks", "1 month", "2 months", "3 months", "6 months", "1 year"],
        index=st.session_state.get('timeframe_index', 2)
    )
    
    epic_context = st.text_area(
        "Epic Description",
        height=100,
        help="Provide context about the epic to help with estimation"
    )
    
    team_config = {
        'developers': developers,
        'ui_ux_designers': ui_ux,
        'testers': testers,
        'project_managers': project_manager,
        'other_roles': other_roles,
        'timeframe': timeframe,
        'epic_context': epic_context
    }
    
    return team_config

def estimation_display(stories: List[Dict], estimates: List[Dict]):
    st.header("⏱️ Story Estimates")
    
    total_hours = 0
    
    for i, (story, estimate) in enumerate(zip(stories, estimates)):
        if "error" in estimate:
            st.error(f"Estimation error for story {i+1}: {estimate['error']}")
            continue
            
        with st.expander(f"📊 {story.get('title', f'Story {i+1}')} - {estimate.get('estimated_hours', 0)} hours"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Story:** {story.get('full_story', '')}")
                if estimate.get('reasoning'):
                    st.markdown(f"**Reasoning:** {estimate['reasoning']}")
                if estimate.get('complexity'):
                    st.markdown(f"**Complexity:** {estimate['complexity']}")
                if estimate.get('dependencies'):
                    st.markdown(f"**Dependencies:** {estimate['dependencies']}")
            
            with col2:
                st.metric("Estimated Hours", estimate.get('estimated_hours', 0))
                if estimate.get('confidence'):
                    st.metric("Confidence", f"{estimate['confidence']}%")
        
        total_hours += estimate.get('estimated_hours', 0)
    
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Hours", f"{total_hours:.1f}")
    
    with col2:
        if 'developers' in st.session_state and st.session_state.developers > 0:
            dev_days = total_hours / (st.session_state.developers * 8)
            st.metric("Development Days", f"{dev_days:.1f}")
    
    with col3:
        if total_hours > 0:
            buffer_hours = total_hours * 0.2
            st.metric("With 20% Buffer", f"{total_hours + buffer_hours:.1f}h")

def export_estimates(stories: List[Dict], estimates: List[Dict], team_config: Dict):
    st.header("📤 Export Options")
    
    export_format = st.selectbox(
        "Export Format",
        ["CSV", "JSON", "Markdown"]
    )
    
    if st.button("Generate Export"):
        if export_format == "CSV":
            export_csv(stories, estimates, team_config)
        elif export_format == "JSON":
            export_json(stories, estimates, team_config)
        elif export_format == "Markdown":
            export_markdown(stories, estimates, team_config)

def export_csv(stories: List[Dict], estimates: List[Dict], team_config: Dict):
    import pandas as pd
    import io
    
    data = []
    for story, estimate in zip(stories, estimates):
        data.append({
            'Title': story.get('title', ''),
            'Full Story': story.get('full_story', ''),
            'Persona': story.get('persona', ''),
            'Want': story.get('want', ''),
            'So That': story.get('so_that', ''),
            'Estimated Hours': estimate.get('estimated_hours', 0),
            'Complexity': estimate.get('complexity', ''),
            'Confidence': estimate.get('confidence', '')
        })
    
    df = pd.DataFrame(data)
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    
    st.download_button(
        "Download CSV",
        csv_buffer.getvalue(),
        "user_stories_estimates.csv",
        "text/csv"
    )

def export_json(stories: List[Dict], estimates: List[Dict], team_config: Dict):
    import json
    
    export_data = {
        'team_config': team_config,
        'stories_with_estimates': []
    }
    
    for story, estimate in zip(stories, estimates):
        export_data['stories_with_estimates'].append({
            'story': story,
            'estimate': estimate
        })
    
    json_str = json.dumps(export_data, indent=2)
    
    st.download_button(
        "Download JSON",
        json_str,
        "user_stories_estimates.json",
        "application/json"
    )

def export_markdown(stories: List[Dict], estimates: List[Dict], team_config: Dict):
    md_content = f"""# User Stories with Estimates

## Team Configuration
- Developers: {team_config.get('developers', 0)}
- UI/UX Designers: {team_config.get('ui_ux_designers', 0)}
- Testers: {team_config.get('testers', 0)}
- Timeframe: {team_config.get('timeframe', 'Not specified')}

## Stories

"""
    
    for i, (story, estimate) in enumerate(zip(stories, estimates)):
        md_content += f"""### {i+1}. {story.get('title', f'Story {i+1}')}

**Story:** {story.get('full_story', '')}

**Estimate:** {estimate.get('estimated_hours', 0)} hours

**Complexity:** {estimate.get('complexity', 'Not specified')}

**Confidence:** {estimate.get('confidence', 'Not specified')}%

---

"""
    
    st.download_button(
        "Download Markdown",
        md_content,
        "user_stories_estimates.md",
        "text/markdown"
    )
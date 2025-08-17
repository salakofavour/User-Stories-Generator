import streamlit as st
from typing import List, Dict
import uuid
from datetime import datetime

def initialize_session_state():
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'story_sets' not in st.session_state:
        st.session_state.story_sets = []
    if 'current_story_set_id' not in st.session_state:
        st.session_state.current_story_set_id = None
    if 'selected_story_set_id' not in st.session_state:
        st.session_state.selected_story_set_id = None
    if 'sidebar_sort_by' not in st.session_state:
        st.session_state.sidebar_sort_by = 'date'

def create_story_set(name: str, stories: List[Dict], estimates: Dict = None) -> str:
    """Create a new story set and return its ID"""
    story_set_id = str(uuid.uuid4())
    story_set = {
        'id': story_set_id,
        'name': name,
        'stories': stories,
        'estimates': estimates,
        'created_at': datetime.now(),
        'updated_at': datetime.now()
    }
    st.session_state.story_sets.append(story_set)
    return story_set_id

def get_story_set(story_set_id: str) -> Dict:
    """Get a story set by ID"""
    for story_set in st.session_state.story_sets:
        if story_set['id'] == story_set_id:
            return story_set
    return None

def update_story_set(story_set_id: str, **updates):
    """Update a story set"""
    for i, story_set in enumerate(st.session_state.story_sets):
        if story_set['id'] == story_set_id:
            st.session_state.story_sets[i].update(updates)
            st.session_state.story_sets[i]['updated_at'] = datetime.now()
            break

def delete_story_set(story_set_id: str):
    """Delete a story set"""
    st.session_state.story_sets = [s for s in st.session_state.story_sets if s['id'] != story_set_id]

def get_sorted_story_sets():
    """Get story sets sorted by the current sort preference"""
    if st.session_state.sidebar_sort_by == 'name':
        return sorted(st.session_state.story_sets, key=lambda x: x['name'].lower())
    else:  # date
        return sorted(st.session_state.story_sets, key=lambda x: x['created_at'], reverse=True)

def display_chat_message(message: Dict, is_user: bool = True):
    with st.chat_message("user" if is_user else "assistant"):
        st.write(message.get("content", ""))
        
        if not is_user and "stories" in message:
            display_user_stories(message["stories"])

def display_user_stories(stories: List[Dict], story_set_id: str = None, editable: bool = False):
    """Display user stories with optional editing capability"""
    for i, story in enumerate(stories):
        if "error" in story:
            st.error(story["error"])
            continue
            
        story_key = f"{story_set_id}_{i}" if story_set_id else f"story_{i}"
        
        with st.expander(f"📝 {story.get('title', f'Story {i+1}')}"):
            if editable and st.session_state.get(f'editing_{story_key}', False):
                # Edit mode
                with st.form(f"edit_form_{story_key}"):
                    st.markdown("**Edit Story:**")
                    title = st.text_input("Title", value=story.get('title', ''))
                    full_story = st.text_area("Full Story", value=story.get('full_story', ''), height=100)
                    
                    # Acceptance criteria editing
                    st.markdown("**Acceptance Criteria:**")
                    criteria_text = '\n'.join(story.get('acceptance_criteria', []))
                    acceptance_criteria = st.text_area(
                        "Enter criteria (one per line)", 
                        value=criteria_text, 
                        height=80
                    )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.form_submit_button("💾 Save", type="primary"):
                            # Update the story
                            story['title'] = title
                            story['full_story'] = full_story
                            story['acceptance_criteria'] = [c.strip() for c in acceptance_criteria.split('\n') if c.strip()]
                            
                            # Update the story set
                            if story_set_id:
                                story_set = get_story_set(story_set_id)
                                if story_set:
                                    update_story_set(story_set_id, stories=stories)
                            
                            st.session_state[f'editing_{story_key}'] = False
                            st.rerun()
                    
                    with col2:
                        if st.form_submit_button("❌ Cancel"):
                            st.session_state[f'editing_{story_key}'] = False
                            st.rerun()
            else:
                # View mode
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Full Story:**")
                    st.markdown(f"*{story.get('full_story', '')}*")
                    
                    if story.get('acceptance_criteria'):
                        st.markdown("**Acceptance Criteria:**")
                        for criterion in story['acceptance_criteria']:
                            st.markdown(f"- {criterion}")
                    
                    # Display estimate if available
                    if story.get('estimate_hours'):
                        st.markdown(f"**⏱️ Estimate:** {story['estimate_hours']} hours")
                
                with col2:
                    if st.button(f"✅ Accept", key=f"accept_{story_key}"):
                        st.session_state.accepted_stories = st.session_state.get('accepted_stories', [])
                        st.session_state.accepted_stories.append(story)
                        st.success("Story accepted!")
                    
                    if editable and st.button(f"📝 Edit", key=f"edit_{story_key}"):
                        st.session_state[f'editing_{story_key}'] = True
                        st.rerun()

def chat_input_handler():
    user_input = st.chat_input("Describe the user stories you need...")
    
    if user_input:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": st.session_state.get('current_version', 0)
        })
        
        return user_input
    return None

def display_chat_history():
    for message in st.session_state.chat_history:
        is_user = message["role"] == "user"
        display_chat_message(message, is_user)

def file_upload_section():
    st.sidebar.header("📎 Additional Context")
    
    uploaded_files = st.sidebar.file_uploader(
        "Upload context files (Epic, PRD, etc.)",
        accept_multiple_files=True,
        type=['txt', 'md', 'pdf', 'docx']
    )
    
    context_text = st.sidebar.text_area(
        "Or paste context here:",
        height=100
    )
    
    context = ""
    if uploaded_files:
        for file in uploaded_files:
            try:
                if file.type == "text/plain":
                    content = str(file.read(), "utf-8")
                    context += f"\n--- {file.name} ---\n{content}\n"
            except Exception as e:
                st.sidebar.error(f"Error reading {file.name}: {e}")
    
    if context_text:
        context += f"\n--- Additional Context ---\n{context_text}\n"
    
    return context

def story_sets_sidebar():
    """Render the story sets sidebar"""
    st.sidebar.header("📝 Story Sets")
    
    # Sort options
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("📅 Date", key="sort_date"):
            st.session_state.sidebar_sort_by = 'date'
            st.rerun()
    with col2:
        if st.button("🔤 Name", key="sort_name"):
            st.session_state.sidebar_sort_by = 'name'
            st.rerun()
    
    st.sidebar.markdown(f"*Sorted by: {st.session_state.sidebar_sort_by}*")
    
    # New story set button
    if st.sidebar.button("➕ Create New Story Set", type="primary"):
        st.session_state.selected_story_set_id = None
        st.rerun()
    
    st.sidebar.divider()
    
    # List of story sets
    story_sets = get_sorted_story_sets()
    
    if story_sets:
        for story_set in story_sets:
            with st.sidebar.container():
                # Story set card
                col1, col2 = st.sidebar.columns([4, 1])
                
                with col1:
                    if st.button(
                        f"📂 {story_set['name']}", 
                        key=f"select_{story_set['id']}",
                        use_container_width=True
                    ):
                        st.session_state.selected_story_set_id = story_set['id']
                        st.rerun()
                
                with col2:
                    if st.button("🗑️", key=f"delete_{story_set['id']}", help="Delete story set"):
                        delete_story_set(story_set['id'])
                        if st.session_state.selected_story_set_id == story_set['id']:
                            st.session_state.selected_story_set_id = None
                        st.rerun()
                
                # Story set info
                st.sidebar.caption(f"{len(story_set['stories'])} stories")
                if story_set['estimates']:
                    st.sidebar.caption("✅ Estimated")
                st.sidebar.caption(f"Created: {story_set['created_at'].strftime('%m/%d %H:%M')}")
                
                st.sidebar.divider()
    else:
        st.sidebar.info("No story sets yet. Create your first set!")

def version_control_section():
    st.sidebar.header("🕒 Version History")
    
    if st.session_state.generated_stories:
        versions = list(range(len(st.session_state.generated_stories)))
        selected_version = st.sidebar.selectbox(
            "Select version to view:",
            versions,
            index=len(versions) - 1,
            format_func=lambda x: f"Version {x + 1}"
        )
        
        if st.sidebar.button("Load Selected Version"):
            st.session_state.current_version = selected_version
            st.rerun()
    
    if st.sidebar.button("🔄 New Version"):
        st.session_state.current_version = len(st.session_state.generated_stories)
        st.rerun()
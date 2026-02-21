from sqlalchemy.orm import Session
from models import Message, UserProfile
from llm_service import generate_response
from protocols import match_protocol

def build_prompt(profile_summary, recent_messages, protocol_text):
    chat_history = ""
    for msg in recent_messages:
        role = "User" if msg.is_from_user else "Assistant"
        chat_history += f"{role}: {msg.content}\n"

    prompt = f"""
        USER PROFILE:
        {profile_summary}

        PROTOCOL GUIDANCE:
        {protocol_text}

        RECENT CHAT:
        {chat_history}

        Respond to the last user message naturally.
        """
    return prompt


def handle_chat(db: Session, user_id: int, message_text: str):

    # Save user message
    user_message = Message(user_id=user_id, content=message_text, is_from_user=True)
    db.add(user_message)
    db.commit()

    # Fetch last 12 messages TODO: can improve here
    recent_messages = (
        db.query(Message)
        .filter(Message.user_id == user_id)
        .order_by(Message.created_at.desc())
        .limit(12)
        .all()
    )
    recent_messages = list(reversed(recent_messages))
    print(f"For user: {user_id} recent messages: {recent_messages}")

    # Get profile
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    profile_summary = profile.summary if profile else ""

    # Protocol match
    protocol_text = match_protocol(message_text)

    # Build prompt
    prompt = build_prompt(profile_summary, recent_messages, protocol_text)

    # Call LLM
    assistant_reply = generate_response(prompt)

    # Save assistant message
    assistant_message = Message(user_id=user_id, content=assistant_reply, is_from_user=False)
    db.add(assistant_message)
    db.commit()

    # Count user messages
    # TODO: can store & update counts in redis to avoid such DB calls
    user_message_count = (
        db.query(Message)
        .filter(Message.user_id == user_id, Message.is_from_user == True)
        .count()
    )

    # Update profile every 5 messages
    if user_message_count % 5 == 0:
        update_user_profile(db, user_id)

    return assistant_reply

def update_user_profile(db: Session, user_id: int):
    messages = (
        db.query(Message)
        .filter(Message.user_id == user_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    conversation = ""
    for msg in messages:
        role = "User" if msg.is_from_user else "Assistant"
        conversation += f"{role}: {msg.content}\n"

    summary_prompt = f"""
    Based on the following conversation, create a concise health profile summary.
    Extract:
    - Age (if mentioned)
    - Chronic conditions
    - Allergies
    - Lifestyle habits
    - Preferences

    Keep it structured and under 150 words.

    Conversation:
    {conversation}
    """

    summary = generate_response(summary_prompt)

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    if not profile:
        profile = UserProfile(user_id=user_id, summary=summary)
        db.add(profile)
    else:
        profile.summary = summary

    print(f'Saved summary {profile.summary} for user: {profile.user_id}')
    db.commit()

def get_user_messages(db: Session, user_id: int, limit: int):
    messages = (
            db.query(Message)
            .filter(Message.user_id == user_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
    
    messages.reverse()
    return messages
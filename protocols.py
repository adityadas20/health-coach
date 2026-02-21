PROTOCOLS = {
    "fever": "If user has fever, ask duration, max temperature, and associated symptoms like cough or body pain. Suggest hydration and doctor if temp >102F persists.",
    "stomach": "If stomach pain, ask about vomiting, loose motion, pain location, and food intake history."
}

def match_protocol(message: str):
    message_lower = message.lower()
    for keyword, instruction in PROTOCOLS.items():
        if keyword in message_lower:
            return instruction
    return ""


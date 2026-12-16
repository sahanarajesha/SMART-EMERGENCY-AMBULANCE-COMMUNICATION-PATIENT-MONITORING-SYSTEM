CONDITION_GUIDANCE = {
    "Unconsciousness": {
        "priority": "CRITICAL",
        "steps": [
            "Check whether the scene is safe.",
            "Check responsiveness and normal breathing.",
            "Call emergency medical support immediately.",
            "If not breathing normally, begin CPR if trained and follow emergency dispatcher instructions.",
            "If breathing normally, maintain the airway and monitor breathing.",
            "Do not give food, water or medicine by mouth."
        ]
    },

    "Heart-related emergency": {
        "priority": "CRITICAL",
        "steps": [
            "Stop physical activity and keep the patient at rest.",
            "Call emergency medical support immediately.",
            "Monitor breathing and responsiveness.",
            "Be prepared to start CPR if the patient becomes unresponsive and is not breathing normally.",
            "Do not give medication unless directed by an authorised medical professional."
        ]
    },

    "Seizure / Fits": {
        "priority": "HIGH",
        "steps": [
            "Move dangerous objects away from the patient.",
            "Protect the head with something soft.",
            "Do not restrain the patient's movements.",
            "Do not put anything inside the patient's mouth.",
            "When the seizure stops, check breathing and monitor the patient.",
            "Seek emergency medical help, especially for a first seizure, prolonged seizure or repeated seizures."
        ]
    },

    "Road accident / Injury": {
        "priority": "HIGH",
        "steps": [
            "Ensure the scene is safe before approaching.",
            "Call emergency medical support.",
            "Avoid unnecessary movement, especially if spinal injury is suspected.",
            "Apply firm direct pressure to serious external bleeding if safe to do so.",
            "Monitor breathing and responsiveness.",
            "Do not remove embedded objects."
        ]
    },

    "Low blood sugar suspected": {
        "priority": "HIGH",
        "steps": [
            "Check responsiveness and ability to swallow safely.",
            "If fully awake and able to swallow, follow the approved low-blood-sugar protocol.",
            "Never give food or drink to an unconscious or poorly responsive patient.",
            "Seek medical help and monitor the patient's condition."
        ]
    },

    "Breathing difficulty": {
        "priority": "CRITICAL",
        "steps": [
            "Call emergency medical support immediately.",
            "Help the patient remain in a comfortable breathing position.",
            "Loosen tight clothing around the neck and chest.",
            "Monitor breathing and responsiveness.",
            "Assist with the patient's prescribed emergency medication only if authorised and appropriate."
        ]
    },

    "Burns": {
        "priority": "HIGH",
        "steps": [
            "Move the patient away from the source of the burn if safe.",
            "Cool the burn under cool running water for 20 minutes where available.",
            "Remove jewellery or loose clothing near the burn, but do not remove anything stuck to the skin.",
            "Cover loosely with a clean, non-fluffy dressing.",
            "Do not apply ice, toothpaste, oils or creams."
        ]
    },

    "Poisoning suspected": {
        "priority": "CRITICAL",
        "steps": [
            "Call emergency medical support or a poison information service immediately.",
            "Do not induce vomiting.",
            "Do not give food, drink or home remedies unless instructed by a medical professional.",
            "Keep the container or substance information for medical staff if safe."
        ]
    },

    "Allergic reaction": {
        "priority": "HIGH",
        "steps": [
            "Look for breathing difficulty, swelling of the tongue or throat, or collapse.",
            "Call emergency medical support immediately if severe symptoms occur.",
            "Help the patient use their prescribed adrenaline auto-injector if available and you are authorised to assist.",
            "Monitor breathing and responsiveness."
        ]
    },

    "Other / Unknown": {
        "priority": "HIGH",
        "steps": [
            "Assess responsiveness and normal breathing.",
            "Call emergency medical support when the condition may be serious.",
            "Record the patient's symptoms and vital signs.",
            "Monitor the patient continuously and follow medical direction."
        ]
    }
}


def get_guidance(condition_name):
    return CONDITION_GUIDANCE.get(
        condition_name,
        CONDITION_GUIDANCE["Other / Unknown"]
    )
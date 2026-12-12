import json
from datetime import datetime

import pandas as pd
import streamlit as st

import db

# =========================================================
# HOME EASE - Student Wellbeing Website
# File name: app.py
# Run command: streamlit run app.py
# =========================================================

st.set_page_config(
    page_title="HomeEase | Student Wellbeing",
    page_icon="🌿",
    layout="wide",
)

db.init_db()

# ------------------------- CSS ----------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: linear-gradient(180deg, #fffdfb 0%, #faf7ff 100%);
    color: #2f2540;
}

.block-container {
    max-width: 1120px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #4f347b !important;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.brand {
    color: #4f347b;
    font-weight: 700;
    font-size: 1.5rem;
}

.hero {
    background: linear-gradient(135deg, #f1eafa, #fff6f0);
    border: 1px solid #e8def4;
    border-radius: 26px;
    padding: 3rem;
    margin: 1rem 0 1.5rem 0;
}

.hero h1 {
    font-size: clamp(2.5rem, 5vw, 4rem);
    line-height: 1.1;
}

.hero p {
    color: #5f536f;
    font-size: 1.08rem;
    line-height: 1.8;
    max-width: 750px;
}

.eyebrow {
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #6c4aa1;
    font-size: 0.78rem;
    font-weight: 700;
}

.feature-card, .question-card, .result-card {
    background: white;
    border: 1px solid #e8def4;
    border-radius: 20px;
    padding: 1.5rem;
    margin: 0.5rem 0;
}

.feature-card {
    min-height: 170px;
}

.question-card {
    padding: 1.8rem;
    margin: 1.2rem 0;
}

.result-card {
    background: linear-gradient(135deg, #f2edfa, #fff8f1);
    padding: 1.8rem;
    margin: 1rem 0;
}

.result-level {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    color: #4f347b;
    font-weight: 700;
}

.muted {
    color: #746a80;
    line-height: 1.7;
}

.pill {
    display: inline-block;
    background: #f2edfa;
    color: #4f347b;
    border-radius: 20px;
    padding: 0.35rem 0.8rem;
    font-size: 0.8rem;
    font-weight: 700;
}

div.stButton > button {
    border-radius: 12px;
    min-height: 2.7rem;
    font-weight: 600;
    border-color: #6c4aa1;
}

div.stButton > button[kind="primary"] {
    background: #6c4aa1;
    color: white;
}

div.stButton > button[kind="primary"]:hover {
    background: #4f347b;
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e8def4;
    padding: 1rem;
    border-radius: 18px;
}

[data-testid="stMetricValue"] {
    color: #4f347b;
}

.footer {
    border-top: 1px solid #ece5f3;
    margin-top: 3rem;
    padding-top: 1.2rem;
    color: #82768f;
    font-size: 0.85rem;
    text-align: center;
}

@media (max-width: 640px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .hero { padding: 1.5rem; }
    .result-level { font-size: 1.7rem; }
}
</style>
""", unsafe_allow_html=True)


# -------------------- QUESTIONNAIRE -----------------------

QUESTIONS = [
    {
        "text": "How strongly do you miss your family or people at home?",
        "category": "Family and home",
        "reverse": False,
    },
    {
        "text": "How strongly do you feel lonely in your current living environment?",
        "category": "Emotional wellbeing",
        "reverse": False,
    },
    {
        "text": "How difficult does it feel to adjust to hostel or PG life?",
        "category": "Adjustment",
        "reverse": False,
    },
    {
        "text": "How connected do you feel to other students around you?",
        "category": "Social connection",
        "reverse": True,
    },
    {
        "text": "How comfortable do you feel asking someone for emotional support?",
        "category": "Support",
        "reverse": True,
    },
    {
        "text": "How strongly do you wish you could return home?",
        "category": "Family and home",
        "reverse": False,
    },
    {
        "text": "How strongly do you feel that you belong in your current environment?",
        "category": "Belonging",
        "reverse": True,
    },
    {
        "text": "How strongly do you think about home while studying?",
        "category": "Study and adjustment",
        "reverse": False,
    },
]

OPTIONS = [
    "1 — Not at all",
    "2 — A little",
    "3 — Moderately",
    "4 — Quite a lot",
    "5 — Extremely",
]

# Change these to your real hostel names.
HOSTELS = ["Boys Hostel A", "Boys Hostel B", "Girls Hostel A",
           "Girls Hostel B", "PG / Off-campus"]
YEARS = ["1st year", "2nd year", "3rd year", "4th year", "Postgraduate"]
INTERESTS = [
    "Music", "Cricket", "Football", "Badminton", "Gym & fitness", "Reading",
    "Movies & series", "Gaming", "Coding", "Photography", "Art & drawing",
    "Dance", "Cooking", "Travel & trekking", "Volunteering", "Writing",
]
LEVELS = ["Low", "Moderate", "High"]
STATUSES = ["New", "Contacted", "Resolved"]
SUPPORT_TARGETS = ["Hostel warden", "College counsellor"]



# --------------------- SESSION STATE ----------------------

def initialize_state():
    defaults = {
        "page": "Home",
        "display_name": "",
        "question_index": 0,
        "answers": {},
        "assessment_complete": False,
        "last_score": None,
        "student_id": None,
        "student_name": "",
        "warden": None,
        "must_change_pw": False,
        "reset_target": None,
        "reset_temp": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_state()


# --------------------- SCORE CALCULATION ------------------

def calculate_score():
    """Calculate the mean score using all eight saved answers."""

    answers = st.session_state.answers

    # Do not calculate a score if even one answer is missing.
    if not all(i in answers for i in range(len(QUESTIONS))):
        return None

    scores = []

    for i, question in enumerate(QUESTIONS):
        try:
            answer = int(answers[i])
        except (ValueError, TypeError, KeyError):
            return None

        if answer not in [1, 2, 3, 4, 5]:
            return None

        # Reverse-score positively worded items.
        if question["reverse"]:
            answer = 6 - answer

        scores.append(answer)

    if len(scores) != len(QUESTIONS):
        return None

    return sum(scores) / len(scores)


def get_result(score):
    """Return the indicator and advice matching the average score."""

    if score < 2.5:
        return {
            "level": "Low",
            "icon": "🌿",
            "message": (
                "Your responses indicate relatively fewer "
                "homesickness-related difficulties in this check-in."
            ),
            "tips": [
                "Maintain a regular sleep and study routine.",
                "Keep in touch with family at a frequency that feels right for you.",
                "Continue participating in hobbies and social activities.",
                "Build positive routines in your hostel or PG.",
            ],
        }

    elif score < 3.7:
        return {
            "level": "Moderate",
            "icon": "💛",
            "message": (
                "Your responses indicate some homesickness-related "
                "or adjustment difficulties. Small, consistent "
                "changes may help you feel more settled."
            ),
            "tips": [
                "Schedule a comfortable time to talk with family or friends.",
                "Try one activity with classmates or hostel residents this week.",
                "Break study tasks into smaller steps and include regular breaks.",
                "Create a comfortable routine that includes something you enjoy.",
            ],
        }

    else:
        return {
            "level": "High",
            "icon": "💜",
            "message": (
                "Your responses indicate stronger homesickness-related "
                "difficulties in this check-in. Consider reaching out "
                "for support, especially if these feelings affect daily life."
            ),
            "tips": [
                "Speak with someone you trust about how you have been feeling.",
                "Consider contacting your college counsellor or student support service.",
                "Create a manageable daily plan with meals, rest, study and one supportive activity.",
                "Stay connected with supportive people rather than handling everything alone.",
            ],
        }


# --------------------- HELPER FUNCTIONS -------------------

def save_current_answer():
    """Save the current radio selection before navigation."""

    index = st.session_state.question_index
    selected = st.session_state.get(f"response_{index}")

    if selected in OPTIONS:
        st.session_state.answers[index] = OPTIONS.index(selected) + 1


def start_new_assessment():
    """Clear old answers and start a fresh assessment."""

    for i in range(len(QUESTIONS)):
        st.session_state.pop(f"response_{i}", None)

    st.session_state.answers = {}
    st.session_state.question_index = 0
    st.session_state.assessment_complete = False
    st.session_state.last_score = None
    st.session_state.page = "Assessment"


def category_scores(answers):
    """Average scored value per category, from a list of 8 raw answers."""
    cats = {}
    for i, q in enumerate(QUESTIONS):
        a = answers[i]
        a = 6 - a if q["reverse"] else a
        cats.setdefault(q["category"], []).append(a)
    return {k: round(sum(v) / len(v), 2) for k, v in cats.items()}


def profile_form_fields(d=None):
    """Shared fields for the register form and the profile form."""
    d = d or {}
    c1, c2 = st.columns(2)
    full_name = c1.text_input("Full name", value=d.get("full_name", ""))
    display_name = c2.text_input(
        "Display name (shown to other students)",
        value=d.get("display_name", ""),
    )
    hostel = c1.selectbox(
        "Hostel / residence", HOSTELS,
        index=HOSTELS.index(d["hostel"]) if d.get("hostel") in HOSTELS else 0,
    )
    year = c2.selectbox(
        "Year", YEARS,
        index=YEARS.index(d["year"]) if d.get("year") in YEARS else 0,
    )
    home_state = st.text_input(
        "Home state / city", value=d.get("home_state", "")
    )
    interests = st.multiselect(
        "Your interests", INTERESTS,
        default=[i for i in d.get("interests", "").split("|") if i in INTERESTS],
    )

    st.markdown("**Your privacy choices** (you can change these any time)")
    open_to_connect = st.checkbox(
        "Let students with similar interests see my display name, interests "
        "and hostel",
        value=bool(d.get("open_to_connect", 0)),
    )
    contact = st.text_input(
        "How should matched students contact you? (optional, e.g. Instagram handle)",
        value=d.get("contact", ""),
    )
    share_with_warden = st.checkbox(
        "Let my hostel warden see my name and check-in results, so they can support me",
        value=bool(d.get("share_with_warden", 0)),
    )
    return {
        "full_name": full_name, "display_name": display_name,
        "hostel": hostel, "year": year, "home_state": home_state,
        "interests": interests, "contact": contact,
        "share_with_warden": share_with_warden,
        "open_to_connect": open_to_connect,
    }


def days_since_last_checkin():
    """Days since the signed-in student's last check-in, or None if never."""
    sid = st.session_state.student_id
    if not sid:
        return None
    history = db.get_history(sid)
    if not history:
        return None
    last = datetime.fromisoformat(history[-1]["created_at"])
    return (datetime.now() - last).days


def support_request_form(key_prefix):
    """Form that lets a signed-in student ask for support."""
    with st.form(f"support_form_{key_prefix}"):
        preferred = st.radio(
            "Who would you like to hear from?",
            SUPPORT_TARGETS,
            horizontal=True,
        )
        message = st.text_area(
            "Anything you would like them to know? (optional)",
            max_chars=500,
        )
        anonymous = st.checkbox(
            "Keep my name hidden (they will only see my hostel and year)"
        )
        sent = st.form_submit_button("Send request", type="primary")

    if sent:
        db.create_support_request(
            st.session_state.student_id, preferred, message, anonymous
        )
        st.success(
            "Your request has been sent. Someone will reach out to you soon. "
            "You are not alone."
        )


def my_requests_panel():
    """Shows the student the status of their own support requests."""
    reqs = db.get_student_requests(st.session_state.student_id)
    if not reqs:
        return
    labels = {
        "New": ("🕐", "Sent, waiting to be seen"),
        "Contacted": ("💬", "Someone has reached out"),
        "Resolved": ("✅", "Marked as resolved"),
    }
    st.markdown("**Your support requests**")
    for r in reqs:
        icon, text = labels.get(r["status"], ("", r["status"]))
        st.write(f"{icon} {r['created_at'][:10]} · {r['preferred']} · {text}")


# ---------------------- SIDEBAR NAVIGATION ----------------

with st.sidebar:
    st.markdown('<div class="brand">🌿 HomeEase</div>', unsafe_allow_html=True)

    if st.session_state.student_id:
        st.caption(f"Signed in as **{st.session_state.student_name}**")
    else:
        st.caption("Not signed in")

    pages = ["Home", "Account", "Introduction", "Assessment",
             "My Dashboard", "Connect", "About", "Warden"]
    labels = {"Account": "Account / Sign in", "Warden": "Warden Portal"}

    for p in pages:
        if st.button(
            labels.get(p, p),
            key=f"nav_{p}",
            use_container_width=True,
            type="primary" if st.session_state.page == p else "secondary",
        ):
            st.session_state.page = p
            st.rerun()

    if st.session_state.student_id:
        st.divider()
        if st.button("Sign out", use_container_width=True):
            st.session_state.student_id = None
            st.session_state.student_name = ""
            st.session_state.must_change_pw = False
            st.session_state.answers = {}
            st.session_state.page = "Home"
            st.rerun()


# =========================================================
# HOME PAGE
# =========================================================

# If staff reset this student's password, they must choose a new one first.
if st.session_state.student_id and st.session_state.must_change_pw:
    st.markdown('<div class="eyebrow">One quick step</div>', unsafe_allow_html=True)
    st.title("Choose a new password")
    st.info(
        "Your password was reset by staff. Please enter the temporary "
        "password you were given, then choose a new one."
    )
    with st.form("force_pw_form"):
        f_old = st.text_input("Temporary password", type="password")
        f_new = st.text_input("New password (min 6 characters)", type="password")
        f_new2 = st.text_input("Repeat new password", type="password")
        f_go = st.form_submit_button("Save new password", type="primary")

    if f_go:
        if len(f_new) < 6:
            st.error("New password must be at least 6 characters.")
        elif f_new != f_new2:
            st.error("The two new passwords do not match.")
        elif f_new == f_old:
            st.error("Please choose a password different from the temporary one.")
        elif db.change_student_password(st.session_state.student_id, f_old, f_new):
            st.session_state.must_change_pw = False
            st.session_state.page = "Home"
            st.rerun()
        else:
            st.error("The temporary password is not correct.")
    st.stop()


if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">A gentle check-in for student life</div>
        <h1>Feel at home,<br>even when you are away.</h1>
        <p>
            Moving away for college can bring new opportunities and difficult
            feelings. HomeEase helps you reflect on homesickness, explore
            practical coping steps, and find encouragement as you settle
            into a new environment.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("A little space for how you feel")
        st.write(
            "You do not have to figure everything out at once. Start with "
            "a short self-reflection check-in and receive suggestions based "
            "on your responses."
        )

        if st.button("Start your check-in →", type="primary"):
            st.session_state.page = "Introduction"
            st.rerun()

    with right:
        st.markdown("""
        <div class="feature-card">
            <div class="eyebrow">Your HomeEase journey</div>
            <h3>Reflect. Connect. Find support.</h3>
            <p class="muted">
                <b>Reflect:</b> Notice how you have been feeling.<br><br>
                <b>Connect:</b> Think about relationships and routines
                that help you feel grounded.<br><br>
                <b>Find support:</b> Explore practical next steps.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <h3>🌱 Reflect</h3>
            <p class="muted">
                Answer eight short questions about your adjustment experience.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
            <h3>🤝 Connect</h3>
            <p class="muted">
                Meet students who share your interests and feel less alone.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
            <h3>💜 Take a next step</h3>
            <p class="muted">
                Receive suggestions based on your Low, Moderate, or High indicator.
            </p>
        </div>
        """, unsafe_allow_html=True)

    if st.session_state.student_id:
        days = days_since_last_checkin()
        if days is None:
            st.info("You have not done a check-in yet. It only takes 2–3 minutes.")
        elif days >= 7:
            st.info(
                f"It has been {days} days since your last check-in. "
                "A weekly check-in helps you see how you are settling in."
            )
        if days is None or days >= 7:
            if st.button("Take a check-in now →", type="primary", key="home_checkin"):
                start_new_assessment()
                st.rerun()

    st.write("")
    st.subheader("Welcome to HomeEase")

    name = st.text_input(
        "What should we call you? (optional)",
        value=st.session_state.display_name,
        placeholder="Enter a display name",
        key="home_display_name",
    )

    if st.button("Save display name"):
        st.session_state.display_name = name.strip()
        st.success("Display name saved for this session.")


# =========================================================
# INTRODUCTION PAGE
# =========================================================

elif st.session_state.page == "Introduction":

    st.markdown(
        '<div class="eyebrow">Before you begin</div>',
        unsafe_allow_html=True,
    )

    st.title("A check-in, just for you")

    st.write(
        "This short assessment asks about missing home, loneliness, "
        "adjustment, social connection, and belonging. There are no right "
        "or wrong answers. Choose the option that best describes how you "
        "have been feeling recently."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <h3>⏱️ 2–3 minutes</h3>
            <p class="muted">Eight brief questions.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
            <h3>🔒 Your choices</h3>
            <p class="muted">You decide whether wardens or other students can see your details.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
            <h3>💜 No judgement</h3>
            <p class="muted">Your result is a reflection aid, not a diagnosis.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("How to answer")
    st.write("Use the 1–5 scale, from **Not at all** to **Extremely**.")

    st.info(
        "Questions about connection, support, and belonging are scored "
        "in the opposite direction so that the final average consistently "
        "reflects homesickness-related difficulty."
    )

    if st.button("Begin assessment →", type="primary"):
        start_new_assessment()
        st.rerun()


# =========================================================
# ASSESSMENT PAGE
# =========================================================

elif st.session_state.page == "Assessment":

    # Login guard: students must be signed in so results can be saved.
    if not st.session_state.student_id:
        st.title("Please sign in first")
        st.info("Create an account or sign in so your check-ins can be saved.")
        if st.button("Go to Account", type="primary"):
            st.session_state.page = "Account"
            st.rerun()
        st.stop()

    st.markdown(
        '<div class="eyebrow">Your personal check-in</div>',
        unsafe_allow_html=True,
    )

    st.title("Homesickness Assessment")
    st.write("Answer based on how you have been feeling recently.")

    current_index = st.session_state.question_index
    total_questions = len(QUESTIONS)

    # Keep the question index within valid bounds.
    if current_index < 0 or current_index >= total_questions:
        current_index = 0
        st.session_state.question_index = 0

    st.progress((current_index + 1) / total_questions)
    st.caption(f"Question {current_index + 1} of {total_questions}")

    question = QUESTIONS[current_index]

    st.markdown(
        f"""
        <div class="question-card">
            <span class="pill">{question["category"]}</span>
            <h3 style="margin-top:1rem;">{question["text"]}</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Restore the saved answer if the user goes back.
    previous_answer = st.session_state.answers.get(current_index)

    default_index = (
        previous_answer - 1
        if previous_answer in [1, 2, 3, 4, 5]
        else None
    )

    st.radio(
        "Choose one response:",
        OPTIONS,
        index=default_index,
        key=f"response_{current_index}",
    )

    back_col, empty_col, next_col = st.columns([1, 2, 1])

    with back_col:
        if current_index > 0:
            if st.button("← Previous", use_container_width=True):
                save_current_answer()
                st.session_state.question_index -= 1
                st.rerun()

    with next_col:
        final_question = current_index == total_questions - 1

        button_text = (
            "See my results →"
            if final_question
            else "Next →"
        )

        if st.button(
            button_text,
            type="primary",
            use_container_width=True,
        ):
            # Save the current answer first.
            save_current_answer()

            if not final_question:
                st.session_state.question_index += 1
                st.rerun()

            else:
                # Recalculate only after all eight answers are saved.
                score = calculate_score()

                if score is None:
                    st.error(
                        "Some answers are missing. Please review all "
                        "eight questions before viewing your results."
                    )
                else:
                    st.session_state.last_score = score
                    st.session_state.assessment_complete = True
                    db.save_assessment(
                        st.session_state.student_id,
                        score,
                        get_result(score)["level"],
                        [st.session_state.answers[i] for i in range(len(QUESTIONS))],
                    )
                    st.session_state.page = "Results"
                    st.rerun()

    st.caption("You can use Previous to review your answers.")


# =========================================================
# RESULTS PAGE
# =========================================================

elif st.session_state.page == "Results":

    st.markdown(
        '<div class="eyebrow">Your check-in summary</div>',
        unsafe_allow_html=True,
    )

    st.title("Your HomeEase Results")

    # Calculate the score from the actual saved answers.
    score = calculate_score()

    if score is None:

        st.warning(
            "Your assessment is incomplete, so an average score "
            "cannot be calculated yet."
        )

        if st.button("Continue assessment", type="primary"):
            st.session_state.question_index = min(
                st.session_state.question_index,
                len(QUESTIONS) - 1,
            )
            st.session_state.page = "Assessment"
            st.rerun()

    else:

        result = get_result(score)
        st.session_state.last_score = score

        # Show the homesickness indicator.
        st.markdown(
            f"""
            <div class="result-card">
                <div class="eyebrow">Your current indicator</div>
                <div class="result-level">
                    {result["icon"]} {result["level"]}
                </div>
                <p class="muted">{result["message"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        score_col, indicator_col = st.columns(2)

        with score_col:
            st.metric(
                label="Average Score",
                value=f"{score:.2f} / 5.00",
                help=(
                    "Average of all eight answers after reverse-scoring "
                    "the connection, support, and belonging questions."
                ),
            )

        with indicator_col:
            st.metric(
                label="Homesickness Indicator",
                value=result["level"],
            )

        st.subheader("How to understand your result")

        st.write(
            "The average is calculated from all eight answers. The three "
            "positively worded questions about connection, support, and "
            "belonging are reverse-scored. A higher score indicates more "
            "homesickness-related difficulty in this prototype."
        )

        st.subheader("Suggestions for you")

        for tip in result["tips"]:
            st.markdown(f"- {tip}")

        if result["level"] == "High":
            st.warning(
                "If you feel overwhelmed, please talk to your warden, a counsellor "
                "or someone you trust. In India, Tele-MANAS (14416) offers free "
                "24/7 mental health support. Please verify the number before "
                "publishing."
            )

        st.subheader("Would you like some support?")
        st.write(
            "You can send a private request and someone will reach out to you. "
            "It is completely optional."
        )
        with st.expander("Request support", expanded=(result["level"] == "High")):
            support_request_form("results")

        # Optional transparency: show each saved answer and scored value.
        with st.expander("View your answer summary"):

            rows = []

            for i, question in enumerate(QUESTIONS):
                raw_answer = st.session_state.answers.get(i)

                if raw_answer is None:
                    adjusted_answer = "—"
                    answer_label = "Not answered"
                else:
                    adjusted_answer = (
                        6 - raw_answer
                        if question["reverse"]
                        else raw_answer
                    )
                    answer_label = OPTIONS[raw_answer - 1]

                rows.append({
                    "Question": f"{i + 1}. {question['text']}",
                    "Your answer": answer_label,
                    "Scored value": adjusted_answer,
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
            )

        st.caption(
            "This is a self-reflection prototype, not a validated screening "
            "instrument or clinical diagnosis. If distress persists or affects "
            "daily life, consider speaking with a trusted person or college counsellor."
        )

        left, right = st.columns(2)

        with left:
            if st.button(
                "Retake assessment",
                type="primary",
                use_container_width=True,
            ):
                start_new_assessment()
                st.rerun()

        with right:
            if st.button("Back to Home", use_container_width=True):
                st.session_state.page = "Home"
                st.rerun()


# =========================================================
# ABOUT PAGE
# =========================================================

elif st.session_state.page == "About":

    st.markdown(
        '<div class="eyebrow">About the project</div>',
        unsafe_allow_html=True,
    )

    st.title("Wellbeing first, informed by research")

    st.write(
        "HomeEase is a student wellbeing website concept designed to "
        "encourage reflection on homesickness and adjustment to living "
        "away from home."
    )

    st.subheader("What HomeEase offers")

    st.markdown("""
    - A brief self-reflection questionnaire.
    - A numerical average score and Low, Moderate, or High indicator.
    - Practical suggestions tailored to the result.
    - A personal dashboard to track your progress over time.
    - A way to connect with students who share your interests.
    - Hostel-level insights for wardens, so they can support students better.
    - A private way to request support from your warden or counsellor.
    """)

    st.subheader("Important limitations")

    st.write(
        "This version is a demonstration prototype. It does not use a "
        "machine-learning model and does not provide a medical diagnosis. "
        "The questionnaire and score bands are provisional and should be "
        "validated before research or real-world screening use."
    )

    st.subheader("Privacy")

    st.write(
        "Your check-ins are saved in the HomeEase database against your account. "
        "Your hostel warden sees only anonymous hostel-level statistics unless "
        "you choose to share your name and results. Other students only see "
        "your display name and interests if you opt in."
    )


# =========================================================
# ACCOUNT PAGE
# =========================================================

elif st.session_state.page == "Account":

    st.markdown('<div class="eyebrow">Your account</div>', unsafe_allow_html=True)

    if st.session_state.student_id:
        st.title("Profile & privacy")
        student = db.get_student(st.session_state.student_id)

        with st.form("profile_form"):
            data = profile_form_fields(student)
            saved = st.form_submit_button("Save changes", type="primary")

        if saved:
            if not data["full_name"].strip():
                st.error("Full name cannot be empty.")
            else:
                db.update_profile(st.session_state.student_id, data)
                st.session_state.student_name = (
                    data["display_name"].strip() or data["full_name"].split()[0]
                )
                st.success("Profile updated.")

        st.divider()
        with st.expander("Change my password"):
            with st.form("student_pw_form"):
                s_old = st.text_input("Current password", type="password")
                s_new = st.text_input("New password (min 6 characters)", type="password")
                s_new2 = st.text_input("Repeat new password", type="password")
                s_go = st.form_submit_button("Change password", type="primary")
            if s_go:
                if len(s_new) < 6:
                    st.error("New password must be at least 6 characters.")
                elif s_new != s_new2:
                    st.error("The two new passwords do not match.")
                elif db.change_student_password(st.session_state.student_id, s_old, s_new):
                    st.success("Password changed.")
                else:
                    st.error("Current password is incorrect.")

    else:
        st.title("Welcome to HomeEase")
        tab_login, tab_register = st.tabs(["Sign in", "Register"])

        with tab_login:
            with st.form("login_form"):
                login_email = st.text_input("Email")
                login_pw = st.text_input("Password", type="password")
                go = st.form_submit_button("Sign in", type="primary")

            st.caption(
                "Forgot your password? Ask your hostel warden or the college "
                "counsellor to reset it for you. They will give you a temporary "
                "password to sign in with."
            )

            if go:
                student = db.login(login_email, login_pw)
                if student:
                    st.session_state.student_id = student["id"]
                    st.session_state.student_name = (
                        student["display_name"] or student["full_name"].split()[0]
                    )
                    st.session_state.must_change_pw = bool(
                        student.get("must_change_password")
                    )
                    st.session_state.page = "Home"
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")

        with tab_register:
            with st.form("register_form"):
                reg_email = st.text_input("College email")
                reg_pw = st.text_input("Password (min 6 characters)", type="password")
                data = profile_form_fields()
                agree = st.checkbox(
                    "I understand HomeEase is a self-reflection tool, not a "
                    "medical diagnosis, and that my hostel warden receives "
                    "anonymous hostel-level statistics."
                )
                submit = st.form_submit_button("Create account", type="primary")

            if submit:
                if not (reg_email and "@" in reg_email):
                    st.error("Please enter a valid email.")
                elif len(reg_pw) < 6:
                    st.error("Password must be at least 6 characters.")
                elif not data["full_name"].strip():
                    st.error("Please enter your full name.")
                elif not agree:
                    st.error("Please tick the agreement box to continue.")
                else:
                    new_id = db.register_student(reg_email, reg_pw, data)
                    if new_id is None:
                        st.error("That email is already registered. Try signing in.")
                    else:
                        st.session_state.student_id = new_id
                        st.session_state.student_name = (
                            data["display_name"].strip()
                            or data["full_name"].split()[0]
                        )
                        st.session_state.page = "Introduction"
                        st.rerun()


# =========================================================
# MY DASHBOARD PAGE
# =========================================================

elif st.session_state.page == "My Dashboard":

    st.markdown('<div class="eyebrow">Your progress</div>', unsafe_allow_html=True)
    st.title("My Dashboard")

    if not st.session_state.student_id:
        st.info("Please sign in to see your dashboard.")
        if st.button("Go to Account", type="primary"):
            st.session_state.page = "Account"
            st.rerun()
    else:
        history = db.get_history(st.session_state.student_id)

        if not history:
            st.info("You haven't completed a check-in yet.")
            if st.button("Take your first check-in →", type="primary"):
                start_new_assessment()
                st.rerun()
        else:
            latest = history[-1]
            result = get_result(latest["score"])

            days = days_since_last_checkin()
            if days is not None and days >= 7:
                st.info(
                    f"It has been {days} days since your last check-in. "
                    "Take a new one to keep your progress graph up to date."
                )

            m1, m2, m3 = st.columns(3)
            m1.metric("Latest score", f"{latest['score']:.2f} / 5")
            m2.metric("Indicator", f"{result['icon']} {latest['level']}")
            if len(history) > 1:
                change = latest["score"] - history[-2]["score"]
                m3.metric("Change since last", f"{change:+.2f}",
                          delta=f"{change:+.2f}", delta_color="inverse")
            else:
                m3.metric("Check-ins done", len(history))

            st.subheader("Your score over time")
            hist_df = pd.DataFrame(history)
            hist_df["Date"] = pd.to_datetime(hist_df["created_at"])
            st.line_chart(hist_df.set_index("Date")["score"])
            st.caption("Lower is better: a falling line means you're settling in.")

            st.subheader("What's affecting you most")
            cat = category_scores(json.loads(latest["answers"]))
            st.bar_chart(pd.Series(cat, name="Difficulty (1-5)"))

            st.subheader("Suggestions for you")
            for tip in result["tips"]:
                st.markdown(f"- {tip}")

            st.subheader("Need someone to talk to?")
            with st.expander("Request support", expanded=(latest["level"] == "High")):
                support_request_form("dashboard")
            my_requests_panel()

            if st.button("Take a new check-in", type="primary"):
                start_new_assessment()
                st.rerun()


# =========================================================
# CONNECT PAGE
# =========================================================

elif st.session_state.page == "Connect":

    st.markdown('<div class="eyebrow">You are not alone</div>', unsafe_allow_html=True)
    st.title("Students like you")

    if not st.session_state.student_id:
        st.info("Please sign in to find students with shared interests.")
        if st.button("Go to Account", type="primary"):
            st.session_state.page = "Account"
            st.rerun()
    else:
        me = db.get_student(st.session_state.student_id)

        if not me["interests"]:
            st.info("Add some interests to your profile to get matches.")
        elif not me["open_to_connect"]:
            st.info("You've chosen not to be visible to other students. "
                    "Turn this on in your profile to see and be seen.")
        else:
            matches = db.find_matches(st.session_state.student_id)
            if not matches:
                st.info("No matches yet. More students will join soon!")
            else:
                st.write(f"Found **{len(matches)}** students who share your interests.")
                for m in matches:
                    with st.container(border=True):
                        st.markdown(f"### {m['name']}")
                        st.caption(f"{m['year']} · {m['hostel']} · {m['home_state']}")
                        st.markdown(
                            " ".join(f'<span class="pill">{i}</span>' for i in m["shared"]),
                            unsafe_allow_html=True,
                        )
                        if m["same_state"]:
                            st.markdown("🏡 From the same home state as you!")
                        if m["contact"]:
                            st.markdown(f"📬 Reach out: **{m['contact']}**")


# =========================================================
# WARDEN PAGE
# =========================================================

elif st.session_state.page == "Warden":

    st.markdown('<div class="eyebrow">Staff only</div>', unsafe_allow_html=True)
    st.title("Warden Dashboard")

    warden = st.session_state.warden

    if not warden:
        st.write("Sign in with the username and password given to you.")
        with st.form("warden_login_form"):
            w_user = st.text_input("Username")
            w_pw = st.text_input("Password", type="password")
            w_go = st.form_submit_button("Sign in", type="primary")

        if w_go:
            found = db.warden_login(w_user, w_pw)
            if found:
                st.session_state.warden = found
                st.rerun()
            else:
                st.error("Incorrect username or password.")

    else:
        # "ALL" = counsellor/admin who can see every hostel.
        is_admin = warden["hostel"] == "ALL"

        top_l, top_r = st.columns([3, 1])
        top_l.caption(
            f"Signed in as **{warden['name']}** · "
            f"{'All hostels' if is_admin else warden['hostel']}"
        )
        if top_r.button("Sign out", key="warden_signout", use_container_width=True):
            st.session_state.warden = None
            st.rerun()

        if is_admin:
            choice = st.selectbox("Hostel", ["All hostels"] + HOSTELS)
            hostel_scope = None if choice == "All hostels" else choice
        else:
            hostel_scope = warden["hostel"]

        # A hostel warden only sees requests addressed to the warden.
        # The counsellor (admin) sees every request.
        req_pref = None if is_admin else "Hostel warden"
        reqs = db.warden_requests(hostel_scope, req_pref)
        new_n = sum(1 for r in reqs if r["status"] == "New")

        df = pd.DataFrame(db.warden_latest(hostel_scope))
        trend = pd.DataFrame(db.warden_trend(hostel_scope))

        tab_over, tab_req, tab_reset, tab_rep = st.tabs([
            "Overview",
            f"Support requests ({new_n} new)",
            "Reset student password",
            "Reports & account",
        ])

        # ---------------- OVERVIEW ----------------
        with tab_over:
            if df.empty:
                st.info("No check-ins have been submitted yet for this hostel.")
            else:
                total = db.count_students(hostel_scope)
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Registered", total)
                m2.metric("Checked in", len(df))
                m3.metric("High", int((df["level"] == "High").sum()))
                m4.metric("Average score", f"{df['score'].mean():.2f}")

                st.subheader("Homesickness levels")
                counts = (df.groupby(["hostel", "level"]).size()
                            .unstack(fill_value=0)
                            .reindex(columns=LEVELS, fill_value=0))
                st.bar_chart(counts)

                st.subheader("Average score over time")
                if len(trend):
                    trend["date"] = pd.to_datetime(trend["created_at"]).dt.date
                    st.line_chart(trend.groupby("date")["score"].mean())

                if reqs:
                    st.subheader("Support requests by status")
                    status_counts = (pd.Series([r["status"] for r in reqs])
                                       .value_counts()
                                       .reindex(STATUSES, fill_value=0))
                    st.bar_chart(status_counts)

                st.subheader("Suggested hostel-level actions")
                any_flag = False
                for hostel, g in df.groupby("hostel"):
                    high_pct = (g["level"] == "High").mean()
                    elevated = (g["level"] != "Low").mean()
                    if high_pct >= 0.25:
                        any_flag = True
                        st.warning(
                            f"**{hostel}**: {high_pct:.0%} of students are in the High band. "
                            "Consider a warden check-in round, an informal common-room "
                            "evening, and informing the college counsellor."
                        )
                    elif elevated >= 0.5:
                        any_flag = True
                        st.info(
                            f"**{hostel}**: {elevated:.0%} show Moderate or High levels. "
                            "Group activities (sports night, movie night, regional food "
                            "evening) may help students bond."
                        )
                if not any_flag:
                    st.success("No hostel currently crosses the attention thresholds.")

                st.subheader("Students who chose to share their results")
                named = df[(df["share_with_warden"] == 1) & (df["level"] != "Low")]
                named = named.sort_values("score", ascending=False)
                if named.empty:
                    st.write("No consenting students currently need attention.")
                else:
                    st.dataframe(
                        named[["full_name", "hostel", "year", "level", "score", "created_at"]]
                        .rename(columns={"full_name": "Name", "hostel": "Hostel",
                                         "year": "Year", "level": "Level",
                                         "score": "Score", "created_at": "Last check-in"})
                        .round({"Score": 2}),
                        use_container_width=True, hide_index=True,
                    )
                st.caption("Scores are a self-reflection aid, not a diagnosis. "
                           "Approach students with care and privacy.")

        # ---------------- SUPPORT REQUESTS ----------------
        with tab_req:
            st.write(
                "Students send these requests themselves. Please reach out "
                "kindly and privately. Notes are visible to staff only, never "
                "to students."
            )
            show = st.radio(
                "Show",
                ["Open (New + Contacted)", "New", "Contacted", "Resolved", "All"],
                horizontal=True,
            )

            if show.startswith("Open"):
                shown = [r for r in reqs if r["status"] != "Resolved"]
            elif show == "All":
                shown = reqs
            else:
                shown = [r for r in reqs if r["status"] == show]

            if not shown:
                st.info("No requests to show here.")

            for r in shown:
                with st.container(border=True):
                    st.markdown(f"**{r['display']}** · {r['year']} · {r['hostel']}")
                    st.caption(
                        f"Sent {r['created_at']} · Addressed to: {r['preferred']} · "
                        f"Latest check-in level: {r['level'] or 'n/a'}"
                    )
                    if r["message"]:
                        st.write(f"“{r['message']}”")

                    c1, c2 = st.columns([1, 2])
                    new_status = c1.selectbox(
                        "Status", STATUSES,
                        index=STATUSES.index(r["status"]) if r["status"] in STATUSES else 0,
                        key=f"req_status_{r['id']}",
                    )
                    new_note = c2.text_input(
                        "Private note",
                        value=r["note"] or "",
                        key=f"req_note_{r['id']}",
                    )
                    if st.button("Save", key=f"req_save_{r['id']}"):
                        db.update_request(r["id"], new_status, new_note)
                        st.success("Saved. Refresh the tab to re-sort the list.")

        # ---------------- RESET STUDENT PASSWORD ----------------
        with tab_reset:
            st.write(
                "Use this when a student has forgotten their password. "
                "**Please confirm who they are first**, for example in person "
                "with their college ID. You will get a temporary password to "
                "give them privately. They must change it when they sign in."
            )
            # Hostel wardens can only reset students of their own hostel.
            reset_scope = None if is_admin else warden["hostel"]

            with st.form("reset_lookup_form"):
                lookup_email = st.text_input("Student's email address")
                look = st.form_submit_button("Find student")

            if look:
                st.session_state.reset_temp = None
                st.session_state.reset_target = db.find_student_for_reset(
                    lookup_email, reset_scope
                )
                if st.session_state.reset_target is None:
                    st.error(
                        "No student found with that email"
                        + ("" if is_admin else " in your hostel")
                        + "."
                    )

            target = st.session_state.reset_target
            if target:
                with st.container(border=True):
                    st.markdown(f"**{target['full_name']}**")
                    st.caption(f"{target['email']} · {target['year']} · {target['hostel']}")

                    if st.button("Generate temporary password", type="primary"):
                        temp = db.generate_temp_password()
                        ok = db.reset_student_password(
                            target["id"], temp, warden["id"], warden["hostel"]
                        )
                        if ok:
                            st.session_state.reset_temp = {
                                "name": target["full_name"], "password": temp
                            }
                        else:
                            st.error("You are not allowed to reset this student.")

            shown = st.session_state.reset_temp
            if shown:
                st.success(f"Temporary password for {shown['name']}:")
                st.code(shown["password"], language=None)
                st.caption(
                    "Give this to the student privately. It is shown only now. "
                    "They will be asked to choose a new password at sign-in."
                )
                if st.button("Done, clear this from the screen"):
                    st.session_state.reset_temp = None
                    st.session_state.reset_target = None
                    st.rerun()

        # ---------------- REPORTS & ACCOUNT ----------------
        with tab_rep:
            st.subheader("Download reports (CSV)")
            st.caption(
                "Reports contain no names, except the list of students who "
                "chose to share their results with the warden."
            )
            stamp = datetime.now().strftime("%Y%m%d")
            scope_name = (hostel_scope or "all_hostels").replace(" ", "_").replace("/", "-")

            if df.empty:
                st.info("No check-in data to download yet.")
            else:
                summary = (df.groupby(["hostel", "level"]).size()
                             .unstack(fill_value=0)
                             .reindex(columns=LEVELS, fill_value=0)
                             .reset_index())
                st.download_button(
                    "⬇ Hostel summary (counts by level)",
                    data=summary.to_csv(index=False).encode("utf-8"),
                    file_name=f"homeease_summary_{scope_name}_{stamp}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

                if len(trend):
                    trend_out = trend.copy()
                    trend_out["date"] = pd.to_datetime(trend_out["created_at"]).dt.date
                    daily = (trend_out.groupby(["date", "hostel"])["score"]
                                      .agg(["count", "mean"]).round(2)
                                      .reset_index()
                                      .rename(columns={"count": "check_ins",
                                                       "mean": "average_score"}))
                    st.download_button(
                        "⬇ Daily average scores",
                        data=daily.to_csv(index=False).encode("utf-8"),
                        file_name=f"homeease_daily_{scope_name}_{stamp}.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

                shared = df[df["share_with_warden"] == 1][
                    ["full_name", "hostel", "year", "level", "score", "created_at"]
                ]
                st.download_button(
                    "⬇ Students who chose to share (named)",
                    data=shared.to_csv(index=False).encode("utf-8"),
                    file_name=f"homeease_shared_students_{scope_name}_{stamp}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            if reqs:
                req_df = pd.DataFrame(reqs)[
                    ["hostel", "year", "preferred", "status", "created_at"]
                ]
                st.download_button(
                    "⬇ Support requests log (no names, no messages)",
                    data=req_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"homeease_requests_{scope_name}_{stamp}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            st.divider()
            with st.expander("Change my password"):
                with st.form("warden_pw_form"):
                    old_pw = st.text_input("Current password", type="password")
                    new_pw = st.text_input("New password (min 8 characters)", type="password")
                    new_pw2 = st.text_input("Repeat new password", type="password")
                    pw_go = st.form_submit_button("Change password", type="primary")
                if pw_go:
                    if len(new_pw) < 8:
                        st.error("New password must be at least 8 characters.")
                    elif new_pw != new_pw2:
                        st.error("The two new passwords do not match.")
                    elif db.change_warden_password(warden["id"], old_pw, new_pw):
                        st.success("Password changed.")
                    else:
                        st.error("Current password is incorrect.")


# -------------------------- FOOTER -------------------------

st.markdown("""
<div class="footer">
    HomeEase · A student wellbeing self-reflection prototype<br>
    Take things one step at a time. Reaching out is a strength.
</div>
""", unsafe_allow_html=True)
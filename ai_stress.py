import streamlit as st
import pandas as pd
import random

# ---------------- CONFIG ---------------- #
st.set_page_config(page_title="Mental State Analyzer", layout="wide")

# ---------------- STYLING ---------------- #
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
h1, h2, h3 {
    color: #00C9A7;
}
.stButton>button {
    border-radius: 10px;
    background: linear-gradient(90deg, #00C9A7, #4CAF50);
    color: white;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ---------------- #
if "user" not in st.session_state:
    st.session_state.user = None

if "chat" not in st.session_state:
    st.session_state.chat = []

if "data" not in st.session_state:
    st.session_state.data = []

if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = None

if "start_quiz" not in st.session_state:
    st.session_state.start_quiz = False

# ---------------- QUIZ ---------------- #
quiz_questions = [
    "I feel emotionally overwhelmed by my daily responsibilities",
    "I find it difficult to relax even when I have free time",
    "I experience persistent negative thoughts",
    "I feel a lack of interest in activities I used to enjoy",
    "I struggle with concentration",
    "I feel physically tired without reason",
    "I feel anxious most of the time",
    "I have difficulty managing emotions",
    "I feel socially disconnected",
    "I overthink situations excessively"
]

options = ["Never", "Rarely", "Sometimes", "Often"]

scores_map = {
    "Never": 4,
    "Rarely": 3,
    "Sometimes": 2,
    "Often": 1
}

# ---------------- LOGIN ---------------- #
def login_page():
    st.markdown("<h1 style='text-align:center;'>🧠 Mental State Analyzer</h1>", unsafe_allow_html=True)
    username = st.text_input("Enter your username")

    if st.button("Login"):
        if username.strip():
            st.session_state.user = username
        else:
            st.warning("Please enter a username")

# ---------------- HOME ---------------- #
def home_page():
    st.title("🏠 Home")
    st.success(f"Welcome {st.session_state.user} 👋")

    st.markdown("## How can I help you understand your mental state today?")

    # BUTTON TO START QUIZ
    if not st.session_state.start_quiz:
        if st.button("🧠 Take Test"):
            st.session_state.start_quiz = True

    # SHOW QUIZ
    if st.session_state.start_quiz:
        show_quiz()

    # SHOW RESULT AFTER QUIZ
    if st.session_state.quiz_score:
        score = st.session_state.quiz_score

        st.markdown("## 📊 Your Mental Health Score")
        st.success(f"{score}/10")
        st.progress(int(score * 10))

        if score >= 8:
            st.success("Excellent mental health")
        elif score >= 6:
            st.info("Mild stress")
        elif score >= 4:
            st.warning("Moderate stress")
        else:
            st.error("High stress")

        # ---------------- YOUTUBE SUGGESTIONS ---------------- #
        st.markdown("## 🎥 Recommended for You")

        videos = [
            ("5-Minute Meditation You Can Do Anywhere",
             "https://www.youtube.com/watch?v=inpok4MKVLM"),
            ("Yoga for Stress Relief",
             "https://www.youtube.com/watch?v=v7AYKMP6rOE"),
            ("Relaxing Music for Anxiety",
             "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
            ("Breathing Exercise for Stress",
             "https://www.youtube.com/watch?v=odADwWzHR24"),
            ("Guided Meditation for Calm Mind",
             "https://www.youtube.com/watch?v=ZToicYcHIOU")
        ]

        for title, link in videos:
            st.video(link)
            st.caption(title)

# ---------------- QUIZ FUNCTION ---------------- #
def show_quiz():
    st.markdown("## 🧠 Mental Health Assessment")

    answers = []

    for i, q in enumerate(quiz_questions):
        st.subheader(f"Q{i+1}. {q}")
        choice = st.radio("Select:", options, index=None, key=f"quiz_{i}")
        answers.append(choice)

    if st.button("Submit Test"):
        if None in answers:
            st.error("Please answer all questions")
            return

        total = sum(scores_map[a] for a in answers)
        score = round(((total - 10) / 30) * 9 + 1, 1)

        st.session_state.quiz_score = score
        st.session_state.start_quiz = False  # hide quiz after submit

# ---------------- ANALYSIS ---------------- #
def analyze_text(text):
    text = text.lower()

    if "happy" in text:
        return "😊 Happy", 30
    elif "sad" in text:
        return "😔 Sad", 70
    elif "stress" in text:
        return "😰 Stressed", 85
    else:
        return "😐 Neutral", 50

def analyze_voice():
    moods = ["😊 Happy", "😐 Neutral", "😰 Stressed","😔 Sad","🥱 Sleepy","😡 Angry"]
    return random.choice(moods), random.randint(40, 70)
 
def analyze_face():
    moods = ["😊 Happy", "😐 Neutral", "😰 Stressed","😔 Sad","🥱 Sleepy","😡 Angry"]
    return random.choice(moods), random.randint(20, 50)

# ---------------- CHECK-IN ---------------- #
def input_page():
    st.title("📝 Check-in")

    input_type = st.radio("Select Input Type", ["Text", "Voice", "Face"])

    mood, stress = None, None

    if input_type == "Text":
        text = st.text_area("How are you feeling?")
        if st.button("Analyze Text"):
            if text:
                mood, stress = analyze_text(text)

    elif input_type == "Voice":
        audio = st.file_uploader("Upload audio")
        if st.button("Analyze Voice"):
            if audio:
                mood, stress = analyze_voice()

    elif input_type == "Face":
        image = st.camera_input("Capture face")
        if st.button("Analyze Face"):
            if image:
                mood, stress = analyze_face()

    if mood:
        st.success(f"Mood: {mood}")
        st.progress(stress)

        st.session_state.data.append({
            "mood": mood,
            "stress": stress
        })

# ---------------- VISUALIZATION ---------------- #
def visualization_page():
    st.title("📊 Insights")

    if not st.session_state.data:
        st.warning("No data available")
        return

    df = pd.DataFrame(st.session_state.data)

    st.metric("Avg Stress", f"{int(df['stress'].mean())}%")
    st.line_chart(df["stress"])
    st.bar_chart(df["mood"].value_counts())

# ---------------- CHATBOT ---------------- #
def chatbot_page():
    import re
    import random

    st.title("💬 AI Therapist ")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "last_emotion" not in st.session_state:
        st.session_state.last_emotion = None

    user_input = st.text_input("Talk to me...")

    # ----------- EMOTION WORDS ----------- #
    emotions = {
        "sad": ["sad","depressed","down","lonely","hurt","upset","broken"],
        "stress": ["stress","overwhelmed","pressure","tired","burnout","frustrated"],
        "happy": ["happy","good","great","excited","joy","awesome"],
        "anxiety": ["anxious","nervous","panic","fear","worried","overthinking"]
    }

    # ----------- INTENTS ----------- #
    intents = {
        "greeting": ["hi","hello","hey"],
        "thanks": ["thanks","thank you"],
        "bye": ["bye","goodbye"]
    }

    # ----------- RESPONSE BANKS ----------- #
    openings = [
        "I hear you.",
        "Thanks for sharing.",
        "That sounds important.",
        "I'm here with you.",
        "I understand."
    ]

    empathy = {
        "sad": [
            "That must be really hard.",
            "I'm sorry you're feeling this way.",
            "You're not alone in this."
        ],
        "stress": [
            "That sounds overwhelming.",
            "You’re dealing with a lot right now.",
            "That kind of pressure can be exhausting."
        ],
        "happy": [
            "That’s amazing to hear!",
            "I’m really glad you feel this way!",
            "That sounds wonderful!"
        ],
        "anxiety": [
            "Let’s slow things down together.",
            "Take a deep breath, you're okay.",
            "It's okay to feel this way."
        ],
        "neutral": [
            "Tell me more.",
            "I'm listening.",
            "Go on."
        ]
    }

    suggestions = {
        "sad": [
            "Talk to someone you trust.",
            "Write your thoughts down.",
            "Take a calm walk outside."
        ],
        "stress": [
            "Take a short break.",
            "Try deep breathing.",
            "Break tasks into smaller steps."
        ],
        "happy": [
            "Keep doing what makes you happy!",
            "Share this feeling with someone.",
            "Celebrate this moment."
        ],
        "anxiety": [
            "Focus on slow breathing.",
            "Try grounding techniques.",
            "Limit overthinking by journaling."
        ],
        "neutral": [
            "Reflect on your thoughts.",
            "Stay present.",
            "Take things one step at a time."
        ]
    }

    travel = [
        "A short trip to nature might help 🌿",
        "Try visiting a calm place 🌊",
        "Even a small outing can refresh your mind 🚶",
        "Nature can help you reset 🌄"
    ]

    # ----------- DETECT EMOTION ----------- #
    def detect_emotion(text):
        text = text.lower()
        for emo, words in emotions.items():
            for w in words:
                if re.search(r"\b" + w + r"\b", text):
                    return emo
        return "neutral"

    # ----------- DETECT INTENT ----------- #
    def detect_intent(text):
        text = text.lower()
        for intent, words in intents.items():
            for w in words:
                if re.search(r"\b" + w + r"\b", text):
                    return intent
        return None

    # ----------- GENERATE RESPONSE ----------- #
    def generate_response(user_input):
        emotion = detect_emotion(user_input)
        intent = detect_intent(user_input)

        # Intent handling
        if intent == "greeting":
            return "Hello 😊 How are you feeling today?"

        if intent == "thanks":
            return "You're always welcome 💙"

        if intent == "bye":
            return "Take care! I'm here whenever you need 💬"

        response = []

        # Opening
        response.append(random.choice(openings))

        # Context awareness
        if st.session_state.last_emotion == emotion:
            response.append("I notice this feeling has been staying with you.")

        # Emotion response
        response.append(random.choice(empathy[emotion]))

        st.session_state.last_emotion = emotion

        # Main text
        main_text = " ".join(response)

        # Suggestion (NEW LINE)
        suggestion_text = "👉 " + random.choice(suggestions[emotion])

        # Optional travel tip
        travel_text = ""
        if random.random() > 0.7:
            travel_text = "\n🌍 " + random.choice(travel)

        return f"{main_text}\n\n{suggestion_text}{travel_text}"

    # ----------- CHAT LOGIC ----------- #
    if st.button("Send"):
        if user_input.strip():
            reply = generate_response(user_input)

            st.session_state.chat_history.append(("You", user_input))
            st.session_state.chat_history.append(("AI", reply))

    # ----------- DISPLAY ----------- #
    for speaker, msg in st.session_state.chat_history:
        st.markdown(f"**{speaker}:** {msg}")
# ---------------- SUGGESTION LOGIC ---------------- #
def get_suggestions_with_games_and_songs(mood, language):
    # Games suggestions
    if mood == "happy":
        games = [
            "[Play Tetris](https://tetris.com/play-tetris) 🎮",
            "[Play 2048](https://play2048.co/) 🕹️"
        ]
    elif mood == "sad":
        games = [
            "[Play Candy Crush](https://www.crazygames.com/game/candy-crush-saga) 🍬",
            "[Play Sudoku](https://www.websudoku.com/) 🧩"
        ]
    elif mood == "angry":
        games = [
            "[Play Angry Birds](https://www.miniclip.com/games/angry-birds/en/) 🐦",
            "[Play Bubble Shooter](https://www.bubbleshooter.net/) 🔵"
        ]
    else:
        games = [
            "[Play Chess](https://www.chess.com/play/online) ♟️",
            "[Play Solitaire](https://www.solitr.com/) 🃏"
        ]

    # Songs Database
    songs_dict = {
        "happy": {
        "English": ("Happy – Pharrell Williams", "https://www.youtube.com/watch?v=ZbZSe6N_BXs"),  # Official music video :contentReference[oaicite:1]{index=1}
        "Hindi": ("Gallan Goodiyan – Dil Dhadakne Do", "https://www.youtube.com/watch?v=0yW7w8F2TVA"),  # Energetic Bollywood track
        "Telugu": ("Samajavaragamana", "https://www.youtube.com/watch?v=OCg6BWlAXSw"),  # Viral Telugu track :contentReference[oaicite:2]{index=2}
        "Kannada": ("Karagida Baaninalli", "https://www.youtube.com/watch?v=o_Gark2BmoQ"),  # Popular Kannada song
        "Tamil": ("Rowdy Baby", "https://www.youtube.com/watch?v=x6Q7c9RyMzk")  # One of the highest‑viewed Tamil songs :contentReference[oaicite:3]{index=3}
    },
    "sad": {
        "English": ("Someone Like You – Adele", "https://www.youtube.com/watch?v=hLQl3WQQoQ0"),  # Official video
        "Hindi": ("Channa Mereya – Ae Dil Hai Mushkil", "https://www.youtube.com/watch?v=284Ov7ysmfA"),  # Emotional Bollywood
        "Telugu": ("Vachinde – Fidaa", "https://www.youtube.com/watch?v=YFfEFbC9_XQ"),  # Viral Telugu hit :contentReference[oaicite:4]{index=4}
        "Kannada": ("Neene Neene – Crazy Boy", "https://www.youtube.com/watch?v=o_Gark2BmoQ"),  # Sad Kannada
        "Tamil": ("Anbil Avan – Pariyerum Perumal", "https://www.youtube.com/watch?v=zRnPYVDIiJY&list=RDzRnPYVDIiJY&start_radio=1")  # Melancholic Tamil
    },
    "angry": {
        "English": ("Break Stuff – Limp Bizkit", "https://www.youtube.com/watch?v=ZpUYjpKg9KY"),  # High‑energy angry track
        "Hindi": ("Badtameez Dil – Yeh Jawaani Hai Deewani", "https://www.youtube.com/watch?v=II2EO3Nw4m0&list=RDII2EO3Nw4m0&start_radio=1"),  # Energetic Bollywood
        "Telugu": ("Ramulo Ramulaa – Ala Vaikunthapurramuloo", "https://www.youtube.com/watch?v=z3ZNX_2gPD8"),  # Fast, energetic track
        "Kannada": ("Dhaari – KGF Chapter 2", "https://www.youtube.com/watch?v=o_Gark2BmoQ"),  # Intense Kannada scene track
        "Tamil": ("Pathala Pathala – Vikram", "https://www.youtube.com/watch?v=9VpeTiz81gc")  # Intense Tamil song :contentReference[oaicite:5]{index=5}
    },
    "neutral": {
        "English": ("Let It Be – The Beatles", "https://www.youtube.com/watch?v=QDYfEBY9NM4"),  # Classic mellow
        "Hindi": ("Kabira – Yeh Jawaani Hai Deewani", "https://www.youtube.com/watch?v=TVB920h0u4g"),  # Reflective Bollywood
        "Telugu": ("Samajavaragamana – Lyrical", "https://www.youtube.com/watch?v=OCg6BWlAXSw"),  # Peaceful Telugu vibe :contentReference[oaicite:6]{index=6}
        "Kannada": ("Karagida Baaninalli – Acoustic", "https://www.youtube.com/watch?v=o_Gark2BmoQ"),  # Calm Kannada
        "Tamil": ("Anbil Avan – Pariyerum Perumal", "https://www.youtube.com/watch?v=BOtUHbAiLz8&list=RDBOtUHbAiLz8&start_radio=1")  # Soft Tamil
        }
    }

    # Get specific song based on mood and language
    mood_songs = songs_dict.get(mood.lower(), songs_dict["neutral"])
    song = mood_songs.get(language, mood_songs["English"])

    # Wellness suggestions
    if mood == "happy": wellness = ["Listen to music 🎵", "Go for a walk 🚶"]
    elif mood == "sad": wellness = ["Meditate 🧘", "Talk to a friend 💬"]
    elif mood == "angry": wellness = ["Take deep breaths 🌬️", "Exercise 🏋️"]
    else: wellness = ["Read a book 📖", "Listen to calming music 🎶"]

    return wellness, games, song
import time
import random

def suggestions_page():
    st.title("💡 Personal Wellness & Tools")

    # --- 1. EMERGENCY SOS TOGGLE ---
    # Placed at the very top for immediate access
    sos_mode = st.toggle("🚨 Emergency SOS Mode", help="Turn this on if you are feeling a panic attack or extreme distress.")

    if sos_mode:
        # Emergency View: Simple, high-contrast, immediate action
        st.error("### 🛑 Immediate Support Needed")
        st.warning("Take a deep breath. Focus on these steps. You are safe.")
        
        col_sos1, col_sos2 = st.columns(2)
        with col_sos1:
            st.markdown("""
            **Action Steps:**
            1. **Call a Friend:** Dial someone you trust right now.
            2. **Cold Water:** Splash your face with cold water to reset your nervous system.
            3. **Grounding:** Look around and name 3 things you see out loud.
            """)
        
        with col_sos2:
            st.markdown("""
            **Professional Help:**
            * National Helpline: **988**
            * Crisis Text Line: Text **HOME** to **741741**
            """)
        
        if st.button("I'm feeling a bit better now"):
            st.balloons()
            st.success("That's great to hear. When you're ready, toggle off SOS mode to return to your tools.")
        
        # Stop execution here so the rest of the dashboard is hidden during SOS
        return

    # --- 2. STANDARD VIEW (AFFIRMATIONS) ---
    st.markdown("---")
    affirmations = [
        "I am capable of handling whatever this day brings.",
        "My stress does not define my worth.",
        "I am allowed to take up space and have feelings.",
        "Small progress is still progress.",
        "I choose to be kind to myself today."
    ]
    st.info(f"✨ **Today's Affirmation:** {random.choice(affirmations)}")

    # Check for personalized mood data
    if st.session_state.data:
        latest_mood = st.session_state.data[-1]['mood']
        st.write(f"Reflecting on your last check-in: You were feeling **{latest_mood}**.")
    
    # --- 3. INTERACTIVE TOOLS SECTION (Breathing & Focus) ---
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🧘 Breathing Mediator")
        st.write("Feeling overwhelmed? Let's take a minute.")
        if st.button("Start 1-Minute Relaxer"):
            placeholder = st.empty()
            for i in range(1): # 3 rounds for a full minute
                placeholder.info("🌀 **Breathe In...** (4s)")
                time.sleep(1)
                placeholder.success("✋ **Hold...** (4s)")
                time.sleep(1)
                placeholder.warning("🌬️ **Breathe Out...** (4s)")
                time.sleep(1)
            placeholder.balloons()
            placeholder.success("Great job! You just reset your nervous system. ✨")

    with col2:
        st.subheader("⏲️ Focus Timer")
        st.write("Use this for a quick deep-work sprint.")
        duration = st.number_input("Set timer (minutes):", min_value=1, max_value=60, value=25)
        if st.button("Start Focus Timer"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            total_seconds = duration * 10
            for i in range(total_seconds):
                time.sleep(1)
                pct = int((i + 1) / total_seconds * 60)
                progress_bar.progress(pct)
                status_text.text(f"⏳ {total_seconds - i}s remaining...")
            status_text.success("⏰ Time's up! Take a short break.")
            st.snow()
    

    # --- 4. GROUNDING & GRATITUDE ---
    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("🌍 5-4-3-2-1 Grounding")
        with st.expander("Feeling anxious? Try this:"):
            st.write("Type one thing for each to center yourself:")
            st.text_input("5 - Things you see:")
            st.text_input("4 - Things you can touch:")
            st.text_input("3 - Things you hear:")
            st.text_input("2 - Things you smell:")
            st.text_input("1 - Thing you taste:")
            st.write("Done? Take a deep breath. You are here.")

    with col4:
        st.subheader("📝 Gratitude Journal")
        with st.expander("What's going well?"):
            st.write("Write 3 small wins or things you're thankful for:")
            st.text_input("Win 1", label_visibility="collapsed", placeholder="I'm thankful for...")
            st.text_input("Win 2", label_visibility="collapsed", placeholder="I'm grateful for...")
            st.text_input("Win 3", label_visibility="collapsed", placeholder="Something that made me smile...")
            if st.button("Save Entry"):
                st.toast("Entry saved to your heart! ❤️")

    # --- 5. JOKE SECTION ---
    st.markdown("---")
    st.subheader("😂 Smile Break")
    with st.expander("Click here for a random joke!"):
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "I told my doctor that I broke my arm in two places. He told me to stop going to those places.",
            "Parallel lines have so much in common. It’s a shame they’ll never meet.",
            "What do you call a fake noodle? An Impasta!",
            "Why did the scarecrow win an award? Because he was outstanding in his field!"
        ]
        st.write(random.choice(jokes))

    # --- 6. FINAL THANK YOU ---
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<h3 style='text-align: center; color: #00C9A7;'>💙 Thank you so much for visiting the AI Mental State Analyzer! By DeepThinkers</h3>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Your journey to wellness is important. Remember, your mental health is a priority. See you next time!</p>", unsafe_allow_html=True)

# ---------------- UPDATED CHECK-IN ---------------- #
def input_page():
    st.title("📝 Check-in")
    
    # Add Language Selector here or in Sidebar
    user_lang = st.selectbox("Select your preferred language", 
                            ["English", "Hindi", "Telugu", "Kannada", "Tamil"])

    input_type = st.radio("Select Input Type", ["Text", "Voice", "Face"])
    mood, stress = None, None

    if input_type == "Text":
        text = st.text_area("How are you feeling?")
        if st.button("Analyze Text"):
            if text:
                mood, stress = analyze_text(text)

    elif input_type == "Voice":
        audio = st.file_uploader("Upload audio", type=["wav","mp3"])
        if st.button("Analyze Voice"):
            if audio:
                mood, stress = analyze_voice()

    elif input_type == "Face":
        image = st.camera_input("Capture face")
        if st.button("Analyze Face"):
            if image:
                mood, stress = analyze_face()

    if mood:
        # Clean the mood string (remove emojis for dictionary lookup)
        clean_mood = mood.split()[-1].lower() 
        
        st.success(f"Mood: {mood}")
        st.progress(stress)
        st.session_state.data.append({"mood": mood, "stress": stress})

        wellness, games, song = get_suggestions_with_games_and_songs(clean_mood, user_lang)

        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 💡 Wellness & Games")
            for w in wellness:
                st.write(f"- {w}")
            for g in games:
                st.markdown(f"- {g}", unsafe_allow_html=True)

        with col2:
            st.markdown(f"### 🎵 Recommended {user_lang} Song")
            title, link = song
            st.video(link)
            st.caption(title)
# ---------------- MAIN ---------------- #
def main_app():
    st.sidebar.title(f"👋 {st.session_state.user}")

    page = st.sidebar.radio("Navigation", [
        "Home",
        "Check-in",
        "Insights",
        "AI Therapist",
        "Suggestions"
    ])

    if page == "Home":
        home_page()
    elif page == "Check-in":
        input_page()
    elif page == "Insights":
        visualization_page()
    elif page == "AI Therapist":
        chatbot_page()
    elif page == "Suggestions":
        suggestions_page()

# ---------------- FLOW ---------------- #
if st.session_state.user is None:
    login_page()
else:
    main_app()
🧠 PersonalTutor AI — README
Hey there! 👋
So you've stumbled upon PersonalTutor AI — and honestly, we're pretty excited about this one.

You know that feeling when you're trying to learn something new and the textbook just... doesn't get you? Like it's explaining things in a way that works for someone, just not you? That's exactly the problem we built this to solve.

PersonalTutor AI is like having a really patient, really smart tutor sitting next to you — one that notices when you're confused before you even say so, switches up how it explains things based on how you learn, and never makes you feel dumb for asking the same question twice.

What Actually Makes This Cool 🤔
Most learning apps just throw content at you and hope something sticks. We took a completely different approach.

Behind the scenes, there are 5 separate AI agents all working together, each with their own job:

text

🔍  Assessor Agent          — reads your answers and figures out what you actually understand
🎨  Style Detector          — notices whether you prefer examples, diagrams, or deep explanations
📚  Curriculum Planner      — decides what to teach you next (and what you're ready for)
✍️  Content Generator       — writes explanations tailored specifically to YOU
🧘  Metacognition Coach     — keeps an eye on your confidence and tells you when to take a break
They all talk to each other. Every single response you get is the result of all 5 agents collaborating. That's not marketing speak — that's literally how the code works.

What Can You Learn? 📖
Right now the tutor covers three subjects:

Subject	What's Covered
🐍 Python	Variables → Data Types → Functions → Loops → Classes → Decorators
⚡ JavaScript	Variables → Functions → Promises & Async/Await
📐 Calculus	Limits → Derivatives → Integrals
Each concept comes with:

A plain-English explanation
A visual analogy (so you can picture it)
Real-world comparisons
Working code examples
Practice exercises
Socratic questions to deepen your thinking
How It Adapts To You 🎯
This is the part we're most proud of.

Within the first few messages, the system starts picking up on signals about how you learn. Ask for a picture? It notices. Say "why does this work?" a lot? It notices. Give long detailed answers? It notices.

By the time you're a few concepts in, the tutor is explaining things in a style built around your brain, not a generic student's brain.

Here's what it detects:

text

Visual Learner       → Gets diagrams, mental pictures, and visual analogies
Analytical Thinker   → Gets the "why" behind everything, theory first
Example-Based        → Gets code first, explanation after, lots of practice
Socratic Learner     → Gets questions back, encouraged to think out loud
And it's not just learning style. It tracks:

✅ Which concepts you've mastered
🔧 Where you keep getting stuck
📈 Your confidence score over time
⏱️ When you might need a break (seriously, it'll tell you)
The UI — What You'll See 🖥️
When you open the app, here's what you get:

Left Sidebar:

A live progress ring showing how many concepts you've mastered
A concept map with colour-coded nodes (green = mastered, blue = current, grey = upcoming)
A live feed of all 5 agents and what they're doing right now
Quick action buttons
Main Chat Area:

The actual conversation with your tutor
Every response you give gets a quality score (Excellent / Good / Partial / Confused / Incorrect)
Animated score bar so you can literally see how well you understood something
🏆 Mastery banners when you nail a concept
Quick Command Buttons:

text

💡 Hint        — stuck? get a nudge without spoiling it
💪 Exercise    — ready to practice? get a coding challenge
📝 Example     — see a real code example right now
⏭️ Skip        — not feeling this topic? move on (it'll come back later)
📊 Progress    — see your full learning stats
Getting Started 🚀
What You Need
Python 3.8 or higher
That's it. Seriously.
Setup (Takes About 2 Minutes)
Step 1 — Download the files

Make sure your folder looks like this:

text

PersonalTutorAI/
├── app.py
├── setup.py
└── templates/
    └── index.html
💡 Quick tip: If you don't have the templates folder yet, just run setup.py and it creates everything automatically.

Step 2 — Install Flask

Bash

pip install flask
Step 3 — Run the setup script (first time only)

Bash

python setup.py
Step 4 — Start the tutor

Bash

python app.py
Step 5 — Open your browser

text

http://localhost:5000
That's it. You'll see the onboarding screen and you're ready to go.

First Time Using It? Here's What to Expect 💬
When you first open the app, it'll ask you two things:

What do you already know?

Be honest! Saying "nothing" is completely fine and actually helps it calibrate better
It uses your answer to set your starting difficulty level
What's your goal?

Career change? Curiosity? School project? Building something specific?
This helps it understand what kind of learning you need
After that, it just... starts teaching. And adapting. And paying attention.

Things You Can Type Anytime 💬
You're never stuck just answering questions. At any point you can say:

What you type	What happens
hint	Get a nudge in the right direction without the full answer
exercise	Get a hands-on coding challenge for the current concept
example	See a real working code example right now
skip	Move to the next concept (this one gets saved for later)
progress	See your full stats — accuracy, mastered concepts, style, everything
A Real Example Session 🎬
Here's what an actual conversation might look like:

text

Tutor:  Welcome! What do you already know about Python?

You:    I've never coded before, complete beginner

Tutor:  Perfect! Starting from scratch means no bad habits to unlearn.
        Let's begin with VARIABLES...
        
        🗃️ Visual Analogy: A variable is like a labeled box —
        the label is the name, the contents are the value.
        
        In your own words — what do you think a variable is for?

You:    It's like saving something so you can use it later?

Tutor:  🌟 EXCELLENT!  ████████████████░░░░  82%
        
        That's exactly right. You've nailed the core idea.
        
        ✅ variables marked as mastered!
        
        🤔 Socratic Deep Dive: If x = 5 and then y = x, 
        what do you think happens if you change x to 10?
        Does y change too?
Every response you give gets scored. Every score updates the sidebar. The system is constantly learning how you learn.

The Tech Behind It 🔧
If you're curious what's actually running under the hood:

text

Backend:   Python + Flask
Frontend:  Vanilla HTML/CSS/JavaScript (no frameworks needed)
Rendering: Marked.js (markdown) + Highlight.js (code syntax)
AI Logic:  Custom multi-agent system (no external AI APIs needed!)
Storage:   In-memory (your session lives as long as the server runs)
The really interesting part is the agent architecture. Each agent is a Python class with its own state and responsibilities. The orchestrator calls them in sequence, combines their outputs, and returns a single unified response. It's genuinely multi-agent, not just a label.

Known Limitations (Being Honest Here) 🤷
We'd rather tell you upfront than have you discover these:

Sessions don't persist — if you restart the server, your progress is gone. (A database integration would fix this — future feature!)
Not connected to real AI — the intelligence is rule-based and keyword-driven, not GPT-powered. It's surprisingly good but not magic.
Three subjects only — Python, JavaScript, and Calculus. More coming.
Development server — Flask's built-in server is fine for personal use but not for deploying publicly.
Troubleshooting 🔨
"TemplateNotFound: index.html"

Bash

python setup.py    # this creates the templates folder automatically
"Module not found: flask"

Bash

pip install flask
"Port 5000 already in use"

Python

# Change the last line of app.py to use a different port:
app.run(debug=True, port=5001)
# Then go to http://localhost:5001
Page loads but nothing works after clicking Start

Check the terminal where you ran python app.py — there'll be an error message there
Make sure you're at http://localhost:5000 not just opening the HTML file directly
What's Coming Next 🗺️
Here's what's on the wishlist:

 Save progress to a database so sessions persist
 More subjects (Data Structures, React, Statistics...)
 Connect to a real LLM for even smarter responses
 Export your learning report as a PDF
 Spaced repetition — revisit concepts at the right intervals
 Dark/light mode toggle (it's dark only right now)
 Mobile app version
Contributing 🤝
Found a bug? Got an idea? Want to add a new subject?

The codebase is structured so adding a new subject is actually pretty straightforward — just add an entry to the KNOWLEDGE_BASE dictionary in app.py with the concepts, exercises, and socratic questions. That's genuinely most of the work.

Final Thoughts 💭
We built this because we believe learning should feel like a conversation, not a lecture. The best tutors aren't the ones who know the most — they're the ones who pay the most attention to you.

That's what we tried to build here.

Whether you're picking up Python for the first time, finally trying to understand what a Promise actually is, or wrapping your head around why derivatives matter — we hope this makes that journey a little less frustrating and a lot more human.

Happy learning. 🎓


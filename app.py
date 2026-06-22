from flask import Flask, render_template, request, jsonify, session
import json, time, random, uuid, os
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum

app = Flask(__name__)
app.secret_key = 'personaltutor-secret-key-2024'

# ============================================================
# DATA MODELS
# ============================================================

class LearningStyle(Enum):
    VISUAL = "visual"
    ANALYTICAL = "analytical"
    EXAMPLE_BASED = "example_based"
    SOCRATIC = "socratic"
    UNKNOWN = "unknown"

class DifficultyLevel(Enum):
    BEGINNER = 1
    ELEMENTARY = 2
    INTERMEDIATE = 3
    ADVANCED = 4
    EXPERT = 5

class ResponseQuality(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    PARTIAL = "partial"
    INCORRECT = "incorrect"
    CONFUSED = "confused"

@dataclass
class LearnerProfile:
    name: str
    subject: str
    session_id: str = field(default_factory=lambda: f"session_{int(time.time())}")
    knowledge_map: dict = field(default_factory=dict)
    learning_style: LearningStyle = LearningStyle.UNKNOWN
    current_level: DifficultyLevel = DifficultyLevel.BEGINNER
    struggle_points: list = field(default_factory=list)
    mastered_concepts: list = field(default_factory=list)
    session_history: list = field(default_factory=list)
    confidence_score: float = 0.5
    engagement_score: float = 0.5
    total_interactions: int = 0
    correct_responses: int = 0
    hints_requested: int = 0

@dataclass
class AssessmentResult:
    quality: ResponseQuality
    score: float
    gaps_identified: list
    strengths_shown: list
    next_action: str
    explanation: str

# ============================================================
# KNOWLEDGE BASE
# ============================================================

KNOWLEDGE_BASE = {
    "python": {
        "concepts": {
            "variables": {
                "level": 1, "prerequisites": [],
                "description": "Storing data in named containers",
                "key_points": ["assignment operator", "naming rules", "types", "reassignment"],
                "common_misconceptions": ["variables store the value directly", "variable names are case-insensitive"],
                "analogies": {
                    "visual": "🗃️ A variable is like a labeled box - the label is the name, the contents are the value",
                    "real_world": "Like a contact in your phone - the name is the variable, the number is the value"
                }
            },
            "data_types": {
                "level": 1, "prerequisites": ["variables"],
                "description": "Different kinds of data Python can work with",
                "key_points": ["int", "float", "str", "bool", "list", "dict"],
                "common_misconceptions": ["numbers are always ints", "strings need double quotes"],
                "analogies": {
                    "visual": "📦 Different shaped containers: integers=whole numbers, floats=decimals, strings=text",
                    "real_world": "Like different departments in a company - each handles a specific type of work"
                }
            },
            "functions": {
                "level": 2, "prerequisites": ["variables", "data_types"],
                "description": "Reusable blocks of code that perform specific tasks",
                "key_points": ["def keyword", "parameters", "return values", "scope", "calling functions"],
                "common_misconceptions": ["functions always need parameters", "return is optional"],
                "analogies": {
                    "visual": "⚙️ A function is like a machine: put ingredients in (parameters), get a product out (return value)",
                    "real_world": "Like a recipe - follow the same steps each time but use different ingredients"
                }
            },
            "loops": {
                "level": 2, "prerequisites": ["variables", "data_types"],
                "description": "Repeating code execution",
                "key_points": ["for loops", "while loops", "iteration", "break", "continue", "range()"],
                "common_misconceptions": ["while loops are always better", "you need a counter for for-loops"],
                "analogies": {
                    "visual": "🔄 Like a conveyor belt - same operation applied to each item",
                    "real_world": "Like doing laundry - wash each piece through the same process"
                }
            },
            "classes": {
                "level": 3, "prerequisites": ["functions", "variables", "data_types"],
                "description": "Templates for creating objects with attributes and methods",
                "key_points": ["class definition", "__init__", "self", "attributes", "methods", "instances"],
                "common_misconceptions": ["class and object are the same thing", "self is passed explicitly by caller"],
                "analogies": {
                    "visual": "🏗️ A class is like a blueprint - you can build many houses (objects) from one blueprint",
                    "real_world": "Like a cookie cutter - the cutter is the class, each cookie is an instance"
                }
            },
            "decorators": {
                "level": 4, "prerequisites": ["functions", "classes"],
                "description": "Functions that modify other functions",
                "key_points": ["@ syntax", "wrapper functions", "functools.wraps", "class decorators"],
                "common_misconceptions": ["decorators permanently change functions"],
                "analogies": {
                    "visual": "🎁 A decorator wraps a function like gift wrap - same gift inside, different presentation",
                    "real_world": "Like adding a security guard to a building - same building, but now with added access control"
                }
            }
        },
        "exercises": {
            "variables": {
                "question": "Create variables to store your name, age, and height. Then print them all.",
                "hints": ["Use = for assignment", "Strings go in quotes", "Floats have decimal points"],
                "solution": "name = 'Your Name'\nage = 25\nheight = 1.75\nprint(name, age, height)"
            },
            "data_types": {
                "question": "Create one variable of each type: int, float, string, boolean, list, and dict.",
                "hints": ["int: whole numbers", "float: decimal numbers", "bool: True or False"],
                "solution": "x = 42\ny = 3.14\nname = 'Alice'\nactive = True\nnums = [1,2,3]\ninfo = {'age': 25}"
            },
            "functions": {
                "question": "Write a function called `calculate_area` that takes `length` and `width` and returns the area.",
                "hints": ["Use 'def' to define", "Area = length × width", "Don't forget 'return'"],
                "solution": "def calculate_area(length, width):\n    return length * width\nprint(calculate_area(5, 3))"
            },
            "loops": {
                "question": "Use a for loop to print numbers 1-10, and a while loop to count down from 5.",
                "hints": ["Use range() for for-loops", "Don't forget to update counter in while", "range(1,11) gives 1 to 10"],
                "solution": "for i in range(1, 11):\n    print(i)\n\ncount = 5\nwhile count > 0:\n    print(count)\n    count -= 1"
            },
            "classes": {
                "question": "Create a `BankAccount` class with deposit, withdraw (prevent overdraft), and get_balance methods.",
                "hints": ["__init__ sets self.balance = 0", "deposit adds to balance", "Check funds before withdrawing"],
                "solution": "class BankAccount:\n    def __init__(self):\n        self.balance = 0\n    def deposit(self, amount):\n        self.balance += amount\n    def withdraw(self, amount):\n        if amount <= self.balance:\n            self.balance -= amount\n    def get_balance(self):\n        return self.balance"
            },
            "decorators": {
                "question": "Write a decorator called `timer` that prints how long a function takes to run.",
                "hints": ["Import functools and time", "Use functools.wraps", "Record time before and after"],
                "solution": "import functools, time\ndef timer(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        start = time.time()\n        result = func(*args, **kwargs)\n        print(f'{func.__name__} took {time.time()-start:.3f}s')\n        return result\n    return wrapper"
            }
        },
        "socratic_questions": {
            "variables": [
                "What happens if two variables have the same name?",
                "If x=5 and y=x, what happens if we change x to 10?",
                "Why doesn't Python require you to declare variable types?"
            ],
            "data_types": [
                "Why do you think Python needs different data types?",
                "What would happen if everything was stored as a string?",
                "How does Python know what type a variable is?"
            ],
            "functions": [
                "What would happen if functions didn't exist in programming?",
                "Why do we need the 'return' statement?",
                "What's the difference between printing inside a function and returning a value?"
            ],
            "loops": [
                "When would you choose a for-loop over a while-loop?",
                "What happens if a while loop condition never becomes False?",
                "How would you search for an item in a list using a loop?"
            ],
            "classes": [
                "Why would you want to group data and functions together?",
                "What's the relationship between a class and its instances?",
                "How does self help Python know which object's data to use?"
            ],
            "decorators": [
                "What problem do decorators solve?",
                "How would you add timing to 100 functions without decorators?",
                "Why is @functools.wraps important in a decorator?"
            ]
        }
    },
    "javascript": {
        "concepts": {
            "variables": {
                "level": 1, "prerequisites": [],
                "description": "Declaring and storing data using let, const, and var",
                "key_points": ["let", "const", "var", "scope", "hoisting", "temporal dead zone"],
                "common_misconceptions": ["var and let are the same", "const means immutable value"],
                "analogies": {
                    "visual": "📝 let is a pencil (changeable), const is a pen (permanent label), var is quirky old behavior",
                    "real_world": "Like labeling boxes - const means the label is permanent, let means you can relabel"
                }
            },
            "functions": {
                "level": 2, "prerequisites": ["variables"],
                "description": "Regular functions, arrow functions, and callbacks",
                "key_points": ["function declaration", "arrow functions", "callbacks", "closures", "this keyword"],
                "common_misconceptions": ["arrow functions are just shorter syntax", "this always refers to the object"],
                "analogies": {
                    "visual": "⚡ Arrow functions are streamlined sports cars, regular functions are full-featured SUVs",
                    "real_world": "Callbacks are like leaving your number - 'call me back when you're done'"
                }
            },
            "promises": {
                "level": 3, "prerequisites": ["functions"],
                "description": "Handling asynchronous operations",
                "key_points": ["Promise states", "then/catch", "async/await", "Promise.all", "error handling"],
                "common_misconceptions": ["async functions return the value directly", "await can be used anywhere"],
                "analogies": {
                    "visual": "📬 A Promise is like ordering food - you get a ticket now, food comes later (resolved/rejected)",
                    "real_world": "Like a restaurant reservation - promised a table, you wait until it's ready"
                }
            }
        },
        "exercises": {
            "variables": {
                "question": "Declare three variables using let, const, and var. Try reassigning each and observe what happens.",
                "hints": ["const cannot be reassigned", "let has block scope", "var has function scope"],
                "solution": "let age = 25;\nconst NAME = 'Alice';\nvar count = 0;\nage = 26; // works\n// NAME = 'Bob'; // Error!\ncount = 1; // works"
            },
            "functions": {
                "question": "Write the same function as both a regular function and an arrow function that doubles a number.",
                "hints": ["Regular: function name() {}", "Arrow: const name = () => {}", "Both should return number * 2"],
                "solution": "function double(n) { return n * 2; }\nconst doubleArrow = (n) => n * 2;\nconsole.log(double(5)); // 10\nconsole.log(doubleArrow(5)); // 10"
            },
            "promises": {
                "question": "Write an async function that fetches data from a URL and handles both success and error cases.",
                "hints": ["Use async/await", "Wrap in try/catch", "fetch() returns a Promise"],
                "solution": "async function getData(url) {\n  try {\n    const response = await fetch(url);\n    const data = await response.json();\n    return data;\n  } catch (error) {\n    console.error('Error:', error);\n  }\n}"
            }
        },
        "socratic_questions": {
            "variables": [
                "Why do you think JavaScript has three ways to declare variables?",
                "What could go wrong if all variables were global?",
                "When would you choose let over const?"
            ],
            "functions": [
                "Why might you choose an arrow function over a regular function?",
                "What is a closure and when is it useful?",
                "How does 'this' behave differently in arrow vs regular functions?"
            ],
            "promises": [
                "What problem does asynchronous code solve?",
                "What would happen if all JavaScript was synchronous?",
                "When would you use Promise.all vs sequential awaits?"
            ]
        }
    },
    "calculus": {
        "concepts": {
            "limits": {
                "level": 1, "prerequisites": [],
                "description": "The value a function approaches as input approaches some value",
                "key_points": ["approaching a value", "left/right limits", "infinity", "limit laws", "continuity"],
                "common_misconceptions": ["the limit equals the function value", "limits must always exist"],
                "analogies": {
                    "visual": "🎯 Imagine walking toward a wall - the limit is where you're heading, not where you stop",
                    "real_world": "Like the speed of light - matter can get infinitely close but never reach it"
                }
            },
            "derivatives": {
                "level": 2, "prerequisites": ["limits"],
                "description": "Instantaneous rate of change of a function",
                "key_points": ["slope", "rate of change", "power rule", "chain rule", "product rule", "quotient rule"],
                "common_misconceptions": ["derivative is just the slope", "you always need limits to find derivatives"],
                "analogies": {
                    "visual": "📈 The derivative at a point is the slope of the tangent line - how steep the curve is right there",
                    "real_world": "Your speedometer shows the derivative of position - your instantaneous speed"
                }
            },
            "integrals": {
                "level": 3, "prerequisites": ["derivatives", "limits"],
                "description": "Accumulation and area under curves",
                "key_points": ["antiderivative", "definite integral", "area", "fundamental theorem", "substitution"],
                "common_misconceptions": ["integration is just reverse differentiation", "all functions have nice antiderivatives"],
                "analogies": {
                    "visual": "🏔️ Integration is like measuring mountain volume by stacking infinitely thin discs",
                    "real_world": "Like adding up small distance increments to find total distance traveled"
                }
            }
        },
        "exercises": {
            "limits": {
                "question": "Find the limit of f(x) = (x²-1)/(x-1) as x approaches 1. Explain your steps.",
                "hints": ["Try factoring the numerator", "x²-1 = (x+1)(x-1)", "Cancel common factors"],
                "solution": "Factor: (x²-1)/(x-1) = (x+1)(x-1)/(x-1) = x+1\nAs x→1: limit = 1+1 = 2"
            },
            "derivatives": {
                "question": "Find the derivative of f(x) = 3x⁴ - 2x² + 5x - 7 using the power rule.",
                "hints": ["Power rule: d/dx(xⁿ) = nxⁿ⁻¹", "Derivative of constant = 0", "Apply to each term"],
                "solution": "f'(x) = 12x³ - 4x + 5\n(3·4)x³ - (2·2)x + 5·1 - 0"
            },
            "integrals": {
                "question": "Find the definite integral of f(x) = 2x from x=0 to x=3.",
                "hints": ["Antiderivative of 2x is x²", "Evaluate F(3) - F(0)", "F(x) = x² + C"],
                "solution": "∫₀³ 2x dx = [x²]₀³ = 3² - 0² = 9"
            }
        },
        "socratic_questions": {
            "limits": [
                "What does it mean for something to 'approach' a value without reaching it?",
                "Can a function have a limit at a point where it's undefined?",
                "Why do left and right limits both need to match?"
            ],
            "derivatives": [
                "If position is a function of time, what does the derivative represent physically?",
                "What would a derivative of zero tell you about a function at that point?",
                "Why is the tangent line the best linear approximation at a point?"
            ],
            "integrals": [
                "How is integration the reverse of differentiation?",
                "What real-world quantities could be found using integration?",
                "Why do we add '+ C' to indefinite integrals?"
            ]
        }
    }
}

# ============================================================
# AGENTS
# ============================================================

class AssessorAgent:
    def __init__(self):
        self.evaluation_history = []

    def evaluate_response(self, question, response, concept, subject, expected_concepts):
        response_lower = response.lower().strip()
        quality, score, gaps, strengths = self._analyze_response(
            response_lower, concept, subject, expected_concepts
        )
        next_action = self._decide_next_action(quality, score, gaps)
        result = AssessmentResult(
            quality=quality, score=score,
            gaps_identified=gaps, strengths_shown=strengths,
            next_action=next_action,
            explanation=self._generate_explanation(quality, gaps, strengths)
        )
        self.evaluation_history.append({
            "timestamp": datetime.now().isoformat(),
            "concept": concept,
            "quality": quality.value,
            "score": score
        })
        return result

    def _analyze_response(self, response, concept, subject, expected):
        confusion_signals = [
            "don't know", "no idea", "confused", "lost",
            "huh", "help me", "no clue", "what?", "idk"
        ]
        if any(s in response for s in confusion_signals) or len(response) < 4:
            return (ResponseQuality.CONFUSED, 0.1,
                    [f"Fundamental understanding of {concept}"], [])

        keywords = self._get_keywords(concept, subject)
        matched = [kw for kw in keywords if kw in response]
        kw_score = len(matched) / max(len(keywords), 1)
        detail_score = min(len(response) / 150, 1.0)
        score = (kw_score * 0.7) + (detail_score * 0.3)

        if score >= 0.75:
            return (ResponseQuality.EXCELLENT, score, [], matched[:3])
        elif score >= 0.5:
            return (ResponseQuality.GOOD, score,
                    [kw for kw in keywords if kw not in response][:2], matched[:2])
        elif score >= 0.25:
            return (ResponseQuality.PARTIAL, score,
                    [kw for kw in keywords if kw not in response], matched[:1])
        else:
            return (ResponseQuality.INCORRECT, score, keywords, [])

    def _get_keywords(self, concept, subject):
        kw_map = {
            "variables":   ["store", "value", "name", "assign", "container", "data"],
            "data_types":  ["integer", "string", "float", "boolean", "list", "type"],
            "functions":   ["def", "parameter", "return", "call", "argument", "reuse"],
            "loops":       ["iterate", "repeat", "for", "while", "range", "condition"],
            "classes":     ["object", "instance", "method", "attribute", "self", "blueprint"],
            "decorators":  ["wrap", "modify", "enhance", "closure", "higher-order"],
            "limits":      ["approach", "value", "infinity", "close", "tends"],
            "derivatives": ["slope", "rate", "change", "tangent", "instantaneous"],
            "integrals":   ["area", "accumulate", "antiderivative", "sum", "fundamental"],
            "promises":    ["async", "await", "then", "resolve", "reject", "callback"]
        }
        return kw_map.get(concept, ["understand", "know", "explain"])

    def _decide_next_action(self, quality, score, gaps):
        return {
            ResponseQuality.EXCELLENT: "advance_difficulty",
            ResponseQuality.GOOD:      "reinforce_with_example",
            ResponseQuality.PARTIAL:   "fill_gaps",
            ResponseQuality.CONFUSED:  "restart_with_analogy",
            ResponseQuality.INCORRECT: "remediate"
        }.get(quality, "continue")

    def _generate_explanation(self, quality, gaps, strengths):
        return {
            ResponseQuality.EXCELLENT: f"Strong understanding! Key concepts: {', '.join(strengths[:2]) if strengths else 'all areas'}",
            ResponseQuality.GOOD:      f"Good foundation. Deepen: {', '.join(gaps[:2]) if gaps else 'minor nuances'}",
            ResponseQuality.PARTIAL:   f"Partial understanding. Missing: {', '.join(gaps) if gaps else 'application skills'}",
            ResponseQuality.INCORRECT: "Misconception detected. Let's rebuild understanding.",
            ResponseQuality.CONFUSED:  "Let's try a completely different approach!"
        }.get(quality, "Assessment complete.")


class LearningStyleDetectorAgent:
    def __init__(self):
        self.signals = {s: [] for s in LearningStyle}

    def analyze(self, response):
        r = response.lower()
        if any(w in r for w in ["picture", "imagine", "see", "visual", "show", "diagram"]):
            self.signals[LearningStyle.VISUAL].append(1)
        if any(w in r for w in ["why", "how does", "explain", "because", "logic", "theory"]):
            self.signals[LearningStyle.ANALYTICAL].append(1)
        if any(w in r for w in ["example", "like what", "instance", "practice", "try", "show me"]):
            self.signals[LearningStyle.EXAMPLE_BASED].append(1)
        if "?" in response or len(response) > 80:
            self.signals[LearningStyle.SOCRATIC].append(1)

    def get_dominant(self):
        counts = {s: len(v) for s, v in self.signals.items()
                  if s != LearningStyle.UNKNOWN}
        if not any(counts.values()):
            return LearningStyle.EXAMPLE_BASED
        return max(counts, key=counts.get)

    def get_confidence(self):
        total = sum(len(v) for k, v in self.signals.items()
                    if k != LearningStyle.UNKNOWN)
        if total == 0:
            return 0.0
        dominant = max(len(v) for k, v in self.signals.items()
                       if k != LearningStyle.UNKNOWN)
        return dominant / total


class CurriculumPlannerAgent:
    def __init__(self, subject):
        self.subject = subject
        self.graph = KNOWLEDGE_BASE.get(subject, {}).get("concepts", {})

    def get_next_concept(self, mastered, current_level):
        available = []
        for concept, data in self.graph.items():
            if concept in mastered:
                continue
            prereqs_met = all(p in mastered for p in data.get("prerequisites", []))
            if prereqs_met:
                available.append((concept, data.get("level", 1)))
        if not available:
            return None
        available.sort(key=lambda x: abs(x[1] - current_level.value))
        return available[0][0]

    def get_learning_path(self, mastered):
        path, temp = [], mastered.copy()
        for _ in range(6):
            nxt = self.get_next_concept(temp, DifficultyLevel.BEGINNER)
            if nxt:
                path.append(nxt)
                temp.append(nxt)
        return path

    def get_all_concepts(self):
        return list(self.graph.keys())


class ContentGeneratorAgent:
    def __init__(self, subject):
        self.subject = subject

    def generate_explanation(self, concept, learning_style, difficulty, previous_struggles):
        data = KNOWLEDGE_BASE.get(self.subject, {}).get("concepts", {}).get(concept, {})
        parts = []

        if learning_style == LearningStyle.VISUAL:
            analogy = data.get("analogies", {}).get("visual", "")
            if analogy:
                parts.append(f"**Visual Analogy:** {analogy}")
        elif learning_style == LearningStyle.ANALYTICAL:
            parts.append("**Analytical Breakdown:**")
        elif learning_style == LearningStyle.EXAMPLE_BASED:
            parts.append("**Learning Through Examples:**")
        else:
            analogy = data.get("analogies", {}).get("real_world", "")
            if analogy:
                parts.append(f"**Real-World Connection:** {analogy}")

        desc = data.get("description", f"Understanding {concept}")
        parts.append(f"\n**{concept.upper()}:** {desc}")

        kps = data.get("key_points", [])
        if kps:
            parts.append("\n**Key Points to Master:**")
            for i, kp in enumerate(kps[:5], 1):
                parts.append(f"  {i}. {kp}")

        if previous_struggles:
            misconceptions = data.get("common_misconceptions", [])
            if misconceptions:
                parts.append(f"\n**⚠️ Common Mistake to Avoid:** {misconceptions[0]}")

        code = self._get_code_example(concept)
        if code and self.subject in ["python", "javascript"]:
            lang = self.subject
            parts.append(f"\n**Code Example:**\n```{lang}\n{code}\n```")

        return "\n".join(parts)

    def _get_code_example(self, concept):
        python_examples = {
            "variables":   "# Variables store data\nname = 'Alice'      # string\nage = 30            # integer\nheight = 5.6        # float\nis_student = True   # boolean\nprint(name, age)    # Alice 30",
            "data_types":  "# Python data types\nmy_int    = 42\nmy_float  = 3.14\nmy_str    = 'Hello!'\nmy_bool   = True\nmy_list   = [1, 2, 3]\nmy_dict   = {'name': 'Alice', 'age': 30}\nprint(type(my_int))  # <class 'int'>",
            "functions":   "# Defining and using functions\ndef greet(name, greeting='Hello'):\n    \"\"\"Returns a personalized greeting\"\"\"\n    return f'{greeting}, {name}!'\n\nresult  = greet('Alice')        # 'Hello, Alice!'\nresult2 = greet('Bob', 'Hi')   # 'Hi, Bob!'\nprint(result)",
            "loops":       "# For loop - iterating sequences\nfruits = ['apple', 'banana', 'cherry']\nfor fruit in fruits:\n    print(f'I love {fruit}')\n\n# While loop - condition based\ncount = 0\nwhile count < 3:\n    print(f'Count: {count}')\n    count += 1",
            "classes":     "# Defining a class\nclass Dog:\n    def __init__(self, name, breed):\n        self.name  = name    # attribute\n        self.breed = breed\n\n    def bark(self):           # method\n        return f'{self.name} says: Woof!'\n\n# Creating an instance\nrex = Dog('Rex', 'Labrador')\nprint(rex.bark())  # Rex says: Woof!",
            "decorators":  "import functools, time\n\ndef timer(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        start  = time.time()\n        result = func(*args, **kwargs)\n        elapsed = time.time() - start\n        print(f'{func.__name__} took {elapsed:.3f}s')\n        return result\n    return wrapper\n\n@timer\ndef slow_function():\n    time.sleep(0.1)"
        }
        js_examples = {
            "variables":   "// Three ways to declare\nlet   age   = 25;          // can change\nconst NAME  = 'Alice';     // cannot reassign\nvar   count = 0;           // old way, avoid\n\nage = 26;    // OK\n// NAME = 'Bob'; // TypeError!",
            "functions":   "// Regular function\nfunction double(n) {\n  return n * 2;\n}\n\n// Arrow function\nconst doubleArrow = (n) => n * 2;\n\n// Callback example\n[1,2,3].map(n => n * 2); // [2,4,6]",
            "promises":    "// Using async/await\nasync function fetchUser(id) {\n  try {\n    const response = await fetch(`/api/users/${id}`);\n    const user     = await response.json();\n    return user;\n  } catch (error) {\n    console.error('Failed:', error);\n  }\n}"
        }
        if self.subject == "python":
            return python_examples.get(concept, "")
        elif self.subject == "javascript":
            return js_examples.get(concept, "")
        return ""

    def get_socratic_question(self, concept):
        qs = (KNOWLEDGE_BASE.get(self.subject, {})
              .get("socratic_questions", {})
              .get(concept, []))
        if qs:
            return random.choice(qs)
        return f"Why do you think {concept} works the way it does? What problem does it solve?"

    def get_exercise(self, concept):
        ex = (KNOWLEDGE_BASE.get(self.subject, {})
              .get("exercises", {})
              .get(concept))
        if ex:
            return ex
        return {
            "question": f"Write a brief explanation of {concept} in your own words, then provide a small example.",
            "hints": ["Think about what it does", "Think about when you'd use it", "Consider a real-world analogy"],
            "solution": "Focus on demonstrating core understanding of the concept."
        }

    def get_hint(self, concept):
        hints = {
            "variables":   "Think of a variable as a sticky note 📝 - write a label on it and stick your data to it.",
            "data_types":  "Each type serves a purpose: use int for counting, float for measuring, str for text, bool for yes/no decisions.",
            "functions":   "A function is like a recipe 🍳 - define the steps once, execute them many times with different inputs.",
            "loops":       "Ask: 'Do I know exactly how many times?' → for-loop. 'Repeat until something changes?' → while-loop.",
            "classes":     "Ask: 'What does my object HAVE?' (attributes) and 'What can it DO?' (methods).",
            "decorators":  "A decorator is a function that takes a function and returns a modified function. Start with the wrapper pattern.",
            "limits":      "Think of approaching a value like walking toward a wall - limits describe where you're heading, not where you stop.",
            "derivatives": "The derivative is your instantaneous rate of change - like your speedometer reading at this exact moment.",
            "integrals":   "Integration is accumulation - adding up infinite tiny slices to get a total area or quantity.",
            "promises":    "A Promise is like a restaurant order ticket - confirmation now, actual result delivered later."
        }
        return hints.get(concept, f"Break {concept} into its simplest parts and think about what problem it solves.")


class MetacognitionCoachAgent:
    def get_reflection(self, profile):
        if profile.total_interactions < 3:
            return "What do you already know about this topic? What are you hoping to learn?"
        acc = profile.correct_responses / max(profile.total_interactions, 1)
        if acc > 0.8:
            return f"You're excelling! What strategy has helped you understand {profile.subject}?"
        elif acc > 0.5:
            return "Good progress! What's clicking, and what still feels unclear?"
        else:
            return "Learning is challenging! Would you prefer more examples, a slower pace, or a different explanation?"

    def should_take_break(self, profile):
        recent = profile.session_history[-5:]
        if len(recent) < 5:
            return False
        bad = sum(1 for h in recent
                  if h.get("quality") in ["incorrect", "confused"])
        return bad >= 3

    def get_progress_insight(self, profile):
        insights = []
        acc = profile.correct_responses / max(profile.total_interactions, 1)
        if profile.mastered_concepts:
            insights.append(f"Mastered: {', '.join(profile.mastered_concepts)}")
        if acc > 0.7:
            insights.append(f"Strong performance at {acc:.0%} accuracy")
        elif acc > 0.4:
            insights.append(f"Building knowledge at {acc:.0%} accuracy")
        style_map = {
            LearningStyle.VISUAL:        "You learn best with visual analogies and mental pictures",
            LearningStyle.ANALYTICAL:    "You're analytical - you love understanding the 'why'",
            LearningStyle.EXAMPLE_BASED: "You learn best through concrete examples and practice",
            LearningStyle.SOCRATIC:      "You engage deeply with questions - great critical thinking!"
        }
        if profile.learning_style in style_map:
            insights.append(style_map[profile.learning_style])
        return insights

# ============================================================
# ORCHESTRATOR
# ============================================================

class PersonalTutorOrchestrator:
    def __init__(self, learner_name, subject):
        self.profile              = LearnerProfile(name=learner_name, subject=subject)
        self.assessor             = AssessorAgent()
        self.style_detector       = LearningStyleDetectorAgent()
        self.curriculum_planner   = CurriculumPlannerAgent(subject)
        self.content_generator    = ContentGeneratorAgent(subject)
        self.metacognition_coach  = MetacognitionCoachAgent()
        self.current_concept      = None
        self.interaction_count    = 0
        self.phase                = "initial"
        self.pending_socratic     = False

    # ── serialisation ──────────────────────────────────────────
    def to_dict(self):
        return {
            "profile": {
                "name":               self.profile.name,
                "subject":            self.profile.subject,
                "session_id":         self.profile.session_id,
                "learning_style":     self.profile.learning_style.value,
                "current_level":      self.profile.current_level.value,
                "struggle_points":    self.profile.struggle_points,
                "mastered_concepts":  self.profile.mastered_concepts,
                "session_history":    self.profile.session_history,
                "confidence_score":   self.profile.confidence_score,
                "engagement_score":   self.profile.engagement_score,
                "total_interactions": self.profile.total_interactions,
                "correct_responses":  self.profile.correct_responses,
                "hints_requested":    self.profile.hints_requested,
            },
            "current_concept":   self.current_concept,
            "interaction_count": self.interaction_count,
            "phase":             self.phase,
            "pending_socratic":  self.pending_socratic,
            "style_signals": {
                s.value: len(v) for s, v in self.style_detector.signals.items()
            }
        }

    @classmethod
    def from_dict(cls, data):
        p   = data["profile"]
        obj = cls(p["name"], p["subject"])
        obj.profile.session_id         = p["session_id"]
        obj.profile.learning_style     = LearningStyle(p["learning_style"])
        obj.profile.current_level      = DifficultyLevel(p["current_level"])
        obj.profile.struggle_points    = p["struggle_points"]
        obj.profile.mastered_concepts  = p["mastered_concepts"]
        obj.profile.session_history    = p["session_history"]
        obj.profile.confidence_score   = p["confidence_score"]
        obj.profile.engagement_score   = p["engagement_score"]
        obj.profile.total_interactions = p["total_interactions"]
        obj.profile.correct_responses  = p["correct_responses"]
        obj.profile.hints_requested    = p["hints_requested"]
        obj.current_concept            = data["current_concept"]
        obj.interaction_count          = data["interaction_count"]
        obj.phase                      = data["phase"]
        obj.pending_socratic           = data.get("pending_socratic", False)
        for style_val, count in data.get("style_signals", {}).items():
            try:
                style = LearningStyle(style_val)
                obj.style_detector.signals[style] = [1] * count
            except Exception:
                pass
        return obj

    # ── public API ─────────────────────────────────────────────
    def get_welcome_message(self):
        return {
            "type":    "welcome",
            "content": (
                f"Welcome, **{self.profile.name}**! "
                f"I'm your PersonalTutor AI for **{self.profile.subject.upper()}**.\n\n"
                f"Before we dive in, tell me:\n"
                f"1. What do you already know about {self.profile.subject}?\n"
                f"2. What's your main goal for learning it?\n\n"
                f"Even saying 'nothing yet' is a perfect starting point!"
            ),
            "agent_status": self._get_agent_status()
        }

    def process_message(self, user_input):
        self.interaction_count      += 1
        self.profile.total_interactions += 1

        self.style_detector.analyze(user_input)
        self.profile.learning_style = self.style_detector.get_dominant()

        needs_break = self.metacognition_coach.should_take_break(self.profile)

        if self.phase == "initial":
            response = self._handle_initial(user_input)
        elif self.pending_socratic:
            response = self._handle_socratic_response(user_input)
        elif self.current_concept:
            response = self._handle_concept(user_input)
        else:
            response = self._start_concept()

        if needs_break and self.interaction_count % 8 == 0:
            response["break_suggestion"] = True

        response["agent_status"]  = self._get_agent_status()
        response["profile_update"] = self._get_profile_stats()
        return response

    def handle_command(self, command):
        cmd = command.lower().strip()

        if cmd == "hint":
            self.profile.hints_requested += 1
            if self.current_concept:
                hint = self.content_generator.get_hint(self.current_concept)
                return self._wrap(
                    "hint",
                    f"**💡 Hint for {self.current_concept}:**\n\n{hint}\n\n"
                    f"Does this help? Try explaining it back to me!"
                )
            return self._wrap("hint", "Start a concept first and I'll give targeted hints!")

        if cmd == "exercise":
            if self.current_concept:
                ex   = self.content_generator.get_exercise(self.current_concept)
                ht   = "\n".join(f"  {i+1}. {h}"
                                 for i, h in enumerate(ex["hints"]))
                return self._wrap(
                    "exercise",
                    f"**💪 Practice Exercise: {self.current_concept.upper()}**\n\n"
                    f"{ex['question']}\n\n**Hints:**\n{ht}\n\n"
                    f"Write your solution and I'll evaluate it!"
                )
            return self._wrap("exercise", "Learn a concept first, then we'll practice!")

        if cmd == "skip":
            if self.current_concept:
                skipped = self.current_concept
                self.profile.struggle_points.append(self.current_concept)
                self.current_concept  = None
                self.pending_socratic = False
                resp = self._start_concept()
                resp["content"] = (
                    f"**⏭️ Skipping {skipped}** (we can revisit later)\n\n"
                    + resp["content"]
                )
                return resp
            return self._wrap("info", "Nothing to skip right now!")

        if cmd == "progress":
            return self._wrap("progress", self._generate_progress_report())

        if cmd == "example":
            if self.current_concept:
                code = self.content_generator._get_code_example(self.current_concept)
                if code:
                    lang = self.profile.subject
                    return self._wrap(
                        "example",
                        f"**📝 Code Example: {self.current_concept.upper()}**\n\n"
                        f"```{lang}\n{code}\n```\n\n"
                        f"Want me to walk through this line by line?"
                    )
            return self._wrap("example", "Choose a concept first and I'll show you examples!")

        return self._wrap("info",
                          "Unknown command. Try: hint · exercise · example · skip · progress")

    # ── private helpers ────────────────────────────────────────
    def _wrap(self, msg_type, content):
        return {
            "type":           msg_type,
            "content":        content,
            "agent_status":   self._get_agent_status(),
            "profile_update": self._get_profile_stats()
        }

    def _handle_initial(self, user_input):
        r = user_input.lower()
        if any(w in r for w in ["nothing", "beginner", "new", "never", "no experience", "zero"]):
            self.profile.current_level = DifficultyLevel.BEGINNER
            lvl = "Perfect! We'll build from the very ground up — no prior knowledge assumed."
        elif any(w in r for w in ["some", "little", "basic", "started", "basics"]):
            self.profile.current_level = DifficultyLevel.ELEMENTARY
            lvl = "Great! I'll assess what you know and build from there."
        elif any(w in r for w in ["familiar", "know", "used", "worked", "intermediate"]):
            self.profile.current_level = DifficultyLevel.INTERMEDIATE
            lvl = "Excellent! Let's find your specific gaps and fill them."
        elif any(w in r for w in ["experienced", "advanced", "professional", "years"]):
            self.profile.current_level = DifficultyLevel.ADVANCED
            lvl = "Impressive! Let's tackle advanced concepts and edge cases."
        else:
            self.profile.current_level = DifficultyLevel.BEGINNER
            lvl = "Let's start from the fundamentals and go at your pace."

        self.phase = "learning"
        start = self._start_concept()
        return {
            "type":           "assessment_complete",
            "content":        f"**{lvl}**\n\nI've calibrated your learning path!\n\n---\n\n{start['content']}",
            "level_detected": self.profile.current_level.name,
            "agent_status":   self._get_agent_status(),
            "profile_update": self._get_profile_stats()
        }

    def _start_concept(self):
        nxt = self.curriculum_planner.get_next_concept(
            self.profile.mastered_concepts, self.profile.current_level
        )
        if not nxt:
            return self._wrap(
                "completion",
                f"🎊 **Amazing! You've covered all {self.profile.subject} concepts!**\n\n"
                f"You're ready to build real projects. Type 'progress' for your achievement summary!"
            )

        self.current_concept = nxt
        path = self.curriculum_planner.get_learning_path(self.profile.mastered_concepts)

        explanation = self.content_generator.generate_explanation(
            nxt, self.profile.learning_style,
            self.profile.current_level, self.profile.struggle_points
        )
        check_q  = self._check_question(nxt)
        path_str = " → ".join(path[:4]) if path else "Course complete!"

        return {
            "type":          "new_concept",
            "concept":       nxt,
            "content":       (
                f"## 📚 New Concept: {nxt.upper()}\n\n"
                f"{explanation}\n\n---\n"
                f"📍 **Your Path:** {path_str}\n\n---\n\n"
                f"### 🎯 Check for Understanding:\n{check_q}"
            ),
            "learning_path": path,
            "agent_status":  self._get_agent_status(),
            "profile_update": self._get_profile_stats()
        }

    def _handle_concept(self, user_input):
        concept_data = (KNOWLEDGE_BASE.get(self.profile.subject, {})
                        .get("concepts", {})
                        .get(self.current_concept, {}))
        expected     = concept_data.get("key_points", [])
        assessment   = self.assessor.evaluate_response(
            self._check_question(self.current_concept),
            user_input, self.current_concept,
            self.profile.subject, expected
        )

        self.profile.session_history.append({
            "concept": self.current_concept,
            "quality": assessment.quality.value,
            "score":   assessment.score
        })

        if assessment.quality in [ResponseQuality.EXCELLENT, ResponseQuality.GOOD]:
            self.profile.correct_responses  += 1
            self.profile.confidence_score    = min(1.0, self.profile.confidence_score + 0.1)
        else:
            self.profile.confidence_score    = max(0.1, self.profile.confidence_score - 0.05)
            self.profile.struggle_points.append(self.current_concept)

        if (len(self.profile.mastered_concepts) >= 2
                and self.profile.confidence_score > 0.7):
            cv = self.profile.current_level.value
            if cv < 5:
                self.profile.current_level = DifficultyLevel(cv + 1)

        return self._build_teaching_response(assessment, user_input)

    def _handle_socratic_response(self, user_input):
        self.pending_socratic = False
        if len(user_input) > 20:
            self.profile.correct_responses += 1
        nxt = self._start_concept()
        return {
            "type":          "socratic_followup",
            "content":       (
                f"**Great reflection!** 🧠\n\n"
                f"That shows deep thinking!\n\n---\n\nNow let's move forward!\n\n"
                + nxt["content"]
            ),
            "learning_path": nxt.get("learning_path", []),
            "agent_status":  self._get_agent_status(),
            "profile_update": self._get_profile_stats()
        }

    def _build_teaching_response(self, assessment, user_input):
        q       = assessment.quality
        concept = self.current_concept

        if q == ResponseQuality.EXCELLENT:
            if concept not in self.profile.mastered_concepts:
                self.profile.mastered_concepts.append(concept)
            socratic          = self.content_generator.get_socratic_question(concept)
            self.pending_socratic = True
            self.current_concept  = None
            return {
                "type":    "excellent",
                "content": (
                    f"### 🌟 Excellent Understanding!\n\n{assessment.explanation}\n\n"
                    f"✅ **{concept.upper()} marked as mastered!**\n\n---\n\n"
                    f"**🤔 Socratic Deep Dive:**\n\n*{socratic}*\n\n"
                    f"Share your thoughts — then we'll advance!"
                ),
                "mastered": concept,
                "quality":  q.value,
                "score":    assessment.score,
                "agent_status":   self._get_agent_status(),
                "profile_update": self._get_profile_stats()
            }

        if q == ResponseQuality.GOOD:
            gaps   = assessment.gaps_identified
            follow = (f"To strengthen further, think about: **{', '.join(gaps[:2])}**"
                      if gaps else "You're nearly there!")
            return {
                "type":    "good",
                "content": (
                    f"### 👍 Good Understanding!\n\n{assessment.explanation}\n\n{follow}\n\n"
                    f"**Follow-up:** Can you give me your own original example of {concept}?"
                ),
                "quality": q.value, "score": assessment.score,
                "agent_status": self._get_agent_status(),
                "profile_update": self._get_profile_stats()
            }

        if q == ResponseQuality.PARTIAL:
            hint = self.content_generator.get_hint(concept)
            return {
                "type":    "partial",
                "content": (
                    f"### 🔄 Partial Understanding\n\n{assessment.explanation}\n\n"
                    f"{hint}\n\n**Missing pieces:**\n{self._explain_gaps(assessment.gaps_identified)}\n\n"
                    f"Try explaining {concept} again with this in mind!"
                ),
                "quality": q.value, "score": assessment.score,
                "agent_status": self._get_agent_status(),
                "profile_update": self._get_profile_stats()
            }

        if q == ResponseQuality.CONFUSED:
            hint = self.content_generator.get_hint(concept)
            return {
                "type":    "confused",
                "content": (
                    f"### 🤝 Let's Work Through This Together!\n\n"
                    f"Confusion is totally normal — you're at the edge of your knowledge!\n\n"
                    f"{hint}\n\n"
                    f"**Simpler question:** {self._simpler_question(concept)}\n\n"
                    f"No pressure — take your time!"
                ),
                "quality": q.value, "score": assessment.score,
                "agent_status": self._get_agent_status(),
                "profile_update": self._get_profile_stats()
            }

        # INCORRECT
        concept_data   = (KNOWLEDGE_BASE.get(self.profile.subject, {})
                          .get("concepts", {}).get(concept, {}))
        misconceptions = concept_data.get("common_misconceptions", [])
        mc_text        = (f"\n\n**Common misconception cleared:** {misconceptions[0]}"
                          if misconceptions else "")
        return {
            "type":    "incorrect",
            "content": (
                f"### 🔧 Not Quite — Let's Correct This!\n\n"
                f"{assessment.explanation}{mc_text}\n\n"
                f"{self.content_generator.get_hint(concept)}\n\n"
                f"**Try again:** {self._check_question(concept)}"
            ),
            "quality": q.value, "score": assessment.score,
            "agent_status": self._get_agent_status(),
            "profile_update": self._get_profile_stats()
        }

    def _explain_gaps(self, gaps):
        defs = {
            "return":   "**return**: Sends a value back from a function to the caller",
            "self":     "**self**: Refers to the specific instance — Python passes it automatically",
            "scope":    "**scope**: Variables inside functions only exist within those functions",
            "iterate":  "**iterate**: Going through each element one by one",
            "instance": "**instance**: A specific object created from a class blueprint"
        }
        lines = [f"• {defs[g]}" for g in gaps[:3] if g in defs]
        if not lines:
            lines = [f"• Review: {', '.join(gaps[:3])}"]
        return "\n".join(lines)

    def _check_question(self, concept):
        questions = {
            "variables":   "In your own words, what is a variable and why do we need them?",
            "data_types":  "What's the difference between an integer and a float? When would you use a string vs a boolean?",
            "functions":   "Why would you use a function instead of writing the same code twice? What's the role of 'return'?",
            "loops":       "Describe a real-life situation like a for-loop, and another like a while-loop.",
            "classes":     "What's the difference between a class and an object? What does 'self' refer to?",
            "decorators":  "What problem do decorators solve? Explain the wrapper pattern in your own words.",
            "limits":      "What does it mean for a function to 'approach' a value? Give an intuitive example.",
            "derivatives": "If you're driving, what real-world quantity represents the derivative of your position?",
            "integrals":   "How would you explain integration to someone who has never studied calculus?",
            "promises":    "What problem do Promises solve in JavaScript? How does async/await relate?"
        }
        return questions.get(concept, f"Explain {concept} in your own words and give an example.")

    def _simpler_question(self, concept):
        simpler = {
            "variables":   "Forget code — if I say 'let x equal 5', what do you think x represents?",
            "functions":   "In everyday life, what's something you do repeatedly that could be a 'recipe'?",
            "classes":     "Think of 'Car'. What info do all cars share? What actions can all cars do?",
            "loops":       "How would you describe reading every page in a book, in plain English?",
            "decorators":  "Have you added extra steps to a task without changing the task itself? Like gift-wrapping?",
            "limits":      "If you keep halving the distance to a wall, will you ever reach it? What number are you approaching?"
        }
        return simpler.get(concept, f"What do you think {concept} is used for, in plain English?")

    def _generate_progress_report(self):
        acc      = self.profile.correct_responses / max(self.profile.total_interactions, 1)
        filled   = int(acc * 20)
        bar      = "█" * filled + "░" * (20 - filled)
        all_c    = self.curriculum_planner.get_all_concepts()
        mastered = len(self.profile.mastered_concepts)
        total    = len(all_c)
        path     = self.curriculum_planner.get_learning_path(self.profile.mastered_concepts)
        style_desc = {
            LearningStyle.VISUAL:        "Visual learner — prefers diagrams and analogies",
            LearningStyle.ANALYTICAL:    "Analytical — loves understanding the 'why'",
            LearningStyle.EXAMPLE_BASED: "Example-based — learns best through practice",
            LearningStyle.SOCRATIC:      "Deep thinker — engages strongly with questions",
            LearningStyle.UNKNOWN:       "Style still being detected..."
        }
        insights = self.metacognition_coach.get_progress_insight(self.profile)
        insights_text = "\n".join(f"• {i}" for i in insights) or "• Keep going!"
        upcoming = " → ".join(path[:3]) if path else "All concepts covered!"
        return (
            f"## 📊 Your Learning Progress\n\n"
            f"**Learner:** {self.profile.name} | **Subject:** {self.profile.subject.upper()}\n\n"
            f"### Performance\n"
            f"**Accuracy:** [{bar}] {acc:.0%}\n"
            f"**Confidence:** {self.profile.confidence_score:.0%} | "
            f"**Level:** {self.profile.current_level.name}\n"
            f"**Exchanges:** {self.profile.total_interactions} | "
            f"**Hints Used:** {self.profile.hints_requested}\n\n"
            f"### Concept Mastery ({mastered}/{total})\n"
            f"✅ **Mastered:** {', '.join(self.profile.mastered_concepts) or 'Building foundation...'}\n"
            f"🔄 **Current:** {self.current_concept or 'Between concepts'}\n"
            f"📍 **Upcoming:** {upcoming}\n\n"
            f"### Learning Style\n"
            f"🎨 {style_desc.get(self.profile.learning_style, 'Being detected...')}\n\n"
            f"### AI Insights\n{insights_text}\n\n"
            f"### Struggle Areas\n"
            f"{', '.join(set(self.profile.struggle_points[-3:])) or '✨ None detected!'}"
        )

    def _get_agent_status(self):
        acc       = self.profile.correct_responses / max(self.profile.total_interactions, 1)
        style_conf = self.style_detector.get_confidence()
        nxt       = self.curriculum_planner.get_next_concept(
            self.profile.mastered_concepts, self.profile.current_level
        ) or "complete"
        return {
            "assessor":            {"status": "active", "evaluations": len(self.assessor.evaluation_history)},
            "style_detector":      {"status": "active", "detected": self.profile.learning_style.value, "confidence": f"{style_conf:.0%}"},
            "curriculum_planner":  {"status": "active", "next": nxt},
            "content_generator":   {"status": "active", "style_adapted": self.profile.learning_style.value},
            "metacognition_coach": {"status": "active", "accuracy": f"{acc:.0%}", "confidence": f"{self.profile.confidence_score:.0%}"}
        }

    def _get_profile_stats(self):
        acc      = self.profile.correct_responses / max(self.profile.total_interactions, 1)
        all_c    = self.curriculum_planner.get_all_concepts()
        return {
            "accuracy":        round(acc * 100),
            "confidence":      round(self.profile.confidence_score * 100),
            "level":           self.profile.current_level.name,
            "mastered":        len(self.profile.mastered_concepts),
            "total_concepts":  len(all_c),
            "mastered_list":   self.profile.mastered_concepts,
            "current_concept": self.current_concept,
            "learning_style":  self.profile.learning_style.value,
            "interactions":    self.profile.total_interactions,
            "hints_used":      self.profile.hints_requested,
            "struggle_points": list(set(self.profile.struggle_points[-3:]))
        }

# ============================================================
# IN-MEMORY SESSION STORE
# ============================================================
tutors: dict[str, PersonalTutorOrchestrator] = {}

# ============================================================
# FLASK ROUTES
# ============================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_session():
    data    = request.json or {}
    name    = (data.get('name') or 'Learner').strip() or 'Learner'
    subject = data.get('subject', 'python').lower()
    if subject not in KNOWLEDGE_BASE:
        subject = 'python'

    session_id          = str(uuid.uuid4())
    session['sid']      = session_id

    tutor               = PersonalTutorOrchestrator(name, subject)
    tutors[session_id]  = tutor

    return jsonify({"session_id": session_id, "message": tutor.get_welcome_message()})

@app.route('/api/message', methods=['POST'])
def send_message():
    data       = request.json or {}
    session_id = session.get('sid') or data.get('session_id')
    if not session_id:
        return jsonify({"error": "No active session"}), 400

    tutor = tutors.get(session_id)
    if not tutor:
        return jsonify({"error": "Session not found — please start a new one"}), 404

    user_input = (data.get('message') or '').strip()
    if not user_input:
        return jsonify({"error": "Empty message"}), 400

    return jsonify(tutor.process_message(user_input))

@app.route('/api/command', methods=['POST'])
def send_command():
    data       = request.json or {}
    session_id = session.get('sid') or data.get('session_id')
    if not session_id:
        return jsonify({"error": "No active session"}), 400

    tutor = tutors.get(session_id)
    if not tutor:
        return jsonify({"error": "Session not found"}), 404

    command = (data.get('command') or '').strip()
    return jsonify(tutor.handle_command(command))

@app.route('/api/status', methods=['GET'])
def get_status():
    session_id = session.get('sid')
    if not session_id:
        return jsonify({"error": "No active session"}), 400
    tutor = tutors.get(session_id)
    if not tutor:
        return jsonify({"error": "Session not found"}), 404
    return jsonify({
        "agent_status":  tutor._get_agent_status(),
        "profile":       tutor._get_profile_stats()
    })

# ── run ───────────────────────────────────────────────────────
if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    print("\n🧠 PersonalTutor AI Server")
    print("=" * 35)
    print("✅ Flask server starting...")
    print("🌐 Open: http://localhost:5000")
    print("=" * 35 + "\n")
    app.run(debug=True, port=5000)
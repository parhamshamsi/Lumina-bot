from questions import QUESTION_BANK

AXIS_CONFIG = {
    "tech": {
        "categories": ["Logic & Analysis", "Creativity", "Teamwork", "Speed & Risk", "Persistence"],
        "title": "Mind Architecture Profile",
    },
    "psycho": {
        "categories": ["Extroversion", "Intuition", "Logic", "Flexibility", "Emotion"],
        "title": "Personality Profile",
    },
    "team": {
        "categories": ["Leadership", "Empathy", "Execution", "Communication", "Conflict Mgmt"],
        "title": "Team Dynamics Profile",
    },
}

# Tuple indices match AXIS_CONFIG[test_type]["categories"] order.
TAG_WEIGHTS = {
    "tech": {
        # Q1
        "Hyper-focus": (2, 0, 0, 1, 3),
        "Structured": (3, 0, 1, 0, 2),
        "Adaptive": (1, 2, 1, 3, 1),
        # Q2
        "Analytical": (3, 1, 0, 0, 2),
        "Resourceful": (2, 1, 1, 2, 1),
        "Intuitive": (0, 3, 0, 2, 0),
        # Q3
        "Commander": (2, 0, 2, 2, 2),
        "Independent": (2, 2, 0, 1, 2),
        "Empathic": (0, 1, 3, 0, 1),
        # Q4
        "Self-Driven": (1, 0, 0, 2, 3),
        "Goal-Oriented": (2, 0, 1, 1, 3),
        "Community-Driven": (0, 1, 3, 0, 2),
        # Q5
        "Visual": (1, 3, 0, 1, 0),
        "Kinesthetic": (1, 2, 0, 3, 2),
        "Textual-Logical": (3, 0, 0, 0, 2),
        # Q6
        "Cautious": (3, 0, 1, 0, 2),
        "Bold": (0, 2, 0, 3, 1),
        "Collaborative": (1, 1, 3, 1, 1),
        # Q7
        "Defensive-Logical": (2, 0, 0, 1, 2),
        "Sensitive": (0, 2, 2, 0, 0),
        "Pragmatic": (3, 1, 1, 1, 2),
        # Q8
        "Organized": (3, 0, 1, 0, 2),
        "Organized-Chaos": (1, 3, 0, 2, 1),
        "Cyclical": (1, 1, 1, 2, 0),
        # Q9
        "Conventional": (2, 0, 1, 0, 2),
        "Creator": (1, 3, 0, 2, 2),
        "Innovator": (2, 3, 1, 3, 1),
        # Q10
        "Macro-Thinker": (2, 3, 1, 1, 1),
        "Micro-Thinker": (3, 0, 0, 0, 3),
        "User-Centric": (1, 2, 3, 1, 1),
        # Q11
        "Proactive": (2, 0, 1, 2, 3),
        "Mood-Dependent": (0, 2, 0, 1, 0),
        "Adrenaline-Junkie": (0, 2, 0, 3, 1),
        # Q12
        "First-Principles": (3, 1, 0, 0, 3),
        "Synthesizer": (2, 2, 1, 2, 0),
        "Experiential": (1, 2, 1, 3, 2),
        # Q13
        "Direct-Debater": (3, 0, 0, 2, 1),
        "Peacemaker": (0, 1, 3, 0, 1),
        "Systematizer": (3, 1, 2, 1, 2),
        # Q14
        "Visionary": (1, 3, 1, 3, 2),
        "Incrementalist": (2, 0, 1, 0, 3),
        "Opportunist": (1, 2, 2, 3, 0),
        # Q15
        "Relentless": (1, 0, 0, 1, 3),
        "Reflective": (3, 1, 1, 0, 2),
        "Pivot-Ready": (1, 3, 1, 3, 1),
        # Q16
        "Metaphorical": (0, 3, 2, 1, 0),
        "Step-by-Step": (3, 0, 2, 0, 2),
        "Literal-Demonstrator": (2, 1, 1, 2, 1),
        # Q17
        "Deep-Worker": (2, 1, 0, 0, 3),
        "Extroverted-Thinker": (1, 2, 3, 2, 0),
        "Hybrid-Thinker": (2, 2, 2, 1, 2),
        # Q18
        "Lawful": (2, 0, 2, 0, 2),
        "Pragmatic-Rebel": (2, 2, 1, 3, 1),
        "Disruptor": (0, 3, 0, 3, 2),
        # Q19
        "Specialist": (3, 0, 0, 0, 3),
        "Generalist": (1, 3, 1, 3, 0),
        "Practical-Learner": (2, 1, 1, 2, 1),
        # Q20
        "Perfectionist": (3, 1, 0, 0, 3),
        "Impact-Driven": (1, 2, 3, 2, 2),
        "Process-Lover": (2, 3, 0, 1, 2),
        # Q21
        "Optimizer-Mind": (3, 1, 0, 1, 3),
        "Lateral-Thinker": (1, 3, 1, 3, 1),
        "Resource-Dependent": (1, 0, 1, 0, 0),
        # Q22
        "Ambiguity-Thriving": (1, 3, 1, 3, 2),
        "Clarity-Seeker": (3, 0, 2, 0, 1),
        "Structure-Dependent": (1, 0, 1, 0, 0),
        # Q23
        "Rapid-Prototyper": (1, 2, 0, 3, 2),
        "Conceptual-Planner": (3, 2, 0, 0, 2),
        "External-Processor": (0, 2, 3, 2, 0),
        # Q24
        "Scientific-Mindset": (3, 2, 1, 2, 2),
        "Error-Averse": (1, 0, 0, 0, 1),
        "Risk-Minimizer": (3, 0, 1, 0, 2),
        # Q25
        "Systems-Architect": (3, 2, 1, 0, 2),
        "Troubleshooter": (3, 1, 1, 3, 2),
        "Product-Visionary": (1, 3, 2, 2, 1),
    },
    "psycho": {
        # Q1
        "Extrovert": (3, 1, 0, 2, 2),
        "Introvert": (0, 2, 2, 1, 1),
        "Ambivert": (2, 1, 1, 2, 2),
        # Q2
        "Sensing": (1, 0, 3, 0, 0),
        "Intuition": (1, 3, 0, 2, 2),
        # Q3
        "Thinking": (0, 1, 3, 1, 0),
        "Feeling": (2, 1, 0, 2, 3),
        # Q4
        "Judging": (1, 0, 2, 0, 0),
        "Perceiving": (1, 2, 0, 3, 1),
        # Q5
        "Fixer": (1, 1, 3, 1, 0),
        "Empath": (2, 1, 0, 2, 3),
        # Q6
        "Practical": (1, 0, 3, 1, 0),
        "Abstract": (0, 3, 1, 2, 2),
        # Q7
        "Structured": (1, 0, 3, 0, 0),
        "Flexible": (1, 2, 0, 3, 1),
        # Q8
        "Aggressive-Stress": (2, 0, 1, 1, 3),
        "Withdraw-Stress": (0, 1, 1, 1, 2),
        "Robotic-Stress": (0, 1, 3, 0, 0),
        # Q9
        "Fear-Failure": (1, 1, 3, 0, 1),
        "Fear-Rejection": (2, 1, 0, 2, 3),
        "Fear-Control": (0, 2, 2, 0, 1),
        # Q10
        "Warm": (3, 1, 0, 2, 3),
        "Cold-Logical": (0, 1, 3, 0, 0),
        "Mysterious": (0, 3, 1, 1, 1),
        # Q11
        "Grateful-Open": (3, 1, 0, 2, 3),
        "Reciprocity-Driven": (1, 1, 2, 1, 1),
        "Skeptical-Guarded": (0, 2, 3, 0, 0),
        # Q12
        "Justice-Fighter": (3, 1, 0, 2, 3),
        "Strategic-Advocate": (1, 2, 3, 1, 1),
        "Self-Preserving": (0, 0, 2, 1, 0),
        # Q13
        "Nostalgic-Reflective": (0, 2, 1, 1, 3),
        "Future-Focused": (2, 3, 2, 2, 0),
        "Pragmatic-Memory": (1, 1, 3, 1, 1),
        # Q14
        "Celebratory": (3, 1, 0, 2, 3),
        "Restless-Achiever": (2, 2, 3, 1, 0),
        "Detached-Achiever": (0, 2, 2, 1, 1),
        # Q15
        "Truth-Seeker": (1, 2, 3, 0, 1),
        "Autonomy-Seeker": (1, 2, 1, 3, 1),
        "Connection-Seeker": (3, 1, 0, 2, 3),
        # Q16
        "Non-Conformist": (2, 2, 2, 2, 1),
        "Socratic-Challenger": (1, 3, 3, 2, 0),
        "Harmony-Keeper": (1, 0, 0, 2, 3),
        # Q17
        "Competence-Based": (1, 1, 3, 1, 0),
        "Validation-Based": (3, 0, 0, 2, 3),
        "Integrity-Based": (1, 2, 2, 1, 2),
        # Q18
        "Self-Actualizer": (0, 3, 3, 1, 1),
        "Comfort-Seeker": (0, 1, 1, 2, 2),
        "Experience-Seeker": (3, 2, 0, 3, 2),
        # Q19
        "Traditionalist": (1, 0, 2, 0, 1),
        "Selective-Rational": (1, 2, 3, 2, 0),
        "Rebellious-Spirit": (2, 3, 0, 3, 2),
        # Q20
        "Quiet-Cutter": (0, 1, 2, 0, 1),
        "Direct-Confronter": (3, 1, 2, 2, 2),
        "Forgiving-Nature": (2, 1, 0, 3, 3),
        # Q21
        "Strategic-Worldview": (1, 2, 3, 1, 0),
        "Aesthetic-Worldview": (1, 3, 0, 3, 3),
        "Altruistic-Worldview": (3, 1, 0, 2, 3),
        # Q22
        "Introspective-Writer": (0, 3, 2, 1, 2),
        "Relational-Processor": (3, 1, 0, 2, 3),
        "Action-Coper": (2, 0, 2, 2, 0),
        # Q23
        "Competitive-Fuel": (2, 1, 3, 2, 1),
        "Self-Critical": (0, 2, 2, 0, 3),
        "Self-Contained": (0, 2, 2, 2, 0),
        # Q24
        "Intuitive-Reader": (1, 3, 0, 2, 3),
        "Evidence-Based": (1, 0, 3, 0, 0),
        "Idealistic-Listener": (2, 2, 0, 2, 3),
        # Q25
        "Legacy-Driven": (3, 2, 2, 1, 1),
        "Freedom-Driven": (1, 2, 1, 3, 2),
        "Truth-Driven": (0, 3, 3, 1, 0),
    },
    "team": {
        # Q1
        "Ideator": (2, 1, 1, 3, 1),
        "Organizer": (2, 1, 3, 2, 2),
        "Result-Oriented": (3, 0, 3, 1, 2),
        # Q2
        "Doer": (1, 0, 3, 0, 0),
        "Empathic-Leader": (3, 3, 1, 3, 3),
        "Process-Follower": (0, 0, 2, 1, 2),
        # Q3
        "Debater": (2, 0, 1, 2, 1),
        "Mediator": (2, 3, 1, 3, 3),
        "Democratic": (1, 2, 1, 2, 3),
        # Q4
        "Early-Adopter": (2, 0, 3, 2, 1),
        "Critic": (1, 1, 2, 2, 2),
        "Follower": (0, 1, 1, 0, 1),
        # Q5
        "Synchronous": (2, 1, 1, 3, 2),
        "Asynchronous": (1, 0, 3, 2, 1),
        "Informal": (1, 3, 1, 3, 2),
        # Q6
        "Challenger": (3, 0, 1, 2, 2),
        "Martyr": (0, 1, 3, 0, 0),
        "Negotiator": (3, 2, 2, 3, 3),
        # Q7
        "Initiator": (3, 1, 2, 2, 1),
        "Optimizer": (1, 1, 3, 1, 2),
        "Finisher": (1, 1, 3, 1, 1),
        # Q8
        "Diplomat": (2, 3, 1, 3, 3),
        "Direct": (2, 0, 2, 2, 1),
        "Conflict-Averse": (0, 2, 1, 0, 0),
        # Q9
        "Cheerleader": (2, 3, 1, 3, 2),
        "Analyst": (1, 0, 3, 1, 2),
        "Burned-out": (0, 1, 1, 0, 0),
        # Q10
        "Speed": (2, 0, 3, 1, 1),
        "Quality": (1, 0, 3, 1, 2),
        "Culture-Builder": (2, 3, 1, 3, 3),
        # Q11
        "Mentor": (3, 3, 2, 3, 2),
        "Self-Serve-Advocate": (1, 0, 3, 1, 1),
        "Observer": (0, 1, 1, 1, 2),
        # Q12
        "Data-Challenger": (2, 1, 2, 3, 3),
        "Cautious-Executor": (0, 1, 2, 0, 1),
        "Stubborn-Advocate": (2, 0, 2, 1, 0),
        # Q13
        "Timekeeper": (3, 1, 3, 2, 2),
        "Quiet-Multitasker": (0, 0, 3, 0, 1),
        "Tension-Breaker": (1, 3, 0, 3, 3),
        # Q14
        "Accountable": (3, 2, 3, 3, 3),
        "Silent-Fixer": (1, 0, 3, 0, 1),
        "Pressure-Sensitive": (0, 1, 0, 0, 0),
        # Q15
        "Assertive-Defender": (3, 0, 1, 2, 2),
        "Private-Resolver": (2, 2, 1, 3, 3),
        "Ego-Less": (1, 3, 2, 1, 2),
        # Q16
        "Chaos-Navigator": (3, 0, 3, 2, 2),
        "Process-Driven": (1, 1, 3, 2, 2),
        "Autonomous-Worker": (1, 0, 3, 1, 1),
        # Q17
        "Boundary-Setter": (3, 1, 2, 3, 3),
        "Multitasker": (1, 0, 3, 1, 0),
        "Delegator": (3, 2, 2, 3, 2),
        # Q18
        "Presenter": (3, 1, 1, 3, 2),
        "Backstage-Builder": (0, 1, 3, 1, 1),
        "Technical-Anchor": (2, 0, 3, 2, 2),
        # Q19
        "Trust-Motivated": (2, 1, 3, 1, 2),
        "Guidance-Motivated": (1, 2, 2, 3, 2),
        "Merit-Motivated": (2, 0, 3, 1, 1),
        # Q20
        "Motivator": (3, 3, 1, 3, 3),
        "Post-Mortem-Leader": (3, 1, 3, 2, 2),
        "Emotional-Anchor": (1, 3, 1, 3, 3),
        # Q21
        "Fairness-Focused": (1, 3, 1, 2, 3),
        "Efficiency-Focused": (3, 0, 3, 1, 2),
        "Growth-Focused": (2, 2, 2, 2, 1),
        # Q22
        "Supportive-Peer": (2, 3, 2, 3, 3),
        "Solo-Sprinter": (0, 0, 3, 0, 0),
        "Task-Structurer": (3, 1, 3, 2, 2),
        # Q23
        "Documenter": (2, 2, 3, 3, 2),
        "Code-First": (1, 0, 3, 0, 1),
        "Minimalist-Doc": (1, 1, 2, 2, 1),
        # Q24
        "Agile-Adapter": (2, 1, 3, 2, 3),
        "Scope-Protector": (3, 1, 2, 3, 3),
        "Stability-Seeker": (0, 0, 1, 0, 0),
        # Q25
        "Talent-Hunter": (2, 0, 3, 1, 1),
        "Trust-Builder": (2, 3, 2, 2, 3),
        "Vision-Partner": (3, 2, 1, 3, 2),
    },
}


def _compute_bounds(test_type):
    questions = QUESTION_BANK[test_type]
    weights = TAG_WEIGHTS[test_type]
    n_axes = len(AXIS_CONFIG[test_type]["categories"])
    min_totals = [0.0] * n_axes
    max_totals = [0.0] * n_axes

    for q in questions:
        option_vectors = [weights[tag] for _, tag in q["options"]]
        for i in range(n_axes):
            col = [vec[i] for vec in option_vectors]
            min_totals[i] += min(col)
            max_totals[i] += max(col)

    return min_totals, max_totals


def calculate_scores(tags, test_type):
    """Return deterministic, normalized scores in [2.0, 10.0] mapped to axis names."""
    if test_type not in AXIS_CONFIG:
        raise ValueError(f"Unsupported test_type: {test_type}")

    categories = AXIS_CONFIG[test_type]["categories"]
    weights = TAG_WEIGHTS[test_type]
    n_axes = len(categories)
    raw = [0.0] * n_axes

    for tag in tags:
        vec = weights.get(tag)
        if vec:
            for i in range(n_axes):
                raw[i] += vec[i]

    min_totals, max_totals = _compute_bounds(test_type)
    scores = {}
    for i, name in enumerate(categories):
        span = max_totals[i] - min_totals[i]
        if span <= 0:
            normalized = 6.0
        else:
            ratio = (raw[i] - min_totals[i]) / span
            ratio = max(0.0, min(1.0, ratio))
            normalized = 2.0 + 8.0 * ratio
        scores[name] = round(normalized, 1)

    return scores


def format_scores_summary(scores):
    return ", ".join(f"{axis}: {value}/10" for axis, value in scores.items())

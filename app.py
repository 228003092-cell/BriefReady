from flask import Flask, request, render_template_string, make_response
import re

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>BriefReady | Project Brief Generator</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f5f6fc;
    color: #25243a;
}

nav {
    background: #29234f;
    color: white;
    padding: 20px 7%;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo { font-size: 25px; font-weight: bold; }
nav span { color: #c5b9ff; }

.container {
    max-width: 1100px;
    margin: 35px auto;
    padding: 0 20px;
}

.hero {
    background: linear-gradient(120deg, #342c69, #6654b5);
    color: white;
    padding: 35px;
    border-radius: 16px;
    margin-bottom: 25px;
}

.hero h1 { font-size: 32px; margin-top: 0; }
.hero p { color: #e4dfff; line-height: 1.6; }

.card {
    background: white;
    padding: 25px;
    border-radius: 13px;
    margin-bottom: 22px;
    box-shadow: 0 3px 15px rgba(30,20,70,.06);
}

h2 { color: #392e78; font-size: 21px; }

textarea {
    width: 100%;
    min-height: 110px;
    border: 1px solid #d9d6e8;
    border-radius: 9px;
    padding: 14px;
    font-size: 15px;
    font-family: Arial;
    line-height: 1.6;
    resize: vertical;
}

button {
    border: none;
    padding: 13px 22px;
    border-radius: 8px;
    cursor: pointer;
    font-weight: bold;
    margin: 7px 5px 0 0;
}

.primary {
    background: #5746a6;
    color: white;
}

.secondary {
    background: #eeeafd;
    color: #392e78;
}

button:hover { opacity: .85; }

.grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
}

.item {
    background: #faf9ff;
    border-left: 4px solid #7865c8;
    padding: 13px;
    margin: 10px 0;
    border-radius: 6px;
    line-height: 1.5;
}

.priority {
    display: inline-block;
    padding: 4px 9px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: bold;
}

.high { background: #ffe5e5; color: #b52e2e; }
.medium { background: #fff1d6; color: #986100; }
.low { background: #e4f5e9; color: #287b43; }

.check {
    padding: 10px;
    border-bottom: 1px solid #eee;
}

footer {
    text-align: center;
    padding: 25px;
    color: #777;
}

@media(max-width:700px) {
    .grid { grid-template-columns: 1fr; }
    .hero h1 { font-size: 25px; }
}
</style>
</head>

<body>

<nav>
    <div class="logo">Brief<span>Ready</span></div>
    <div>Project Clarity Tool</div>
</nav>

<div class="container">

<section class="hero">
    <h1>Turn Unclear Requests Into Clear Plans.</h1>
    <p>
    Convert informal client messages into structured project briefs.
    Identify confirmed requirements, uncover missing decisions,
    and prepare the right questions before development begins.
    </p>
</section>

<div class="card">
    <h2>01. Client Request</h2>
    <p>Paste the original project request below.</p>

    <form method="POST">
        <textarea name="message" required
        placeholder="Example: Build a modern bakery website with product images and online ordering. I need it soon.">{{ message }}</textarea>
        <button class="primary" type="submit">
        Analyse Request →
        </button>
    </form>
</div>

{% if result %}

<div class="card">
    <h2>02. Original Request</h2>
    <div class="item">{{ message }}</div>
</div>

<div class="grid">

<div class="card">
    <h2>✓ Confirmed Requirements</h2>
    {% for x in result.confirmed %}
    <div class="item">{{ x }}</div>
    {% endfor %}
</div>

<div class="card">
    <h2>! Unclear Requirements</h2>
    {% for x in result.unclear %}
    <div class="item">{{ x }}</div>
    {% endfor %}
</div>

<div class="card">
    <h2>? Missing Information</h2>
    {% for x in result.missing %}
    <div class="item">
        <strong>{{ x.name }}</strong><br>
        <span class="priority {{ x.priority }}">
        {{ x.priority|upper }} PRIORITY
        </span>
        <p>{{ x.reason }}</p>
    </div>
    {% endfor %}
</div>

<div class="card">
    <h2>Questions for the Client</h2>
    {% for x in result.questions %}
    <div class="item">
        <span class="priority {{ x.priority }}">
        {{ x.priority|upper }}
        </span>
        <p>{{ x.text }}</p>
    </div>
    {% endfor %}
</div>

</div>

<div class="card">
    <h2>03. Deliverables Checklist</h2>
    {% for x in result.checklist %}
    <div class="check">
        <label><input type="checkbox"> {{ x }}</label>
    </div>
    {% endfor %}
</div>

<div class="card">
    <h2>04. Editable Project Brief</h2>
    <p>Review and edit the generated brief before sharing it.</p>

    <textarea id="final" style="min-height:350px">{{ result.final }}</textarea>

    <button class="primary" onclick="copyBrief()">
    Copy Brief
    </button>

    <button class="secondary" onclick="downloadBrief()">
    Download Brief
    </button>

    <p id="status"></p>
</div>

{% endif %}

</div>

<footer>
    BriefReady | Clear Requirements. Better Projects.
</footer>

<script>
function copyBrief() {
    const text = document.getElementById("final").value;
    navigator.clipboard.writeText(text).then(() => {
        document.getElementById("status").innerText =
        "Brief copied successfully!";
    }).catch(() => {
        document.getElementById("final").select();
        document.execCommand("copy");
        document.getElementById("status").innerText = "Copied!";
    });
}

function downloadBrief() {
    const text = document.getElementById("final").value;
    const blob = new Blob([text], {type: "text/plain"});
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "BriefReady_Project_Brief.txt";
    link.click();
    URL.revokeObjectURL(link.href);
}
</script>

</body>
</html>
"""


def analyse(message):
    text = message.strip()
    lower = text.lower()

    confirmed = []
    unclear = []
    missing = []
    questions = []

    features = {
        "website": "Website development",
        "web application": "Web application development",
        "mobile app": "Mobile application",
        "product images": "Product image display",
        "online ordering": "Online ordering",
        "ordering": "Ordering functionality",
        "payment": "Payment functionality",
        "booking": "Booking functionality",
        "login": "User login",
        "dashboard": "Dashboard",
        "gallery": "Image gallery",
        "search": "Search functionality",
        "contact": "Contact functionality"
    }

    for keyword, description in features.items():
        if keyword in lower and description not in confirmed:
            confirmed.append(description)

    if not confirmed:
        confirmed.append(
            "A project has been requested. Its main deliverables need clarification."
        )

    if "soon" in lower or "asap" in lower or "urgent" in lower:
        unclear.append("The requested timeline is vague.")
        questions.append({
            "text": "What is the exact expected delivery date?",
            "priority": "high"
        })

    if "modern" in lower or "attractive" in lower:
        unclear.append("The expected design style needs clarification.")
        questions.append({
            "text": "Can you share design references or examples?",
            "priority": "low"
        })

    if not any(x in lower for x in ["budget", "₹", "$", "rupees"]):
        missing.append({
            "name": "Project budget",
            "priority": "high",
            "reason": "The budget determines the realistic project scope."
        })
        questions.append({
            "text": "What is your estimated project budget?",
            "priority": "high"
        })

    if not any(x in lower for x in ["deadline", "days", "weeks", "months"]):
        missing.append({
            "name": "Delivery timeline",
            "priority": "high",
            "reason": "A clear deadline is needed for project scheduling."
        })
        if not any("delivery date" in q["text"] for q in questions):
            questions.append({
                "text": "When should the project be completed?",
                "priority": "high"
            })

    if not any(x in lower for x in ["page", "pages", "screen", "screens"]):
        missing.append({
            "name": "Number of pages or screens",
            "priority": "medium",
            "reason": "This affects the amount of design and development work."
        })
        questions.append({
            "text": "How many pages or screens are required?",
            "priority": "medium"
        })

    if not any(x in lower for x in ["colour", "color", "theme", "design"]):
        missing.append({
            "name": "Design preferences",
            "priority": "low",
            "reason": "Design preferences help establish the visual direction."
        })
        questions.append({
            "text": "Do you have preferred colours or design references?",
            "priority": "low"
        })

    if not any(x in lower for x in ["payment", "upi", "card"]):
        missing.append({
            "name": "Payment requirements",
            "priority": "medium",
            "reason": "Payment integration may affect technical scope and cost."
        })
        questions.append({
            "text": "Will online payment functionality be required?",
            "priority": "medium"
        })

    if not unclear:
        unclear.append(
            "No obvious vague wording was detected. Confirm the requirements with the client."
        )

    checklist = [
        "Confirm project scope and objectives",
        "Approve required pages and features",
        "Confirm design and content requirements",
        "Agree on budget and delivery timeline",
        "Review and approve the final project brief",
        "Complete development and testing"
    ]

    final = f"""BRIEFREADY - PROJECT BRIEF

ORIGINAL CLIENT REQUEST
{text}

CONFIRMED REQUIREMENTS
{chr(10).join('- ' + x for x in confirmed)}

UNCLEAR REQUIREMENTS
{chr(10).join('- ' + x for x in unclear)}

MISSING INFORMATION
{chr(10).join('- ' + x['name'] + ' (' + x['priority'] + ' priority)' for x in missing)}

QUESTIONS FOR THE CLIENT
{chr(10).join('- ' + x['text'] for x in questions)}

DELIVERABLES CHECKLIST
{chr(10).join('- [ ] ' + x for x in checklist)}

Note: This is an automatically generated draft. Confirm all requirements with the client.
"""

    return {
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "questions": questions,
        "checklist": checklist,
        "final": final
    }


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    result = None

    if request.method == "POST":
        message = request.form.get("message", "").strip()

        if message:
            result = analyse(message)

    return render_template_string(
        PAGE, message=message, result=result
    )


if __name__ == "__main__":
    app.run(debug=True)
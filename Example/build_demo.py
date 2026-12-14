"""Create the synthetic case after 'new DEMO gs' and copying interview.txt into input/."""

import json
from pathlib import Path

case = Path("Cases/DEMO/case.json")
c = json.loads(case.read_text())
c.update(
    brief="Fictional desk training. Four GS fields and a short course motivation exercise. No application.",
    assistance="editing permitted",
    extra_gs=False,
)
c["checks"] = {k: True for k in c["checks"]}
c["sources"] = {
    "A": dict(
        type="record",
        where="input/interview.txt#paragraph 2",
        fact="Training profile. Grade 12 in 2025. Lives with parents in Pokhara. Shop duties, club, family funding and invoice incident as recorded.",
        checked=True,
    ),
    "B": dict(
        type="interview",
        where="Fictional interview, paragraph 3",
        fact="Choice of KBS in Melbourne, housing and cost plans, interest in accounting systems, goal of working in distribution in Nepal.",
        checked=True,
    ),
    "C": dict(
        type="public",
        where="https://www.kbs.edu.au/courses/bachelor-of-business-accounting",
        date="2026-12-14",
        fact="Kaplan Business School offers the Bachelor of Business (Accounting) in Melbourne. The standard option covers 24 subjects in 9 trimesters over 3 years. Introduction to Accounting is a prerequisite for Accounting Information Systems.",
        checked=True,
    ),
}
gs = c["documents"][0]
answers = [
    (
        "A",
        """I live with my parents in Pokhara. Since finishing Grade 12 in Management in 2025, I have taken over the weekly filing at our shop. On busy days, one of us takes orders while another writes them down. At the end of the week I sort the bills by supplier and ask my parents about any that are missing. Our accountant closes the books each month.

Most Saturdays I still meet my school friends at the local badminton club. My parents plan to pay for my studies from their savings and the income from the shop.""",
    ),
    (
        "ABC",
        """I considered a business degree close to home in Pokhara. I chose to study in Australia to learn how businesses keep accounts in a different retail setting and to practise explaining those records in English.

At Kaplan Business School in Melbourne, the Bachelor of Business (Accounting) includes Accounting Information Systems. I want to understand how a shop can catch a duplicate bill before it pays the supplier. I need to pass Introduction to Accounting before taking that subject. The standard course covers 24 subjects over 9 trimesters in 3 years.

I plan to share a flat with my cousin. Before we sign a lease, we will check the tram journey to campus and work out how much we can spend on rent after allowing for food, transport and health cover.""",
    ),
    (
        "ABC",
        """I want to return to Pokhara and apply for an accounts assistant position with a distributor. I can already sort invoices and check for missing bills. I would need help working out what a shop still owes after it returns part of an order.

In Financial Accounting I want to learn how to record the return and check the resulting balance against the supplier’s statement. Accounting Information Systems interests me for a similar reason. I want to understand how an entry gets from the invoice to the final account and where to look if the two records disagree. With experience, I hope to take responsibility for supplier accounts.""",
    ),
    (
        "A",
        """Once I copied the same invoice into our notebook twice. My father spotted the mistake when he went through the bills with me. We had all the paperwork and I had still managed to get the balance wrong. That was when I started wondering how we could spot a repeat entry as soon as we made it.""",
    ),
]
c["sources"]["C"]["fact"] += " The course also lists Financial Accounting."
for p, (ids, answer) in zip(gs["parts"], answers):
    p.update(answer=answer, sources=list(ids))
sop = [
    (
        "A",
        """My father and I were checking the bills at our shop in Pokhara when he spotted an invoice I had entered twice. I kept thinking about how easily I could make the same mistake again. Could we catch a duplicate while I was writing it down?""",
    ),
    (
        "A",
        """I studied Management in Grade 12 and finished school in 2025. Since then I have been helping my parents at our shop in Pokhara. Each week I sort the bills by supplier so our accountant can find them at the end of the month. When a bill is missing, I know whom to ask. When all the bills are there and the balance still looks wrong, I need help.""",
    ),
    (
        "ABC",
        """That is why I want to study the Bachelor of Business (Accounting) at Kaplan Business School in Melbourne. I am particularly interested in the sequence from Introduction to Accounting to Accounting Information Systems. I want to understand what happens to a purchase when it is entered in the books and how a system might flag a second entry for the same invoice.""",
    ),
    (
        "ABC",
        """There is another question I would like to work through in Financial Accounting. If a shop returns part of an order, how should the return appear in its records? I want to be able to check the amount still due against the supplier’s statement and explain any difference to the person who placed the order.""",
    ),
    (
        "B",
        """After graduation I plan to look for work as an accounts assistant with a distributor near Pokhara. I would like to see the same transactions from the supplier’s side. In time I hope to handle supplier accounts myself.""",
    ),
]
c["documents"] = [
    gs,
    dict(
        kind="sop",
        title="Statement of purpose",
        max_words=350,
        parts=[dict(heading="", answer=t, sources=list(ids)) for ids, t in sop],
    ),
]
case.write_text(json.dumps(c, indent=2, ensure_ascii=False))

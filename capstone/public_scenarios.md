# Public scenarios (if you cannot use workplace data)

Each scenario comes with fake data you may use freely. Make it yours: change the
company, the rules, and the tools to match a job you know.

## 1. Internal support triage
The running example in the labs. Extend it: add an SLA tracker tool, duplicate
linking, or a drafted first reply that a technician approves.
Data: `data/tickets_seed.csv`, `data/kb/`.

## 2. Meeting follow-up automation
From a transcript, draft a summary, extract action items with owners and due
dates, and create calendar holds or task entries after the organizer confirms.
Data: `data/scenarios/meeting_transcript.txt`.
Questions to design for: what if an owner is ambiguous? What should never leave
the meeting (personnel topics)? Who confirms before anything is sent?

## 3. Document intake and routing
Read incoming documents (requests, invoices, forms), classify them, extract key
fields, check them against rules, and route them to the right queue with a
summary. Anything incomplete or unusual goes to a person.
Data: `data/scenarios/document_intake/`.
Questions to design for: what fields are required? What is a confident
extraction? What does the reviewer need to see to approve in 30 seconds?

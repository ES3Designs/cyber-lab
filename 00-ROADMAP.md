# Cyber-Lab — Roadmap

12 weeks, ~10 hrs/week. Target: entry-level certification depth
(CompTIA Security+ SY0-701 / ISC2 CC domains).

Rule: a module is done when its write-up exists, not when the videos
are watched. See RELATIONSHIP_GUIDE.md, "Documenting progress."

## Week plan

    Wk 1-2    M1  IT & networking foundations
    Wk 2-3    M2  Security principles & governance
    Wk 3-4    M3  Threats, vulnerabilities, attacks
    Wk 5-6    M4  Identity, access & architecture
    Wk 7-9    M5  Security operations & incident response
    Wk 9-10   M6  Governance, risk & compliance
    Wk 11-12  M7  Capstone & portfolio

Modules overlap by design — Wk 2 and Wk 3 both appear twice because the
boundary is a decision point, not a hard cut. If a module runs long,
the next one starts late; nothing gets cut to hit a date.

## M1 — IT & networking foundations

Why: you cannot secure what you don't understand.

Topics: OSI and TCP/IP models, IP addressing and subnetting, DNS, DHCP,
common ports and protocols, Linux command line basics (navigation,
permissions, grep, ssh).

Done when: `01-FOUNDATIONS/` holds a Bandit write-up (levels 0-15) with
the command used and why it worked for each level, plus one file
explaining what happens between typing a URL and seeing a page.

## M2 — Security principles & governance

Why: the reasoning behind every later decision.

Topics: CIA triad, AAA, non-repudiation, risk management lifecycle,
control types (technical, administrative, physical), policy vs standard
vs procedure, ethics.

Done when: `02-SECURITY-PRINCIPLES/` holds a risk register for a
fictional small business — 5 assets, 5 threats, a mitigation each — and
a one-page note on which CIA leg each mitigation protects.

## M3 — Threats, vulnerabilities, attacks

Why: you must recognize the shape of an attack.

Topics: malware families, social engineering, network attacks (DDoS,
MITM), application attacks (SQLi, XSS), vulnerability scanning concepts.

Done when: `03-THREATS/` holds write-ups for 2-3 PortSwigger apprentice
labs (SQLi and XSS) and one phishing email teardown, each in the
three-part shape.

## M4 — Identity, access & architecture

Why: who gets in, and how systems are built so the answer stays correct.

Topics: authentication factors, MFA, authorization models (RBAC, ABAC),
least privilege, separation of duties, network segmentation, zero trust,
cloud shared-responsibility and service models.

Done when: `04-ARCHITECTURE/` holds a network diagram with a DMZ, trust
boundaries labelled, and a short explanation of what crosses each one.

## M5 — Security operations & incident response

Why: the daily work of a defender. Largest domain in Security+ (28%).

Topics: logging and monitoring, SIEM concepts, incident response
lifecycle, forensics basics, backup and recovery, asset and
vulnerability management.

Done when: `05-OPERATIONS/` holds a phishing incident-response playbook
written from scratch (prepare, detect, contain, eradicate, recover,
lessons) and triage notes from at least 3 LetsDefend alerts.

## M6 — Governance, risk & compliance

Why: security has to survive contact with a business and a lawyer.

Topics: qualitative vs quantitative risk, business impact analysis,
third-party risk, NIST CSF, ISO 27001 awareness, GDPR and HIPAA basics,
security awareness training, metrics.

Done when: `06-GRC/` holds a mapping of 5 controls from the M2 fictional
business onto NIST CSF functions, with a note on what each control does
not cover.

## M7 — Capstone & portfolio

Why: proof you can do the work, not just describe it.

Done when: `99-PORTFOLIO/` holds one penetration-test-style report for a
beginner CTF or Hack The Box Starting Point box — executive summary,
findings, evidence, remediation — plus a README at repo root that points
a stranger to the three best write-ups.

## Career artifacts (parallel, not a module)

Not gated on a week. Do these when the material is fresh:

- Resume line per completed module, written in outcome terms.
- GitHub profile README linking this repo.
- One paragraph you can say out loud explaining what you did in M3 and
  M5, because those are what entry-level interviews probe.

## Free resources — index only

Per-module link lists live beside the module, not here. This file stays
a plan. If it starts collecting URLs it stops being a plan.

## Review points

After M3 and after M6: re-read this file. If a "done when" no longer
matches what you actually needed to learn, edit the file and commit the
edit separately. The roadmap is allowed to be wrong; it is not allowed
to be silently wrong.

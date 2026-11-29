COURSES = [
    {
        "title": "Advanced Cybersecurity Essentials",
        "category": "Cybersecurity",
        "tutor": ("Frank", "Gary"),
        "price": "112500", "original_price": "225000", "level": "intermediate",
        "image": "cybersecurity.jpg",
        "class_hours": 42, "duration_weeks": 10,
        "description": "Protect systems, networks and data: threat modelling, identity and access, cryptography, "
                       "secure networks, monitoring and incident response.",
        "modules": [
            ("Security Fundamentals", [
                ("The CIA triad and security principles", 15, """\
Security protects three properties:
- **Confidentiality**: only authorised people can read data.
- **Integrity**: data isn't altered without detection.
- **Availability**: systems work when needed.

### Principles
Least privilege, defence in depth, secure by default, and zero trust ("never trust, always verify").

### Try it
For an online bank, give one threat to each part of the CIA triad."""),
                ("Threats, vulnerabilities and risk", 15, """\
- A **threat** is something that could cause harm (an attacker, a flood).
- A **vulnerability** is a weakness it could exploit (unpatched software).
- **Risk** = likelihood × impact.

Common attacks: phishing, ransomware, credential stuffing, injection, denial of service.

Use **threat modelling** (e.g. STRIDE) to find risks early in design.

### Try it
Threat-model a simple login page using STRIDE."""),
                ("Identity and access management", 20, """\
Most breaches involve stolen or weak credentials.

### Controls
- **Multi-factor authentication (MFA)**, ideally phishing-resistant (passkeys, security keys).
- Strong password policies with a password manager.
- **Role-based access control** and regular access reviews.
- Remove access promptly when people leave.

### Try it
Enable MFA on three of your own accounts and use a password manager."""),
            ]),
            ("Protecting Systems and Data", [
                ("Cryptography in practice", 20, """\
- **Symmetric encryption** (AES) uses one shared key; fast for bulk data.
- **Asymmetric encryption** (RSA, elliptic curves) uses public/private key pairs, for key exchange and signatures.
- **Hashing** (SHA-256) creates fingerprints; for passwords use slow hashes like **bcrypt** or **Argon2**.
- **TLS** combines these to secure web traffic (HTTPS).

Never invent your own crypto; use well-reviewed libraries.

### Try it
Inspect a website's TLS certificate in your browser and note its issuer and expiry."""),
                ("Network security and firewalls", 20, """\
### Layers of network defence
- **Firewalls** filter traffic by rules.
- **Segmentation** and VLANs contain breaches.
- **IDS/IPS** detect and block suspicious traffic.
- **VPN** or **ZTNA** for secure remote access.
- Close unused ports and disable legacy protocols.

### Try it
Write five firewall rules for a web server that only needs HTTPS and admin SSH from one IP."""),
                ("Secure applications and the OWASP Top 10", 20, """\
The **OWASP Top 10** lists the most critical web app risks, including broken access control, injection and security misconfiguration.

### Defences
- Validate input and use parameterised queries.
- Check authorisation on every request, server-side.
- Keep dependencies updated.
- Don't leak details in error messages.

### Try it
Find an example of SQL injection and rewrite the vulnerable query safely."""),
            ]),
            ("Detection and Response", [
                ("Security monitoring and SIEM", 15, """\
You can't stop every attack, so detect them quickly.

- Collect logs from servers, endpoints, cloud and identity systems.
- A **SIEM** correlates events and raises alerts.
- **EDR** tools watch endpoints for malicious behaviour.
- Tune alerts to avoid fatigue.

### Try it
List the five log sources you'd prioritise for a small company."""),
                ("Incident response", 20, """\
The **NIST incident response** lifecycle:
1. **Preparation**: plans, contacts, tools.
2. **Detection and analysis**.
3. **Containment, eradication and recovery**.
4. **Post-incident lessons learned**.

Keep a written playbook for common incidents such as ransomware and phishing.

### Try it
Draft a one-page ransomware response playbook."""),
                ("Building a security culture", 10, """\
People are both the biggest risk and the best defence.

- Regular, short **awareness training** and phishing simulations.
- Make reporting easy and blame-free.
- Leaders model good practice.
- Measure: report rates, click rates, time to patch.

### Try it
Design a 10-minute security awareness session for new staff."""),
            ]),
        ],
    },
    {
        "title": "Ethical Hacking & Penetration Testing",
        "category": "Cybersecurity",
        "tutor": ("Hannah", "Lee"),
        "price": "127500", "original_price": "255000", "level": "advanced",
        "image": "ethical-hacking.jpg",
        "class_hours": 50, "duration_weeks": 12,
        "description": "Learn to think like an attacker to defend better: legal and ethical rules, "
                       "reconnaissance, scanning, exploitation and professional reporting, practised in safe labs.",
        "modules": [
            ("Ethics and Lab Setup", [
                ("The ethical hacker's rules of engagement", 15, """\
Ethical hacking is **authorised** testing to find weaknesses before criminals do.

### Non-negotiables
- Written permission and a clear **scope** before testing anything.
- Stay within scope and agreed times.
- Protect any data you access, and report everything.
- Unauthorised access is illegal, even "just to look".

### Try it
Read a public bug bounty policy and list what is in and out of scope."""),
                ("Building a safe practice lab", 20, """\
Practise only on systems you own or platforms built for it.

### Set-up
- A virtualisation tool (VirtualBox, VMware).
- **Kali Linux** as the attacker machine.
- Intentionally vulnerable targets (Metasploitable, DVWA, OWASP Juice Shop).
- An isolated virtual network.
- Legal online labs: TryHackMe, Hack The Box.

### Try it
Set up Kali and one vulnerable VM on an isolated network."""),
                ("Penetration testing methodology", 15, """\
Professional tests follow a structured method (e.g. PTES):
1. Pre-engagement (scope, rules)
2. Reconnaissance
3. Scanning and enumeration
4. Exploitation
5. Post-exploitation
6. Reporting

Methodology makes tests repeatable and thorough.

### Try it
Write a scope document for testing your lab network."""),
            ]),
            ("Reconnaissance and Exploitation", [
                ("Reconnaissance and OSINT", 20, """\
Recon gathers information about the target.

- **Passive**: public sources (company website, DNS records, certificate logs, job adverts) without touching the target.
- **Active**: directly probing the target's systems (only with permission).

Organisations should know what their own public footprint reveals.

### Try it
Collect public DNS and certificate information for a domain you own."""),
                ("Scanning and enumeration", 20, """\
**Nmap** discovers hosts, open ports and services:

```bash
nmap -sV -p- 192.168.56.101
```

Then **enumerate** each service for versions, users and misconfigurations. Vulnerability scanners (OpenVAS, Nessus) match findings to known CVEs.

### Try it
Scan your lab target and list each open port with its service version."""),
                ("Exploiting common vulnerabilities", 25, """\
In your lab, practise exploiting well-known weaknesses:
- Outdated services with public exploits (via **Metasploit**).
- Web flaws: SQL injection, cross-site scripting, broken access control (**Burp Suite**).
- Weak or default credentials.

For each, note the **root cause** and the **fix**; the fix is what the client needs.

### Try it
Exploit one vulnerability on Metasploitable and write down how to remediate it."""),
            ]),
            ("Post-Exploitation and Reporting", [
                ("Privilege escalation basics", 20, """\
Initial access is often low-privileged. Testers then look for ways to gain more:
- Misconfigured file permissions or services.
- Unpatched kernels.
- Stored credentials and reused passwords.

Defenders prevent this with patching, least privilege and monitoring.

### Try it
Use an enumeration script in your lab to find one privilege escalation path."""),
                ("Writing a penetration test report", 20, """\
The report is the deliverable.

### Structure
1. **Executive summary** in plain language for leaders.
2. Scope and methodology.
3. **Findings**: each with severity (CVSS), evidence, impact and remediation.
4. Conclusion and next steps.

Be clear, reproducible and constructive.

### Try it
Write up one lab finding in full professional format."""),
                ("Careers and certifications", 10, """\
### Paths
Penetration tester, red teamer, application security engineer, bug bounty hunter.

### Certifications
- Entry: CompTIA Security+, eJPT.
- Intermediate: CompTIA PenTest+.
- Advanced and hands-on: OSCP.

Build a portfolio with lab write-ups and responsible disclosures.

### Try it
Plan your next six months of learning toward one certification."""),
            ]),
        ],
    },
]

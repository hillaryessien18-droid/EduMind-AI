"""A YouTube video for every demo lesson: {course title: {lesson title: video id}}.

Each was checked to be public and embeddable (YouTube oEmbed). The comment names the video and channel."""

VIDEOS = {
    'Introduction to UI/UX Design': {
        'What UX and UI design actually mean': 'ODpB9-MCa5s',  # UI/UX Explained In 8 Minutes | UI/UX Design For Beginners | UI/UX Design Basics | Simplile
        'Understanding users with research': '7MTJrysCj8I',  # User research Introduction & Basics | UX Design (Design & UX)
        'User journeys and information architecture': 'dsviXwJwslI',  # User Journeys vs. User Flows (And When to Use Each) (NNgroup)
        'Sketching and low-fidelity wireframes': 'qpH7-KFWZRI',  # How To Create Your First Wireframe (A UX Tutorial) (CareerFoundry)
        'Layout, grids and visual hierarchy': 'HEfZ-0eX_Co',  # UI/UX Layout Grid 101: Transform Your Designs with This Essential Guide! 🚀✨ (praise onyenw
        'Interactive prototypes': '1ucLq6JTxac',  # Figma Prototype Tutorial for Beginners (Aliena Cai)
        'Usability testing': 'u261LfnxGF0',  # What is Usability Testing? Test Types, Examples & Tools | UXArmy (UXArmy)
        'Accessibility essentials': 'dJfhi2P60Xo',  # Designing for Accessibility: Overview (Trillium Creative Solutions)
        'Iterating and handing off to developers': 'Kmp85DeC3K4',  # How to Hand off your UX designs to developers like a PRO (Design With Destiny)
    },
    'Graphic Design with Adobe Creative Suite': {
        'Colour theory for designers': '7iY4QFqTlpE',  # What's Color Theory | Graphic Design Basic (Canva)
        'Typography that communicates': 'hkOqk8kf1xk',  # Typography in Graphic Design (Ep 1) | Foundations of Graphic Design | Adobe Creative Cloud
        'Composition and balance': 'HUH-JIHHQfw',  # Composition Principles | Design Fundamentals with AI | Adobe (Adobe)
        'Photoshop: layers, masks and adjustments': 'aNpO6G72O3w',  # Layer Mask - Photoshop for Beginners | Lesson 4 (PiXimperfect)
        'Illustrator: vectors and the pen tool': 'Rk-JGsriJ4o',  # How to Use the Pen Tool in Adobe Illustrator (Andy Tells Things)
        'Designing a logo and brand mark': '6jQxI06lM4k',  # How to Design a Logo in Illustrator | Graphic Design Basics (Envato)
        'InDesign: multi-page layouts': 'oY3i_l_9rcU',  # InDesign Tutorial | How to Design Magazines for Beginners to Print & Publish Spreads (Digi
        'Preparing files for print and web': 'R8muZIDSVu8',  # Prepare for Print in InDesign, Illustrator & Photoshop | FREE COURSE (Envato)
        'Building your design portfolio': '043Fu1hCClo',  # ADOBE PORTFOLIO TUTORIAL 2024  | Create a graphic Design Portfolio! (Leo Rivero)
    },
    'Mobile App UI Design': {
        'Mobile-first thinking': 'q6qA_609UOE',  # Mobile Design 101: How to Design for Mobile First (Jesse Showalter)
        'iOS and Android design guidelines': 'PfSy3aWOmuU',  # Designing for iOS vs Android: ULTIMATE Guide to Mobile UI Design (Belad Creative Studio)
        'Navigation patterns': 'ju9STkk6GQM',  # Creating A Stunning Mobile Navigation Bar In Figma Step-By-Step Tutorial 2026 (Digital Wor
        'Touch-friendly components': 'XKBVswDDEPY',  # What  is Touch Target Size? (AccessibilityChecker )
        'Building a mobile design system': 'COTPCMka7YA',  # Design System Best Practices for Mobile (UI Collective)
        'Forms and input on small screens': 'dsY0HzfABIA',  # Top 5 UX Mistakes in Form Design (and How to Fix Them!) 🚀 (AM Design)
        'Motion and micro-interactions': '7ai-VuJ6YCo',  # The Easiest Way to Make UI Animations (Beginner Friendly) | Jitter Motion Design Course (A
        'Onboarding and empty states': 'wKTbcBdToR4',  # How to Design Empty States in Figma | UX UI Tutorial (2025) (UX with Winnie)
        'Prototyping and handoff for mobile': 'rYH7AErVd7w',  # The UX Design Process explained step by step with a mobile app project (chunbuns)
    },
    'Full Stack JavaScript Development': {
        'Variables, functions and modern syntax': '1myT57JVhlM',  # FS-090: JAVASCRIPT FUNCTIONS, PARAMETERS, RETURN VALUES, SCOPE, AND CLOSURES | Full Stack 
        'Arrays, objects and higher-order functions': 'rRgD1yVwIvE',  # JavaScript Higher Order Functions & Arrays (Traversy Media)
        'Asynchronous JavaScript: promises and async/await': '670f71LTWpM',  # Asynchronous JavaScript in ~10 Minutes - Callbacks, Promises, and Async/Await (James Q Qui
        'Node.js and npm fundamentals': 'ENrzD9HAZK4',  # Node.js Ultimate Beginner’s Guide in 7 Easy Steps (Fireship)
        'Building a REST API with Express': '-MTSQjw5DrM',  # RESTful APIs in 100 Seconds // Build an API from Scratch with Node.js Express (Fireship)
        'Databases and authentication': 'Cqo9fKG0DGg',  # 🔐 Database Authentication & Authorization Explained for Beginners (CodeLucky)
        'React components and state': 'TlcABUnOHU4',  # React Components, State and Forms | Web Technologies and Full Stack Development (Universit
        'Connecting the front end to your API': 'OgYKAI38JvY',  # Connect frontend and backend | React JS, Node JS, Express | Send data from backend to fron
        'Deploying a full stack app': 'eAsgr8YqfVM',  # How To Deploy A Full Stack React App on Google Cloud Platform | Small to Medium Sized Appl
    },
    'Python Programming from Scratch': {
        'Setting up Python and your first program': 'Sg4GMVMdOPo',  # Start coding with PYTHON in 5 minutes! 🐍 (Bro Code)
        'Variables, data types and operators': 'LKFrQXaoSMQ',  # Python variables for beginners ❎ (Bro Code)
        'Conditions and loops': '94UHCEmprCY',  # Python For Loops - Python Tutorial for Absolute Beginners (Programming with Mosh)
        'Lists, dictionaries and sets': 'gOMW_n2-2Mw',  # Python lists, sets, and tuples explained 🍍 (Bro Code)
        'Functions and modules': 'u-OmVr_fT4s',  # Python Functions | Python Tutorial for Absolute Beginners #1 (Programming with Mosh)
        'Files and error handling': 'aequTxAvQq4',  # #65 Python Tutorial for Beginners | File handling (Telusko)
        'Object-oriented programming': 'pTB0EiLXUC8',  # Object-Oriented Programming, Simplified (Programming with Mosh)
        'Using packages: requests and CSV data': 'q5uM4VKywbA',  # Python Tutorial: CSV Module - How to Read, Parse, and Write CSV Files (Corey Schafer)
        'Final project: automate a task': 'W8O3iMoU4BI',  # Python Full Course for Beginners – Ep 20: Final Project | After School (AFTER SCHOOL)
    },
    'Modern React Development': {
        'Components and JSX': '7fPXI_MnBOY',  # ReactJS Tutorial - 8 - JSX (Codevolution)
        'State and events': '_hf1nFHT2uo',  # Modern React Tutorials - React Component and State (Code With Sandip)
        'Lists, keys and conditional rendering': 'gIX8rgVh028',  # React Js Tutorial - 11 - Conditional Rendering in React (Tech & Story)
        'useEffect and data fetching': 'qdCHEUaFhBk',  # Full React Tutorial #17 - Fetching Data with useEffect (Net Ninja)
        'Custom hooks and context': 'I2Bgi0Qcdvc',  # Custom Hooks in React (Design Patterns) (Cosden Solutions)
        'Routing with React Router': 'oTIJunBa6MA',  # React Router - Complete Tutorial (Cosden Solutions)
        'Forms and validation': 'H63Pd_lXkeQ',  # Create a Complete Form using React JS | React Forms (Code With Yousaf)
        'Testing components': 'JBSUgDxICg8',  # Testing In React Tutorial - Jest and React Testing Library (PedroTech)
        'Performance and deployment': 'Qwb-Za6cBws',  # How To Maximize Performance In Your React Apps (Web Dev Simplified)
    },
    'Data Science & Machine Learning': {
        'The data science workflow': '9R3X0JoCLyU',  # The Complete Data Science Roadmap (Programming with Mosh)
        'Data wrangling with pandas': 'EXIgjIBu4EU',  # Learn Pandas in 30 Minutes - Python Pandas Tutorial (Tech With Tim)
        'Exploratory analysis and visualisation': 'QiqZliDXCCg',  # Exploratory Data Analysis (IBM Technology)
        'Supervised learning: regression': 'qxo8p8PtFeA',  # Why Linear regression for Machine Learning? (IBM Technology)
        'Supervised learning: classification': 'kE5QZ8G_78c',  # Supervised Learning | Unsupervised Learning | Machine Learning Tutorial | 2026 | Simplilea
        'Unsupervised learning: clustering': 'D6gtZrsYi6c',  # Unsupervised Learning | Unsupervised Learning Algorithms | Machine Learning Tutorial | Sim
        'Feature engineering and pipelines': 'Bg3CjiJ67Cc',  # Feature Engineering for AI: Transforming Raw Data into Predictions (IBM Technology)
        'Model evaluation and avoiding overfitting': '7Kht5IxX72s',  # Machine Learning Basics – Model Evaluation, Overfitting & Underfitting Explained | HNM Tec
        'Deploying a model as an API': 'tSiS15ubQFQ',  # How to Deploy Machine Learning Models (ft. Runway) (Thu Vu)
    },
    'Artificial Intelligence Foundations': {
        'AI, machine learning and deep learning': 'qYNweeDHiyU',  # AI, Machine Learning, Deep Learning and Generative AI Explained (IBM Technology)
        'A short history of AI': 'eSj80Zr6TEE',  # A Brief History of AI (365 Data Science)
        'How machines learn from data': 'Yq0QkCxoTHM',  # Google’s AI Course for Beginners (in 10 minutes)! (Jeff Su)
        'Neural networks explained': 'jmmW0F0biz0',  # Neural Networks Explained in 5 minutes (IBM Technology)
        'Computer vision basics': 'puB-4LuRNys',  # Computer Vision Explained in 5 Minutes | AI Explained (AI Sciences)
        'How large language models work': '5sLYAQS9sWQ',  # How Large Language Models Work (IBM Technology)
        'Prompting effectively': 'P08jrZhyNxw',  # How to Write Perfect AI Prompts in 2025 (Complete Guide) (Anik Singal)
        'Bias, fairness and ethics': 'zqGTjWMm_78',  # Ethical AI: Bias, Fairness & Responsible AI Development | AI Ethics Explained| Day5 (AI Co
        'AI in the workplace and your career': 'RKzm-K6JFUc',  # How to Use AI at Work for Beginners (2026) (Managing AI)
    },
    'Cloud Architecture Fundamentals': {
        'What cloud computing is': 'M988_fsOSWo',  # Cloud Computing In 6 Minutes | What Is Cloud Computing? | Cloud Computing Explained | Simp
        'Core services: compute, storage, databases': 'pM45hWKia5o',  # Cloud Adoption Essentials: Cloud Architecture Basics (A Cloud Guru)
        'Regions, availability zones and pricing': 'C-nNw1mGwzE',  # AZ-900 Episode 7 | Geographies, Regions & Availability Zones | Microsoft Azure Fundamental
        'Cloud networking and security': 'Ra657ZxtizY',  # Cloud Networking Explained – Network Security and Firewalls (Digital Cloud Training)
        'Scalability and high availability': 'OH9ZjeQ-8W0',  # What is Scalability and High Availability in the CLOUD Computing? Vertical vs Horizontal S
        'Well-architected design principles': 'MpDJ6TCWKjk',  # What is the AWS Well-Architected Framework? (and why you need to learn about it) (Tech Wit
        'Containers and serverless': '0qotVMX-J5s',  # Containerization Explained (IBM Technology)
        'Infrastructure as code': 'zWw2wuiKd5o',  # What is Infrastructure as Code? (IBM Technology)
        'Monitoring, logging and disaster recovery': 'OmASCUJEVy8',  # 🔥 The Ultimate Guide to Disaster Recovery: RTO, RPO, & Failover! (ByteMonk)
    },
    'Computer Networking Fundamentals': {
        'Networks, devices and topologies': 'cNwEVYkx2Kk',  # Introduction to Networking | Network Fundamentals Part 1 (Network Direction)
        'The OSI and TCP/IP models': '3b_TAYtzuho',  # OSI and TCP IP Models - Best Explanation (_Drunk Engineer_)
        'Common protocols: DNS, HTTP, DHCP': 'E5bSumTAHZE',  # Network Protocols - ARP, FTP, SMTP, HTTP, SSL, TLS, HTTPS, DNS, DHCP - Networking Fundamen
        'IPv4 addressing and subnetting': '5WfiTHiU4x8',  # what is an IP Address? // You SUCK at Subnetting // EP 1 (NetworkChuck)
        'IPv6 essentials': 'oItwDXraK1M',  # IPv6 from scratch - the very basics of IPv6 explained (OneMarcFifty)
        'Routing and switching': '_IOZ8_cPgu8',  # Networking Basics (2026) | What is a switch, router, gateway, subnet, gateway, firewall & 
        'Wireless networking': 'Uz-RTurph3c',  # Wireless Networking Explained | Cisco CCNA 200-301 (CertBros)
        'Network security basics': 'ZzZCibTtK8Y',  # Network Security Basics - CompTIA Network+ N10-009 (Jon Good)
        'Troubleshooting networks': '1i3XdhC2ZAs',  # Steps for Network Troubleshooting (CBT Nuggets)
    },
    'Product Management Masterclass': {
        'What a product manager does': '5nAeyqNuZYU',  # Product Management 101: Everything You Need to Know (Full Course) (Explained Hub)
        'Product vision and strategy': '_EyaHKVCAiw',  # How to Create a Powerful Product Vision (Roman Pichler)
        'Working with stakeholders': 'jz7tPVDwb50',  # Communicating and Working with Stakeholders | Google Project Management Certificate (Grow 
        'Customer discovery and interviews': 'ZUQtelCnqNs',  # Introduction to Customer Discovery | New Venture Launch (Alanis Business Academy)
        'Prioritisation frameworks': 'Uu4UwNcnL5s',  # Top 7 Prioritization Techniques In Product Management | Prioritization Techniques | Simpli
        'Roadmaps and user stories': 'b4YVHTqQPk8',  # How to Build a Product Roadmap in 6½ Simple Steps (Eleken)
        'Working with agile teams': 'vxpKA9UuM1w',  # Complete Agile Course in 15 Minutes (David McLachlan)
        'Metrics and experimentation': 'WBG0Ggmhu2M',  # PM School - Defining Success Metrics for a product | Solving Metrics Questions in PM inter
        'Launching a product': 'QMAxVOJ4aVg',  # How To Successfully Launch A Product From Scratch? | The Must-ask Product Manager Intervie
    },
    'Agile Project Management with Scrum': {
        'The Agile mindset and manifesto': '-elww5WLBk0',  # The Agile Manifesto and Mindset | Agile Practice Guide | PMI (David McLachlan)
        'Agile vs traditional project management': 'ihhNWV9vHX0',  # Agile Project Management | Explained in 10 Minutes (Max Mao)
        'Scrum roles': 'SWDhGSZNF9M',  # Scrum in 20 mins... (with examples) (Codex Community)
        'Sprints and Scrum events': 'iJ_sl6J8PRg',  # What is Scrum? | Scrum under 3 minutes (upGrad Knowledgehut)
        'Product backlog and user stories': 'DUYUIj1t10Q',  # Building the Project Backlog - Agile Project Management Training (ProjectManager)
        'Estimation and velocity': 'qD14aI1vhIc',  # The Brutal Truth About Scrum Metrics (Velocity, Burn down chart, Burn Up Chart) (OeLean)
        'Kanban and flow': 'rIaz-l1Kf8w',  # Scrum vs Kanban - What's the Difference? (Development That Pays)
        'Agile metrics and reporting': 'jD32uzJP37U',  # Agile Metrics & Reporting | Scrum Master Complete Course | EP6 (Agile Academy)
        'Retrospectives and continuous improvement': 'Bn47A0udlw4',  # Session 4 : Sprint Retrospective Explained | How to Run a Retro | Agile Scrum Tutorial (Th
    },
    'Basics of Digital Marketing Strategy': {
        'What digital marketing covers': 'bixR-KIJKYM',  # Digital Marketing In 5 Minutes | What Is Digital Marketing? | Learn Digital Marketing | Si
        'Know your audience: personas and journeys': 'hUoAsKoQmEM',  # MODULE 04: Understanding Your Target Audience and Customer Journey | Beginner’s Guide (Eng
        'Positioning and value proposition': 'XQVQJmcNlcI',  # How To Create a Value Proposition (Beginners) (HubSpot Marketing)
        'Search engine optimisation (SEO)': 'MYE6T_gd7H0',  # SEO In 5 Minutes | What Is SEO And How Does It Work | SEO Explained | SEO Tutorial | Simpl
        'Content and email marketing': '94gHaHKmD4Q',  # Email Marketing For Beginners | 5 Tips & Examples For Success (HubSpot Marketing)
        'Paid advertising basics': '1Vatp8VLGcs',  # The Best Pay-Per-Click Strategies For Small Businesses (PPC Ads) (HubSpot Marketing)
        'Setting goals and KPIs': '5y1UhBor8NU',  # how to set goal and KPIs  in digital marketing (Digital Academy )
        'Analytics and attribution': 'Ah3LQ2S_1nA',  # Measuring Marketing Performance Attribution (Modelling) Explained (Marketing World)
        'Building your digital marketing plan': 'bCoL1bKSYSo',  # Watch Me Build a Marketing Strategy in 20 Minutes For a Completely Random Business (Adam E
    },
    'Social Media Marketing & Content Creation': {
        'Choosing the right platforms': 't09ECV6VhTE',  # Social media management for beginners: Essential Skills Every Social Media Manager Must Ha
        'Defining your brand voice': 'kWp3m9Eops4',  # How to Keep AI True to Your Brand Voice (HubSpot Academy)
        'Content pillars and calendars': '5wDGFEDx414',  # How to Create Content Pillars for Social Media | Follow this EASY Content Pillar Strategy!
        'Writing captions and hooks': 'LmXpbP7dD48',  # How to Create Irresistible Hooks (and blow up your content) (Kallaway)
        'Short-form video': 'X_euz5mR6io',  # How to Become a Content Creator in 2026 (Content Creation for Beginners full course) (Leri
        'Design tools for social content': '6j5AUi2cxvs',  # Canva Tutorial for Beginners 2026 | Everything you NEED to KNOW! (Whitney Bonds)
        'Community management': 'y-n1RUbYq6Q',  # How To Become A Social Media Manager - Beginners Guide (Flick - Social Media Marketing Pla
        'Social media analytics': 'aRnK_UQc3wY',  # SOCIAL MEDIA ANALYTICS | Complete Guide to Understand Your Metrics (Metricool)
        'Influencers and paid social': 'MwCEukFXXQI',  # Influencer Marketing Fully Explained In Under 5 Minutes (Brand24)
    },
    'Marketing Analytics & Growth': {
        'Setting up tracking correctly': 'eg4I-RU_vKU',  # Marketing Analytics 101 (A Beginner’s Guide To Marketing Metrics) (Adam Erhart)
        'Funnels and conversion rates': 'Xx75loJvFhg',  # The Marketing Funnel Explained: What Is It & How To Write One (Alex Cattoni)
        'Cohort and retention analysis': 'mb2_kskQDDU',  # What is a Cohort? How to Read a Cohort Analysis Chart... (Peel)
        'A/B testing done right': 'eiIhTbFP0ls',  # Simple explanation of A/B Testing (codebasics)
        'Statistics for marketers': '1CYYwTKeA-c',  # How to Understand Marketing Analytics | Quantitative, Qualitative & Observational Data | N
        'Growth loops and experiments backlog': '1csaAykETYg',  # The Growth Marketing Experiment Framework Top Companies Use to Scale to 1,000s of Users/Re
        'Customer lifetime value and CAC': 'x0L75CV5eSI',  # What is Customer Lifetime Value (CLV)? | Marketing Analytics for Beginners | Part 30 (Data
        'Building marketing dashboards': 'KUXbOzgLU_s',  # Marketing Dashboard Tutorial: How to Analyze and Track Marketing Performance (Eric Andrews
        'Turning data into decisions': 'EV3T1RYWC9g',  # Data-Driven Decision Making - How To Go From Data To Decisions! (Maven Analytics)
    },
    'Advanced Cybersecurity Essentials': {
        'The CIA triad and security principles': 'kPPFNrlN3zo',  # What is the CIA Triad (IBM Technology)
        'Threats, vulnerabilities and risk': 'HGBSQ9f10ZI',  # Cybersecurity 101: Understanding Risk, Threats, and Vulnerabilities (GRCLab)
        'Identity and access management': 'gsgdAyGhV0o',  # What Is IAM? | Identity and Access Management for Beginners (IAM) | IAM for Beginners | Si
        'Cryptography in practice': 'jhXCTbFnK8o',  # Cryptography: Crash Course Computer Science #33 (CrashCourse)
        'Network security and firewalls': '9GZlVOafYTg',  # What Is Firewall ? | Firewall Explained | Firewalls and Network Security | Simplilearn (Si
        'Secure applications and the OWASP Top 10': 'Jzr0Jdnq_EI',  # OWASP Top 10 2025: Your complete guide to securing your applications (Aikido Security)
        'Security monitoring and SIEM': '9RfsRn7m7OE',  # What Is SIEM? (IBM Technology)
        'Incident response': 'YZSM3YPn998',  # Introduction to Cybersecurity Incident Response (Struggle Security)
        'Building a security culture': '3Vr3nZ_6-hI',  # Security culture: awareness (jessica barker)
    },
    'Ethical Hacking & Penetration Testing': {
        "The ethical hacker's rules of engagement": 'rwuQfIOBU5E',  # Ethical Hacking Legal Boundaries & Rules of Engagement | iTCA (iTeachCybersecurity Academy
        'Building a safe practice lab': 'mvsiuLzpx2E',  # how to build a HACKING lab (to become a hacker) (NetworkChuck)
        'Penetration testing methodology': 'LxPZmkyT9fc',  # Penetration Testing For Beginners | Phases of Penetration Testing | Penetration Testing Tu
        'Reconnaissance and OSINT': 'CC06t72II8g',  # Advanced Reconnaissance & OSINT Strategy | Professional Open-Source Intelligence Mastercla
        'Scanning and enumeration': '4t4kBkMsDbQ',  # Nmap Tutorial to find Network Vulnerabilities (NetworkChuck)
        'Exploiting common vulnerabilities': 'JbzbWDVDqFo',  # ALL of Web Hacking in 7 Minutes (No BS, No Fluff) (CyberFlow)
        'Privilege escalation basics': 'RFebj52xrLU',  # How Hackers Gain Root Access | Linux Privilege Escalation (pebble)
        'Writing a penetration test report': 'J34DnrX7dTo',  # How To Write A Penetration Testing Report (HackerSploit)
        'Careers and certifications': 'wLgdhrZMGKE',  # How to Become an Ethical Hacker: Skills, Certifications, & Advice (IBM Technology)
    },
}

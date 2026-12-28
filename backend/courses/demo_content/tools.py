"""Software and resources for every demo topic (module): {course title: {module title: [tool, ...]}}.

Each tool is {"name", "url", "description"} and links to the official download or documentation page.
"""


def tool(name, url, description):
    return {"name": name, "url": url, "description": description}


# Tools shared by several courses.
VS_CODE = tool("Visual Studio Code", "https://code.visualstudio.com/download", "Free code editor for Windows, macOS and Linux.")
NODE = tool("Node.js", "https://nodejs.org/en/download", "JavaScript runtime with npm; install the LTS version.")
GIT = tool("Git", "https://git-scm.com/downloads", "Version control for saving and sharing your code.")
PYTHON = tool("Python", "https://www.python.org/downloads/", "The Python interpreter; tick \"Add to PATH\" on Windows.")
FIGMA = tool("Figma", "https://www.figma.com/downloads/", "Design, prototype and hand off interfaces (free plan).")
MIRO = tool("Miro", "https://miro.com/apps/", "Online whiteboard for mapping journeys and workshops.")
NOTION = tool("Notion", "https://www.notion.com/desktop", "Notes, docs and lightweight project tracking.")
CANVA = tool("Canva", "https://www.canva.com/download/", "Quick graphics, slides and social posts from templates.")
COLAB = tool("Google Colab", "https://colab.research.google.com/", "Run Python notebooks in the browser, no install needed.")
DOCKER = tool("Docker Desktop", "https://www.docker.com/products/docker-desktop/", "Build and run containers on your computer.")
WIRESHARK = tool("Wireshark", "https://www.wireshark.org/download.html", "Capture and inspect network traffic packet by packet.")
NMAP = tool("Nmap", "https://nmap.org/download", "Discover hosts and open ports on networks you're allowed to scan.")
PACKET_TRACER = tool("Cisco Packet Tracer", "https://www.netacad.com/cisco-packet-tracer", "Free network simulator for building and testing topologies.")
JIRA = tool("Jira", "https://www.atlassian.com/software/jira", "Plan sprints, track backlogs and report on agile work.")
TRELLO = tool("Trello", "https://trello.com/", "Simple Kanban boards for tasks and workflows.")
SCRUM_GUIDE = tool("The Scrum Guide", "https://scrumguides.org/", "The official definition of Scrum (free PDF).")
GA = tool("Google Analytics", "https://marketingplatform.google.com/about/analytics/", "Measure website traffic, conversions and audiences.")
GTM = tool("Google Tag Manager", "https://tagmanager.google.com/", "Add and manage tracking tags without editing code.")
LOOKER = tool("Looker Studio", "https://lookerstudio.google.com/", "Free dashboards and reports from your marketing data.")
SHEETS = tool("Google Sheets", "https://www.google.com/sheets/about/", "Spreadsheets for calendars, budgets and quick analysis.")
META_SUITE = tool("Meta Business Suite", "https://business.facebook.com/", "Plan, publish and measure Facebook and Instagram posts.")
REACT_DOCS = tool("React documentation", "https://react.dev/learn", "The official React guide with interactive examples.")
REACT_DEVTOOLS = tool("React Developer Tools", "https://react.dev/learn/react-developer-tools", "Browser extension for inspecting components and state.")
OWASP_TOP10 = tool("OWASP Top 10", "https://owasp.org/www-project-top-ten/", "The most critical web application security risks.")
JUICE_SHOP = tool("OWASP Juice Shop", "https://owasp.org/www-project-juice-shop/", "Deliberately insecure web app for legal practice.")

TOOLS = {
    "Introduction to UI/UX Design": {
        "Foundations of UX": [FIGMA, MIRO, NOTION],
        "Wireframing and Prototyping": [
            FIGMA,
            tool("Balsamiq Wireframes", "https://balsamiq.com/wireframes/desktop/", "Fast, sketch-style low-fidelity wireframes."),
            tool("Penpot", "https://penpot.app/", "Free, open-source design and prototyping tool."),
        ],
        "Testing and Handoff": [
            tool("Maze", "https://maze.co/", "Run remote usability tests on your prototypes."),
            tool("WAVE", "https://wave.webaim.org/extension/", "Browser extension that flags accessibility problems."),
            tool("Colour Contrast Analyser", "https://www.tpgi.com/color-contrast-checker/", "Check text contrast against WCAG guidelines."),
        ],
    },
    "Graphic Design with Adobe Creative Suite": {
        "Design Principles": [
            tool("Adobe Color", "https://color.adobe.com/", "Build colour palettes from colour-theory rules."),
            tool("Google Fonts", "https://fonts.google.com/", "Free, open-licensed typefaces for print and web."),
            CANVA,
        ],
        "Photoshop and Illustrator": [
            tool("Adobe Photoshop", "https://www.adobe.com/products/photoshop.html", "Photo editing, layers, masks and adjustments."),
            tool("Adobe Illustrator", "https://www.adobe.com/products/illustrator.html", "Vector drawing, logos and the pen tool."),
            tool("GIMP", "https://www.gimp.org/downloads/", "Free alternative to Photoshop."),
            tool("Inkscape", "https://inkscape.org/release/", "Free alternative to Illustrator for vector work."),
        ],
        "Layout and Production": [
            tool("Adobe InDesign", "https://www.adobe.com/products/indesign.html", "Multi-page layouts for magazines, brochures and books."),
            tool("Scribus", "https://www.scribus.net/downloads/", "Free desktop publishing alternative to InDesign."),
            tool("Behance", "https://www.behance.net/", "Publish your design portfolio and find inspiration."),
        ],
    },
    "Mobile App UI Design": {
        "Designing for Mobile": [
            FIGMA,
            tool("Apple Human Interface Guidelines", "https://developer.apple.com/design/human-interface-guidelines/", "Apple's official design guidance for iOS apps."),
            tool("Material Design 3", "https://m3.material.io/", "Google's design system and guidance for Android."),
        ],
        "Components and Design Systems": [
            FIGMA,
            tool("Apple Design Resources", "https://developer.apple.com/design/resources/", "Official iOS UI kits and templates."),
            tool("Material Design 3", "https://m3.material.io/", "Components, tokens and Figma kits for Android."),
        ],
        "Polish and Delivery": [
            FIGMA,
            tool("Jitter", "https://jitter.video/", "Design UI animations and micro-interactions."),
            tool("LottieFiles", "https://lottiefiles.com/", "Lightweight animations that ship in real apps."),
        ],
    },
    "Full Stack JavaScript Development": {
        "Modern JavaScript": [
            VS_CODE, NODE,
            tool("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "The standard reference for modern JavaScript."),
        ],
        "Back End with Node.js and Express": [
            NODE,
            tool("Postman", "https://www.postman.com/downloads/", "Send requests to test and debug your REST API."),
            tool("MongoDB Community Server", "https://www.mongodb.com/try/download/community", "Free database to run locally while you build."),
            tool("Express", "https://expressjs.com/", "Official Express documentation and guides."),
        ],
        "Front End and Deployment": [
            GIT, REACT_DOCS,
            tool("GitHub Desktop", "https://desktop.github.com/", "Commit and publish code without the command line."),
            tool("Vercel", "https://vercel.com/", "Deploy front ends and full stack apps for free."),
        ],
    },
    "Python Programming from Scratch": {
        "Python Basics": [
            PYTHON, VS_CODE,
            tool("Thonny", "https://thonny.org/", "Beginner-friendly Python editor with a built-in debugger."),
        ],
        "Working with Data": [
            PYTHON,
            tool("The Python Tutorial", "https://docs.python.org/3/tutorial/", "The official tutorial for lists, dicts, functions and files."),
            tool("JupyterLab", "https://jupyter.org/install", "Interactive notebooks for experimenting with data."),
        ],
        "Real-World Python": [
            PYTHON, GIT,
            tool("Requests", "https://requests.readthedocs.io/", "Documentation for the HTTP library used in this module."),
        ],
    },
    "Modern React Development": {
        "React Fundamentals": [NODE, VS_CODE, REACT_DOCS, REACT_DEVTOOLS],
        "Hooks and Application Structure": [
            REACT_DEVTOOLS,
            tool("React Router", "https://reactrouter.com/", "Official docs for routing in React apps."),
            tool("Vite", "https://vite.dev/guide/", "Fast build tool and dev server for React projects."),
        ],
        "Production-Ready React": [
            tool("Vitest", "https://vitest.dev/", "Fast test runner for Vite projects."),
            tool("React Testing Library", "https://testing-library.com/docs/react-testing-library/intro/", "Test components the way users use them."),
            tool("Lighthouse", "https://developer.chrome.com/docs/lighthouse/overview", "Audit performance, accessibility and SEO in Chrome."),
        ],
    },
    "Data Science & Machine Learning": {
        "Working with Data": [
            tool("Anaconda Distribution", "https://www.anaconda.com/download", "Python with pandas, NumPy and Jupyter pre-installed."),
            tool("JupyterLab", "https://jupyter.org/install", "Notebooks for exploring and visualising data."),
            tool("pandas documentation", "https://pandas.pydata.org/docs/", "Reference and user guide for data wrangling."),
        ],
        "Machine Learning Models": [
            tool("scikit-learn", "https://scikit-learn.org/stable/install.html", "Classic machine learning algorithms in Python."),
            COLAB,
            tool("Kaggle Datasets", "https://www.kaggle.com/datasets", "Free real-world datasets to practise on."),
        ],
        "From Model to Production": [
            tool("FastAPI", "https://fastapi.tiangolo.com/", "Serve your model as a fast Python API."),
            DOCKER,
            tool("MLflow", "https://mlflow.org/", "Track experiments and package models for deployment."),
        ],
    },
    "Artificial Intelligence Foundations": {
        "What AI Is": [
            tool("Teachable Machine", "https://teachablemachine.withgoogle.com/", "Train a simple model in the browser, no code needed."),
            tool("Elements of AI", "https://www.elementsofai.com/", "Free introductory AI course from the University of Helsinki."),
            COLAB,
        ],
        "Neural Networks and Language Models": [
            tool("TensorFlow Playground", "https://playground.tensorflow.org/", "See a neural network learn, live in your browser."),
            tool("Hugging Face", "https://huggingface.co/", "Try and download open AI models and datasets."),
            COLAB,
        ],
        "Using AI Responsibly": [
            tool("Google AI Studio", "https://aistudio.google.com/", "Practise prompting with Gemini for free."),
            tool("Claude", "https://claude.ai/", "AI assistant for practising prompts and reviewing writing."),
            tool("NIST AI Risk Management Framework", "https://www.nist.gov/itl/ai-risk-management-framework", "Guidance for using AI responsibly at work."),
        ],
    },
    "Cloud Architecture Fundamentals": {
        "Cloud Concepts": [
            tool("AWS Free Tier", "https://aws.amazon.com/free/", "Try core cloud services free for learning."),
            tool("AWS Pricing Calculator", "https://calculator.aws/", "Estimate what an architecture will cost."),
            tool("Microsoft Azure free account", "https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account", "Free Azure credit and always-free services."),
        ],
        "Designing Cloud Systems": [
            tool("draw.io", "https://www.drawio.com/", "Free architecture diagrams with cloud icon sets."),
            tool("AWS Well-Architected", "https://aws.amazon.com/architecture/well-architected/", "Design principles and review framework."),
            tool("AWS CLI", "https://aws.amazon.com/cli/", "Manage cloud resources from the command line."),
        ],
        "Modern Cloud Practices": [
            DOCKER,
            tool("Terraform", "https://developer.hashicorp.com/terraform/install", "Define infrastructure as code."),
            tool("Grafana", "https://grafana.com/grafana/download", "Dashboards for monitoring metrics and logs."),
        ],
    },
    "Computer Networking Fundamentals": {
        "How Networks Work": [WIRESHARK, PACKET_TRACER],
        "Addressing and Routing": [
            PACKET_TRACER,
            tool("IP Subnet Calculator", "https://www.calculator.net/ip-subnet-calculator.html", "Check your subnetting answers."),
            tool("GNS3", "https://www.gns3.com/software/download", "Emulate real routers and switches."),
        ],
        "Practical Networking": [
            WIRESHARK, NMAP,
            tool("PuTTY", "https://www.putty.org/", "SSH and serial client for configuring devices."),
        ],
    },
    "Product Management Masterclass": {
        "The Product Manager Role": [NOTION, MIRO],
        "Discovery and Prioritisation": [
            MIRO, JIRA,
            tool("Google Forms", "https://www.google.com/forms/about/", "Run quick customer surveys for discovery."),
        ],
        "Delivery and Growth": [JIRA, TRELLO, GA],
    },
    "Agile Project Management with Scrum": {
        "Agile Foundations": [
            tool("Manifesto for Agile Software Development", "https://agilemanifesto.org/", "The four values and twelve principles."),
            SCRUM_GUIDE, TRELLO,
        ],
        "Running Scrum": [JIRA, SCRUM_GUIDE, TRELLO],
        "Scaling and Improving": [
            JIRA, MIRO,
            tool("EasyRetro", "https://easyretro.io/", "Run sprint retrospectives with your team online."),
        ],
    },
    "Basics of Digital Marketing Strategy": {
        "Marketing Foundations": [
            tool("Google Trends", "https://trends.google.com/", "See what your audience is searching for."),
            tool("HubSpot Make My Persona", "https://www.hubspot.com/make-my-persona", "Build a buyer persona step by step."),
            CANVA,
        ],
        "Core Channels": [
            tool("Google Search Console", "https://search.google.com/search-console/about", "Monitor and improve how your site appears in search."),
            tool("Mailchimp", "https://mailchimp.com/", "Email marketing with a free starter plan."),
            tool("Google Ads", "https://ads.google.com/home/", "Run search and display advertising campaigns."),
        ],
        "Strategy and Measurement": [GA, LOOKER, GTM],
    },
    "Social Media Marketing & Content Creation": {
        "Social Media Strategy": [META_SUITE, CANVA, SHEETS],
        "Creating Content": [
            tool("CapCut", "https://www.capcut.com/", "Edit short-form video with captions and effects."),
            CANVA,
            tool("Adobe Express", "https://www.adobe.com/express/", "Quick social graphics and short videos."),
        ],
        "Growth and Measurement": [
            tool("Buffer", "https://buffer.com/", "Schedule posts and track engagement across platforms."),
            META_SUITE,
            tool("Metricool", "https://metricool.com/", "Social media analytics and reporting."),
        ],
    },
    "Marketing Analytics & Growth": {
        "Measurement Foundations": [
            GA, GTM,
            tool("Microsoft Clarity", "https://clarity.microsoft.com/", "Free heatmaps and session recordings."),
        ],
        "Experimentation": [
            SHEETS,
            tool("A/B test calculator", "https://abtestguide.com/calc/", "Check whether a test result is statistically significant."),
            tool("PostHog", "https://posthog.com/", "Product analytics and A/B testing with a free tier."),
        ],
        "Customer Value and Reporting": [
            LOOKER, SHEETS,
            tool("Power BI Desktop", "https://www.microsoft.com/en-us/power-platform/products/power-bi/desktop", "Free desktop tool for building dashboards."),
        ],
    },
    "Advanced Cybersecurity Essentials": {
        "Security Fundamentals": [
            tool("NIST Cybersecurity Framework", "https://www.nist.gov/cyberframework", "The standard framework for managing security risk."),
            tool("Bitwarden", "https://bitwarden.com/download/", "Free, open-source password manager."),
            tool("Have I Been Pwned", "https://haveibeenpwned.com/", "Check whether an email appeared in a data breach."),
        ],
        "Protecting Systems and Data": [
            OWASP_TOP10, WIRESHARK,
            tool("CyberChef", "https://gchq.github.io/CyberChef/", "Encode, decode, hash and encrypt data in the browser."),
        ],
        "Detection and Response": [
            tool("Wazuh", "https://wazuh.com/", "Free, open-source SIEM and threat detection."),
            tool("Security Onion", "https://securityonionsolutions.com/software", "Free platform for monitoring and incident response."),
            tool("CISA resources and tools", "https://www.cisa.gov/resources-tools", "Free guidance and services from the US cyber agency."),
        ],
    },
    "Ethical Hacking & Penetration Testing": {
        "Ethics and Lab Setup": [
            tool("VirtualBox", "https://www.virtualbox.org/wiki/Downloads", "Run isolated virtual machines for your practice lab."),
            tool("Kali Linux", "https://www.kali.org/get-kali/", "Linux distribution with penetration testing tools."),
            JUICE_SHOP,
        ],
        "Reconnaissance and Exploitation": [
            NMAP,
            tool("Burp Suite Community Edition", "https://portswigger.net/burp/communitydownload", "Intercept and test web application traffic."),
            JUICE_SHOP,
        ],
        "Post-Exploitation and Reporting": [
            tool("GTFOBins", "https://gtfobins.github.io/", "Reference for Linux privilege escalation techniques."),
            tool("PortSwigger Web Security Academy", "https://portswigger.net/web-security", "Free hands-on web security labs."),
            tool("TryHackMe", "https://tryhackme.com/", "Guided, legal hacking rooms for practice."),
        ],
    },
}

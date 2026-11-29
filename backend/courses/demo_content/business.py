COURSES = [
    {
        "title": "Product Management Masterclass",
        "category": "Management",
        "tutor": ("John", "Wick"),
        "price": "120000", "original_price": "150000", "level": "intermediate",
        "image": "product-management.jpg",
        "class_hours": 36, "duration_weeks": 8,
        "description": "Learn how great products are discovered, prioritised, built and launched, and how product "
                       "managers lead teams without formal authority.",
        "modules": [
            ("The Product Manager Role", [
                ("What a product manager does", 15, """\
A product manager (PM) decides **what** to build and **why**, working with design (how it looks and works) and engineering (how it's built).

### Core responsibilities
- Understand users and the market.
- Set product vision and strategy.
- Prioritise the roadmap.
- Align stakeholders and measure outcomes.

### Try it
Interview someone about a product they love and identify the problem it solves."""),
                ("Product vision and strategy", 15, """\
- **Vision**: the long-term future you're creating (inspiring, 3–5 years).
- **Strategy**: the choices that get you there: target users, key problems, how you'll win.
- **Goals/OKRs**: measurable outcomes for the next quarter.

A good strategy says what you **won't** do.

### Try it
Write a one-sentence vision and three objectives for a fictional fitness app."""),
                ("Working with stakeholders", 15, """\
PMs lead through influence.

### Habits that build trust
- Share context, not just decisions: explain the "why".
- Involve engineers and designers early.
- Communicate trade-offs openly.
- Say no respectfully, with data and reasoning.

### Try it
Draft a short update to leadership explaining why a requested feature is deprioritised."""),
            ]),
            ("Discovery and Prioritisation", [
                ("Customer discovery and interviews", 20, """\
Discovery reduces the risk of building the wrong thing.

### Interview tips
- Ask about **past behaviour**, not hypothetical futures ("Tell me about the last time…").
- Dig into problems, not solutions.
- Interview continuously: a few customers every week.

Map findings with an **opportunity solution tree**: outcome → opportunities → solutions → experiments.

### Try it
Write five non-leading interview questions about how people plan meals."""),
                ("Prioritisation frameworks", 20, """\
### Popular frameworks
- **RICE**: (Reach × Impact × Confidence) ÷ Effort.
- **MoSCoW**: Must, Should, Could, Won't.
- **Kano**: basic needs, performance features and delighters.
- **Value vs effort** matrix for quick sorting.

Frameworks support judgement; they don't replace it.

### Try it
Score five feature ideas with RICE and rank them."""),
                ("Roadmaps and user stories", 15, """\
Prefer **outcome-based roadmaps** (Now / Next / Later) over date-driven feature lists.

**User stories** frame work around value:
> As a *busy parent*, I want *to reorder last week's groceries* so that *I save time*.

Add clear **acceptance criteria** so the team knows when it's done.

### Try it
Write three user stories with acceptance criteria for a grocery app."""),
            ]),
            ("Delivery and Growth", [
                ("Working with agile teams", 15, """\
PMs typically own the **product backlog**: an ordered list of work.

### In practice
- Refine upcoming stories with the team before sprint planning.
- Be available to answer questions during the sprint.
- Attend reviews and use feedback to adjust priorities.

### Try it
Order a backlog of eight items and explain the top three choices."""),
                ("Metrics and experimentation", 20, """\
Measure outcomes, not output.

### Useful metrics
- **North Star metric**: the one number that best reflects customer value.
- **AARRR funnel**: Acquisition, Activation, Retention, Referral, Revenue.

### A/B testing
Change one thing, split traffic randomly, define success up front and wait for statistical significance.

### Try it
Pick a North Star metric for a music streaming app and justify it."""),
                ("Launching a product", 15, """\
### Launch checklist
- Clear positioning and messaging.
- Support, sales and marketing teams briefed.
- Analytics in place before launch.
- Staged rollout with feature flags.
- A plan to collect feedback in the first two weeks.

After launch, run a **retrospective**: what worked, what to change next time.

### Try it
Write a one-page launch plan for a new feature."""),
            ]),
        ],
    },
    {
        "title": "Agile Project Management with Scrum",
        "category": "Management",
        "tutor": ("Grace", "Mensah"),
        "price": "75000", "original_price": "150000", "level": "beginner",
        "image": "agile-scrum.jpg",
        "class_hours": 24, "duration_weeks": 6,
        "description": "Run projects the agile way: Scrum roles and events, backlogs, estimation, Kanban "
                       "and the metrics that keep teams delivering.",
        "modules": [
            ("Agile Foundations", [
                ("The Agile mindset and manifesto", 15, """\
Agile values (from the 2001 Agile Manifesto):
- **Individuals and interactions** over processes and tools.
- **Working software** over comprehensive documentation.
- **Customer collaboration** over contract negotiation.
- **Responding to change** over following a plan.

Agile delivers in small increments and learns from feedback.

### Try it
Think of a project that went off-track. Which agile value might have helped?"""),
                ("Agile vs traditional project management", 10, """\
**Waterfall** plans everything up front and delivers at the end. It suits fixed, well-understood work.

**Agile** plans a little, builds a little, and adjusts. It suits uncertain, changing work.

Many organisations use a **hybrid**: fixed milestones with agile delivery inside them.

### Try it
List two projects better suited to waterfall and two to agile."""),
                ("Scrum roles", 15, """\
Scrum has three accountabilities:
- **Product Owner**: maximises value; owns and orders the backlog.
- **Scrum Master**: coaches the team, removes impediments, protects the process.
- **Developers**: everyone building the increment (not just programmers).

Teams are small (around 10 or fewer) and cross-functional.

### Try it
Map the people on a recent project to these three roles."""),
            ]),
            ("Running Scrum", [
                ("Sprints and Scrum events", 20, """\
A **sprint** is a fixed timebox (usually 2 weeks) that produces a usable increment.

### Events
- **Sprint Planning**: choose the sprint goal and work.
- **Daily Scrum**: 15 minutes to inspect progress toward the goal.
- **Sprint Review**: demo the increment and gather feedback.
- **Retrospective**: improve how the team works.

### Try it
Draft an agenda for a 2-hour sprint planning meeting."""),
                ("Product backlog and user stories", 15, """\
The **product backlog** is an ordered list of everything that might be built. Items at the top are small and clear; items further down can be rough.

Good stories follow **INVEST**: Independent, Negotiable, Valuable, Estimable, Small, Testable.

A shared **Definition of Done** makes "done" mean the same thing to everyone.

### Try it
Split a large story ("users can manage their account") into four smaller ones."""),
                ("Estimation and velocity", 15, """\
Teams estimate relative size with **story points** (often Fibonacci: 1, 2, 3, 5, 8, 13).

**Planning poker**: everyone reveals estimates at once, then discusses differences.

**Velocity** (points completed per sprint) helps forecast, but it isn't a performance score; don't compare teams by it.

### Try it
Estimate five stories with a partner using planning poker."""),
            ]),
            ("Scaling and Improving", [
                ("Kanban and flow", 15, """\
Kanban visualises work on a board (To do → In progress → Done) and limits **work in progress (WIP)**.

### Why limit WIP?
Fewer things in progress means faster completion and fewer bottlenecks.

Track **cycle time** (start to finish) to spot delays.

### Try it
Set up a Kanban board for your personal tasks with a WIP limit of 3."""),
                ("Agile metrics and reporting", 15, """\
### Useful charts
- **Burndown**: work remaining in the sprint.
- **Burnup**: work completed versus total scope.
- **Cumulative flow**: where work piles up.

Report outcomes and progress toward goals, not just activity.

### Try it
Sketch a burndown chart for a sprint where scope was added midway."""),
                ("Retrospectives and continuous improvement", 10, """\
Retrospectives make the team better every sprint.

### Simple formats
- **Start / Stop / Continue**
- **Mad / Sad / Glad**
- **4Ls**: Liked, Learned, Lacked, Longed for

End with one or two concrete actions and an owner for each.

### Try it
Run a Start/Stop/Continue retro on your last week."""),
            ]),
        ],
    },
    {
        "title": "Basics of Digital Marketing Strategy",
        "category": "Marketing",
        "tutor": ("Wei", "Chang"),
        "price": "60000", "original_price": "150000", "level": "beginner",
        "image": "digital-marketing.jpg",
        "class_hours": 24, "duration_weeks": 6,
        "description": "Build a complete digital marketing plan: audiences, positioning, SEO, content, email, "
                       "paid ads and measuring what works.",
        "modules": [
            ("Marketing Foundations", [
                ("What digital marketing covers", 10, """\
Digital marketing promotes products through online channels.

### Main channels
- **Search**: SEO and paid search.
- **Social media**: organic and paid.
- **Content**: blogs, video, podcasts.
- **Email** and **affiliate/influencer** partnerships.

Channels are categorised as **owned** (your site), **earned** (press, shares) and **paid** (ads).

### Try it
List the channels a local café could use and label each owned, earned or paid."""),
                ("Know your audience: personas and journeys", 15, """\
Marketing works when it speaks to a specific person.

### Build a persona
Demographics, goals, pain points, where they spend time online, and objections to buying.

### Map the journey
**Awareness → Consideration → Decision → Retention.** Each stage needs different content.

### Try it
Create a persona for an online language course and map their journey."""),
                ("Positioning and value proposition", 15, """\
**Positioning** is the place your brand holds in customers' minds compared with alternatives.

A simple template:
> For *[target customer]* who *[need]*, *[product]* is a *[category]* that *[key benefit]*. Unlike *[alternative]*, we *[differentiator]*.

### Try it
Write a positioning statement for your favourite brand."""),
            ]),
            ("Core Channels", [
                ("Search engine optimisation (SEO)", 20, """\
SEO earns free traffic from search engines.

### Three pillars
- **Technical**: fast, mobile-friendly, crawlable pages.
- **On-page**: content that matches search intent, good titles and headings.
- **Off-page**: links from reputable sites.

Start with **keyword research**: what your audience actually types.

### Try it
Find five keywords your audience might search and check their competition."""),
                ("Content and email marketing", 20, """\
**Content marketing** attracts people with useful material: guides, videos, tools.

**Email** is the highest-ROI owned channel:
- Grow a list with a valuable lead magnet.
- Segment subscribers by interest.
- Automate a welcome sequence.
- Test subject lines and send times.

### Try it
Plan a three-email welcome sequence for a new subscriber."""),
                ("Paid advertising basics", 20, """\
Paid ads buy reach quickly.

### Platforms
- **Search ads** (Google): capture existing demand.
- **Social ads** (Meta, TikTok, LinkedIn): create demand with targeting.

### Key terms
CPC (cost per click), CTR (click-through rate), CPA (cost per acquisition), ROAS (return on ad spend).

Start small, test creatives, and scale what's profitable.

### Try it
Write three ad headlines for the same product and predict which will win."""),
            ]),
            ("Strategy and Measurement", [
                ("Setting goals and KPIs", 15, """\
Goals should be **SMART**: Specific, Measurable, Achievable, Relevant, Time-bound.

Match KPIs to the funnel stage:
- Awareness → reach, impressions.
- Consideration → clicks, time on site.
- Conversion → sign-ups, sales, conversion rate.
- Retention → repeat purchases, churn.

### Try it
Turn "get more customers" into a SMART goal with two KPIs."""),
                ("Analytics and attribution", 15, """\
Use **Google Analytics** to see where visitors come from and what they do.

- Tag campaign links with **UTM parameters**.
- Set up **conversions** for key actions.
- **Attribution models** decide which channels get credit for a sale; no model is perfect.

### Try it
Create UTM-tagged links for an email and an Instagram post."""),
                ("Building your digital marketing plan", 15, """\
### Plan outline
1. Situation analysis (SWOT, competitors).
2. Audience and positioning.
3. SMART goals and KPIs.
4. Channel mix and content calendar.
5. Budget.
6. Measurement and review cadence.

### Try it
Draft a one-page 90-day marketing plan for a small business."""),
            ]),
        ],
    },
    {
        "title": "Social Media Marketing & Content Creation",
        "category": "Marketing",
        "tutor": ("Sofia", "Martinez"),
        "price": "52500", "original_price": "105000", "level": "beginner",
        "image": "social-media.jpg",
        "class_hours": 20, "duration_weeks": 5,
        "description": "Grow an engaged audience on Instagram, TikTok, LinkedIn and more with a clear strategy, "
                       "scroll-stopping content and smart use of analytics and ads.",
        "modules": [
            ("Social Media Strategy", [
                ("Choosing the right platforms", 15, """\
Be where your audience already is.

- **Instagram**: visual brands, lifestyle, products.
- **TikTok**: short entertaining video, younger audiences.
- **LinkedIn**: B2B, careers, thought leadership.
- **YouTube**: long-form education and search.
- **Facebook**: communities and local businesses.

Do two platforms well rather than five badly.

### Try it
Choose two platforms for a fitness coach and justify each."""),
                ("Defining your brand voice", 10, """\
Brand voice is your personality in words: playful or serious, expert or friendly.

Write a short **voice guide**: three adjectives, words you use, words you avoid, and example posts.

Consistency builds recognition and trust.

### Try it
Write the same announcement in two different brand voices."""),
                ("Content pillars and calendars", 15, """\
**Content pillars** are 3–5 recurring themes, such as tips, behind the scenes, customer stories and offers.

A **content calendar** plans posts by date, platform, pillar and format. Batch-create content to save time.

### Try it
Define four pillars for a bakery and plan one week of posts."""),
            ]),
            ("Creating Content", [
                ("Writing captions and hooks", 15, """\
You have about **1–3 seconds** to stop the scroll.

### Hook formulas
- A bold claim: "You're storing bread wrong."
- A question: "Why do your plants keep dying?"
- A number: "3 mistakes every new runner makes."

End with a clear **call to action**: comment, save, share or click.

### Try it
Write five hooks for the same topic and pick the strongest."""),
                ("Short-form video", 20, """\
Reels, TikToks and Shorts get the most reach.

### Tips
- Hook in the first second, with motion or text on screen.
- Film vertically (9:16) in good light.
- Add captions; many people watch without sound.
- Keep it short, and cut every unnecessary second.
- Use trends, but adapt them to your niche.

### Try it
Film a 15-second tip video on your phone and edit it with captions."""),
                ("Design tools for social content", 15, """\
You don't need to be a designer.

- **Canva** for graphics and carousels with brand templates.
- **CapCut** for video editing.
- Keep consistent colours and fonts so posts are recognisable.
- Carousels with one idea per slide get high saves.

### Try it
Create a 5-slide educational carousel in Canva."""),
            ]),
            ("Growth and Measurement", [
                ("Community management", 10, """\
Social media is a conversation, not a billboard.

- Reply to comments and messages quickly.
- Ask questions and feature user content.
- Handle criticism publicly with empathy, then take details private.

Engaged communities boost reach because platforms reward interaction.

### Try it
Write replies to a positive comment, a question and a complaint."""),
                ("Social media analytics", 15, """\
Track what matters:
- **Reach and impressions**: how many saw it.
- **Engagement rate**: interactions ÷ reach.
- **Saves and shares**: strong signals of value.
- **Clicks and conversions**: business results.

Review monthly: double down on top formats, drop what flops.

### Try it
Find your three best-performing posts and identify what they share."""),
                ("Influencers and paid social", 15, """\
### Influencer marketing
Micro-influencers (10k–100k followers) often deliver higher engagement and trust. Check audience fit and engagement, not just follower count.

### Paid social
Boost proven organic posts, target by interests and lookalike audiences, and retarget people who visited your site.

### Try it
Outline a small influencer campaign with a budget and success metrics."""),
            ]),
        ],
    },
    {
        "title": "Marketing Analytics & Growth",
        "category": "Marketing",
        "tutor": ("Omar", "Haddad"),
        "price": "97500", "original_price": "195000", "level": "advanced",
        "image": "marketing-analytics.jpg",
        "class_hours": 32, "duration_weeks": 8,
        "description": "Use data to grow faster: tracking, funnels, cohorts, A/B testing, customer lifetime value "
                       "and dashboards that drive decisions.",
        "modules": [
            ("Measurement Foundations", [
                ("Setting up tracking correctly", 20, """\
Bad tracking means bad decisions.

### Essentials
- Define a **tracking plan**: every event, its name and its properties.
- Use **Google Tag Manager** to deploy tags without code changes.
- Track key events: sign-up, add to cart, purchase.
- Respect consent and privacy laws (GDPR, cookie banners).

### Try it
Write a tracking plan with ten events for an online store."""),
                ("Funnels and conversion rates", 15, """\
A funnel shows how many people complete each step.

Example: visit 10,000 → product view 4,000 → cart 800 → purchase 200.
Overall conversion = 200 ÷ 10,000 = **2%**.

Look for the biggest **drop-off** and fix that step first.

### Try it
Calculate step-by-step conversion rates for the funnel above and find the weakest step."""),
                ("Cohort and retention analysis", 20, """\
A **cohort** groups users by when they joined. Retention tables show what share of each cohort returns over time.

- Flattening curves mean you've found product–market fit with that group.
- Compare cohorts before and after a change to see its effect.

### Try it
Build a simple retention table in a spreadsheet from sample sign-up data."""),
            ]),
            ("Experimentation", [
                ("A/B testing done right", 20, """\
### Process
1. Form a hypothesis: "Changing X will improve Y because Z."
2. Choose one primary metric.
3. Calculate the **sample size** needed before starting.
4. Randomly split traffic and run for full weeks.
5. Don't peek and stop early.

### Try it
Write a hypothesis and success metric for testing a new pricing page headline."""),
                ("Statistics for marketers", 20, """\
- **Statistical significance** (p < 0.05) means the result is unlikely due to chance.
- **Confidence intervals** show the plausible range of the true effect.
- **Statistical power** is the chance of detecting a real effect; low traffic means low power.
- Correlation isn't causation; experiments establish causation.

### Try it
Use an online significance calculator on: A 120/2,400 vs B 150/2,400 conversions."""),
                ("Growth loops and experiments backlog", 15, """\
**Growth loops** are self-reinforcing: new users create content or invites that bring more users.

Keep an **experiment backlog**, score ideas with **ICE** (Impact, Confidence, Ease), and run tests every week.

### Try it
Sketch the growth loop of a product you use (e.g. referrals, shared content)."""),
            ]),
            ("Customer Value and Reporting", [
                ("Customer lifetime value and CAC", 20, """\
- **CAC** (customer acquisition cost) = marketing spend ÷ new customers.
- **LTV** (lifetime value) ≈ average order value × purchases per year × years retained × margin.

A healthy business typically aims for **LTV:CAC ≥ 3:1** and recovers CAC within 12 months.

### Try it
Compute LTV and CAC for a store with sample numbers, then judge its health."""),
                ("Building marketing dashboards", 15, """\
A good dashboard answers specific questions at a glance.

### Principles
- Start with 5–7 key metrics tied to goals.
- Show trends over time and compare to targets.
- Put the most important number top-left.
- Tools: Looker Studio, Power BI, Tableau.

### Try it
Sketch a one-screen dashboard for a monthly marketing review."""),
                ("Turning data into decisions", 10, """\
Data is useful only when it changes what you do.

### Present insights as
1. **What happened** (the data).
2. **Why it matters** (the insight).
3. **What we should do** (the recommendation).

Keep it short, visual and honest about uncertainty.

### Try it
Write a three-sentence insight from your dashboard for a manager."""),
            ]),
        ],
    },
]

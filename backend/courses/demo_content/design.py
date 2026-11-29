COURSES = [
    {
        "title": "Introduction to UI/UX Design",
        "category": "Design",
        "tutor": ("Tony", "Stark"),
        "price": "75000", "original_price": "150000", "level": "beginner",
        "image": "ui-ux-design.jpg",
        "class_hours": 24, "duration_weeks": 6,
        "description": "Learn how to research users, sketch wireframes and turn them into clear, usable interfaces. "
                       "You'll finish with a tested prototype of a small mobile app.",
        "modules": [
            ("Foundations of UX", [
                ("What UX and UI design actually mean", 10, """\
**UX (user experience)** is how a product *works* for the person using it: can they reach their goal quickly and without confusion? **UI (user interface)** is what they *see and touch*: layout, colour, type and controls.

### Key ideas
- Good UX starts with a problem, not a screen.
- UI is the visible layer of UX decisions; a beautiful UI can't rescue a confusing flow.
- Design is iterative: research → design → test → refine.

### Try it
Pick an app you use daily. Write down one task that feels slow or confusing, and one that feels effortless. What makes the difference?"""),
                ("Understanding users with research", 15, """\
You are not your user. Research replaces assumptions with evidence.

### Common methods
- **Interviews**: 5–8 one-to-one conversations reveal most major needs.
- **Surveys**: good for numbers ("how many?"), weak for reasons ("why?").
- **Observation**: watch people use a product; what they do beats what they say.

### Turning research into insight
Group your notes into themes (affinity mapping), then write **personas**: short profiles of typical users, their goals and frustrations.

### Try it
Interview two friends about how they plan their week. Note three frustrations they share."""),
                ("User journeys and information architecture", 15, """\
A **user journey** maps the steps someone takes to reach a goal, including what they think and feel at each step. Pain points in the journey are design opportunities.

**Information architecture (IA)** is how content is organised and labelled so people can find it.

### Tools
- **Sitemaps** show the hierarchy of screens.
- **Card sorting** asks users to group topics, revealing their mental model.
- **User flows** chart the screens and decisions for one task.

### Try it
Draw the user flow for "reset my password" in an app of your choice."""),
            ]),
            ("Wireframing and Prototyping", [
                ("Sketching and low-fidelity wireframes", 15, """\
Wireframes are the blueprints of a screen: boxes, labels and placeholders, no colour or imagery. Keeping them rough makes them cheap to change.

### Tips
- Sketch 5–8 quick variations before committing to one (**crazy eights**).
- Put the most important action where the eye lands first.
- Use real-ish content; "Lorem ipsum" hides layout problems.

### Try it
Sketch three different home screens for a recipe app on paper in 10 minutes."""),
                ("Layout, grids and visual hierarchy", 15, """\
Hierarchy tells users what matters most. You create it with **size, weight, colour, spacing and position**.

### Grids
An 8-point spacing system and a 4- or 12-column grid keep layouts consistent and easy to build.

### Principles
- **Proximity**: related items sit close together.
- **Alignment**: everything lines up with something.
- **Contrast**: the primary action stands out from secondary ones.
- **White space** is not wasted space; it groups and calms.

### Try it
Redesign one of your sketches on an 8-point grid and give it exactly one primary button."""),
                ("Interactive prototypes", 15, """\
A prototype links screens so people can click through a flow before anything is built.

### Fidelity levels
- **Low**: linked wireframes, great for testing structure.
- **High**: real visuals and micro-interactions, great for testing feel and for developer handoff.

### Good practice
Prototype only the flows you plan to test. Name frames clearly and add simple transitions so testers aren't confused.

### Try it
Link your recipe-app screens into a clickable flow: browse → recipe → save."""),
            ]),
            ("Testing and Handoff", [
                ("Usability testing", 15, """\
Five users typically uncover most major usability issues. Give each person a realistic task and **stay quiet** while they work.

### Running a session
1. Explain you're testing the design, not them.
2. Ask them to think aloud.
3. Note where they hesitate, backtrack or give up.
4. Ask follow-up questions at the end, not during.

### Try it
Test your prototype with two people and list every point of hesitation."""),
                ("Accessibility essentials", 15, """\
Accessible design works for people with visual, motor, hearing and cognitive differences, and makes products better for everyone.

### Checklist
- Text contrast of at least **4.5:1** against its background.
- Touch targets of at least **44×44 px**.
- Never use colour as the only signal (add icons or text).
- Every form field has a visible label.
- Content works with keyboard and screen readers.

### Try it
Check your prototype's colours with a contrast checker and fix any failures."""),
                ("Iterating and handing off to developers", 10, """\
Design is never finished after one round. Prioritise issues by **severity × frequency**, fix the worst, and test again.

### Handoff
- Use consistent components and named styles for colour and type.
- Document states: empty, loading, error, success.
- Annotate behaviour that a static screen can't show.

### Try it
Write a one-page handoff note for your recipe app covering components, states and spacing rules."""),
            ]),
        ],
    },
    {
        "title": "Graphic Design with Adobe Creative Suite",
        "category": "Design",
        "tutor": ("Elena", "Rossi"),
        "price": "67500", "original_price": "135000", "level": "beginner",
        "image": "adobe-graphic-design.jpg",
        "class_hours": 30, "duration_weeks": 8,
        "description": "Master the core principles of graphic design and put them to work in Photoshop, Illustrator "
                       "and InDesign, from colour and type to print-ready layouts.",
        "modules": [
            ("Design Principles", [
                ("Colour theory for designers", 15, """\
Colour sets mood and guides attention.

### Basics
- **Hue** (the colour), **saturation** (intensity) and **value** (lightness).
- **Complementary** colours sit opposite on the wheel and create contrast.
- **Analogous** colours sit side by side and feel harmonious.

### Colour models
- **RGB** for screens, **CMYK** for print. Always design in the model you'll output to.

### Try it
Build a 5-colour palette for a coffee brand: one dominant, two supporting, one accent, one neutral."""),
                ("Typography that communicates", 15, """\
Type is the voice of a design.

### Essentials
- **Serif** fonts feel traditional; **sans-serif** feel modern and clean.
- Limit a design to **two typefaces**.
- Create hierarchy with size and weight, not five different fonts.
- Mind **leading** (line spacing), **tracking** (letter spacing) and **kerning** (pairs of letters).

### Try it
Set the same headline in three different typefaces and note how the message changes."""),
                ("Composition and balance", 10, """\
Composition is how elements are arranged in a space.

### Techniques
- **Rule of thirds**: place focal points on the thirds lines.
- **Symmetry** feels stable; **asymmetry** feels dynamic.
- **Visual weight**: large, dark or saturated elements feel heavier.
- Lead the eye with lines, direction and contrast.

### Try it
Recreate a poster you like using only grey boxes to see its underlying composition."""),
            ]),
            ("Photoshop and Illustrator", [
                ("Photoshop: layers, masks and adjustments", 20, """\
Photoshop edits **raster** (pixel) images.

### Core workflow
- Keep every change on its own **layer**.
- Use **layer masks** instead of the eraser, so edits stay reversible.
- Use **adjustment layers** (Curves, Hue/Saturation) for non-destructive colour work.
- Convert photos to **Smart Objects** before scaling or filtering.

### Try it
Cut a person out of a photo with a mask and place them on a new background."""),
                ("Illustrator: vectors and the pen tool", 20, """\
Illustrator creates **vector** graphics made of paths, which scale to any size without losing quality. That makes it the tool for logos and icons.

### Key tools
- **Pen tool**: click for corners, click-drag for curves.
- **Shape Builder**: merge and subtract simple shapes into complex ones.
- **Pathfinder**: combine shapes precisely.

### Try it
Build a simple logo mark from circles and rectangles using Shape Builder."""),
                ("Designing a logo and brand mark", 15, """\
A good logo is **simple, memorable, versatile and appropriate**.

### Process
1. Research the brand, audience and competitors.
2. Sketch dozens of ideas on paper.
3. Refine the best three in Illustrator in black and white first.
4. Add colour last and test at small sizes.

### Try it
Design a logo for a fictional bakery and test it at 32 px wide."""),
            ]),
            ("Layout and Production", [
                ("InDesign: multi-page layouts", 15, """\
InDesign is built for brochures, magazines and books.

### Features to master
- **Master (parent) pages** for repeating elements like page numbers.
- **Paragraph and character styles** for consistent type.
- **Text threading** to flow copy across frames and pages.

### Try it
Lay out a 4-page event brochure using a parent page and two paragraph styles."""),
                ("Preparing files for print and web", 10, """\
Output mistakes are costly, so check before you send.

### Print
- CMYK colour, **300 dpi** images, **3 mm bleed**, fonts embedded, export as PDF/X.

### Web
- RGB colour, export at the size you need (2× for high-density screens), compress JPG/WebP, use SVG for logos and icons.

### Try it
Export your brochure as a print PDF with bleed and as a web-optimised PDF."""),
                ("Building your design portfolio", 10, """\
A portfolio shows how you think, not just what you made.

### Tips
- Show 4–6 strong projects rather than 20 weak ones.
- For each, explain the problem, your process and the result.
- Include sketches and iterations.

### Try it
Write a short case study for one project from this course."""),
            ]),
        ],
    },
    {
        "title": "Mobile App UI Design",
        "category": "Design",
        "tutor": ("Amara", "Okafor"),
        "price": "82500", "original_price": "165000", "level": "intermediate",
        "image": "mobile-ui-design.jpg",
        "class_hours": 28, "duration_weeks": 8,
        "description": "Design polished, platform-aware mobile interfaces: navigation patterns, touch-friendly "
                       "components, design systems and motion.",
        "modules": [
            ("Designing for Mobile", [
                ("Mobile-first thinking", 10, """\
Small screens force focus. Designing mobile-first means deciding what truly matters.

### Constraints to design for
- One-handed use: key actions within thumb reach (bottom of the screen).
- Interrupted sessions: people switch apps constantly, so save state.
- Variable connectivity: show progress and handle offline gracefully.

### Try it
Take a desktop website you know and list the 3 actions its mobile version must keep."""),
                ("iOS and Android design guidelines", 15, """\
Apple's **Human Interface Guidelines** and Google's **Material Design** describe platform conventions users already know.

### Notable differences
- Navigation: iOS favours a bottom tab bar; Android supports a navigation bar and drawer.
- Back: Android has a system back gesture; iOS relies on in-app back buttons and swipe.
- Typography: San Francisco (iOS) vs Roboto (Android).

Follow conventions unless you have a strong reason not to.

### Try it
Compare one app on both platforms and note three differences."""),
                ("Navigation patterns", 15, """\
Navigation should make it obvious where users are and where they can go.

### Patterns
- **Tab bar**: 3–5 top-level destinations.
- **Stack navigation**: drill down into detail, then back.
- **Modals**: focused tasks that must be completed or cancelled.
- **Search**: essential for large content sets.

### Try it
Map the navigation of a banking app you use and identify each pattern."""),
            ]),
            ("Components and Design Systems", [
                ("Touch-friendly components", 15, """\
Fingers are less precise than cursors.

### Rules
- Minimum touch target: **44 pt (iOS) / 48 dp (Android)**.
- Leave spacing between tappable items.
- Give instant feedback on press (highlight, ripple or haptic).
- Prefer native controls (pickers, switches) for familiarity.

### Try it
Design a settings screen with toggles, a list and a primary button that meets these sizes."""),
                ("Building a mobile design system", 20, """\
A design system keeps an app consistent as it grows.

### Layers
1. **Tokens**: colours, type sizes, spacing, radii.
2. **Components**: buttons, inputs, cards, list rows.
3. **Patterns**: forms, onboarding, empty states.

Use component variants for states (default, pressed, disabled) and support dark mode from the start.

### Try it
Create tokens and three components for a habit-tracker app."""),
                ("Forms and input on small screens", 15, """\
Typing on a phone is slow, so ask for less.

### Best practices
- Show the right keyboard (email, number, phone).
- Use autofill and sensible defaults.
- Validate inline, as the user goes.
- Keep labels visible; placeholders disappear when typing.

### Try it
Redesign a 10-field sign-up form so it needs 4 fields or fewer."""),
            ]),
            ("Polish and Delivery", [
                ("Motion and micro-interactions", 15, """\
Motion explains change: where something came from and where it went.

### Guidelines
- Keep durations short: **150–300 ms**.
- Use easing; nothing in nature moves linearly.
- Respect the system "reduce motion" setting.

### Try it
Prototype a "like" button animation and a screen transition."""),
                ("Onboarding and empty states", 10, """\
First impressions decide whether people stay.

### Onboarding
Show value fast. Ask for permissions only when needed, with a reason.

### Empty states
An empty screen should explain what goes there and offer the action to fill it.

### Try it
Design the empty state for a to-do list with no tasks."""),
                ("Prototyping and handoff for mobile", 15, """\
Test your designs on a real device; scale and touch feel very different from a monitor.

### Handoff checklist
- Specs in pt/dp, not pixels.
- Assets exported at 1×, 2× and 3×.
- All states and edge cases (long names, slow network) documented.

### Try it
Mirror your prototype to your phone and test it with one person."""),
            ]),
        ],
    },
]

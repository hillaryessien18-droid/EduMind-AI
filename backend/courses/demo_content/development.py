COURSES = [
    {
        "title": "Full Stack JavaScript Development",
        "category": "Development",
        "tutor": ("David", "Smith"),
        "price": "37500", "original_price": "150000", "level": "intermediate",
        "image": "javascript.jpg",
        "class_hours": 48, "duration_weeks": 12,
        "description": "Build complete web applications with JavaScript end to end: modern JS, Node.js and Express "
                       "APIs, databases, and a React front end, then deploy it.",
        "modules": [
            ("Modern JavaScript", [
                ("Variables, functions and modern syntax", 20, """\
Modern JavaScript (ES2015+) is cleaner and safer than the old style.

### Essentials
- Use `const` by default, `let` when a value changes; avoid `var`.
- Arrow functions: `const add = (a, b) => a + b;`
- Template literals: `` `Hello, ${name}!` ``
- Destructuring: `const { title, price } = course;`
- Spread: `const all = [...frontend, ...backend];`

### Try it
Rewrite an old-style function using `const`, an arrow function and destructuring."""),
                ("Arrays, objects and higher-order functions", 20, """\
Most app logic is transforming lists of data.

```js
const courses = [{ title: "JS", price: 25 }, { title: "Python", price: 30 }];
const titles = courses.map((c) => c.title);
const cheap = courses.filter((c) => c.price < 30);
const total = courses.reduce((sum, c) => sum + c.price, 0);
```

`map`, `filter` and `reduce` return new values instead of changing the original, which makes bugs easier to avoid.

### Try it
Given an array of orders, compute the total revenue for orders over $50."""),
                ("Asynchronous JavaScript: promises and async/await", 25, """\
Network requests take time. JavaScript handles this without freezing the page.

```js
async function loadCourses() {
  try {
    const res = await fetch("/api/courses/");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("Could not load courses", err);
  }
}
```

Use `Promise.all` to run independent requests in parallel.

### Try it
Fetch two public APIs in parallel and log both results."""),
            ]),
            ("Back End with Node.js and Express", [
                ("Node.js and npm fundamentals", 15, """\
**Node.js** runs JavaScript outside the browser; **npm** installs packages.

### Key commands
- `npm init -y` creates `package.json`.
- `npm install express` adds a dependency.
- `node index.js` runs a script.

Node uses **ES modules** (`import`) or CommonJS (`require`); pick one per project.

### Try it
Create a script that reads a JSON file and prints how many items it contains."""),
                ("Building a REST API with Express", 25, """\
```js
import express from "express";
const app = express();
app.use(express.json());

const notes = [];
app.get("/api/notes", (req, res) => res.json(notes));
app.post("/api/notes", (req, res) => {
  const note = { id: notes.length + 1, text: req.body.text };
  notes.push(note);
  res.status(201).json(note);
});
app.listen(3000);
```

### REST conventions
`GET` reads, `POST` creates, `PUT/PATCH` updates, `DELETE` removes. Return correct status codes (200, 201, 400, 404).

### Try it
Add `DELETE /api/notes/:id` that returns 404 if the note doesn't exist."""),
                ("Databases and authentication", 25, """\
Real apps persist data and know who the user is.

### Databases
- **SQL** (PostgreSQL): structured tables, relationships, transactions.
- **NoSQL** (MongoDB): flexible documents.
Use an ORM/ODM (Prisma, Mongoose) to query safely.

### Authentication
- Hash passwords with **bcrypt**; never store plain text.
- Issue a session cookie or a **JWT** after login.
- Protect routes with middleware that checks the token.

### Try it
Add a users table and a login route that returns a JWT."""),
            ]),
            ("Front End and Deployment", [
                ("React components and state", 25, """\
React builds UIs from **components**: functions that return markup.

```jsx
function Counter() {
  const [count, setCount] = useState(0);
  return <button onClick={() => setCount(count + 1)}>Clicked {count} times</button>;
}
```

Data flows down through **props**; state lives in the component that owns it.

### Try it
Build a `NoteList` component that renders notes passed in as props."""),
                ("Connecting the front end to your API", 20, """\
Load data in an effect and keep loading and error states:

```jsx
useEffect(() => {
  fetch("/api/notes").then((r) => r.json()).then(setNotes).catch(setError);
}, []);
```

### Watch out for
- **CORS**: the API must allow your front end's origin.
- Show a spinner while loading and a message on error.
- Never put secrets in front-end code.

### Try it
Connect your React app to the notes API and add a form to create notes."""),
                ("Deploying a full stack app", 15, """\
### Steps
1. Put configuration in **environment variables** (database URL, secrets).
2. Build the front end (`npm run build`) and host it on a static host or CDN.
3. Deploy the API to a platform (Render, Railway, Fly.io) with a managed database.
4. Use HTTPS and set the front end's API URL to the production API.

### Try it
Deploy your notes app and share the link with a friend."""),
            ]),
        ],
    },
    {
        "title": "Python Programming from Scratch",
        "category": "Development",
        "tutor": ("Daniel", "Kim"),
        "price": "45000", "original_price": "120000", "level": "beginner",
        "image": "python.jpg",
        "class_hours": 32, "duration_weeks": 8,
        "description": "Start coding with Python, no experience needed. Learn the fundamentals, work with data "
                       "and files, and finish by building and automating real tasks.",
        "modules": [
            ("Python Basics", [
                ("Setting up Python and your first program", 15, """\
Install Python 3 from python.org (tick "Add to PATH" on Windows) and a code editor such as VS Code.

```python
name = input("What's your name? ")
print(f"Hello, {name}! Welcome to Python.")
```

Run it with `python hello.py`.

### Try it
Write a program that asks for two numbers and prints their sum."""),
                ("Variables, data types and operators", 15, """\
Python's core types:
- `int` (42), `float` (3.14), `str` ("hello"), `bool` (True/False)

```python
price = 19.99
quantity = 3
total = price * quantity
print(f"Total: {total:.2f}")
```

Convert between types with `int()`, `float()`, `str()`.

### Try it
Convert a temperature from Celsius to Fahrenheit: `F = C * 9 / 5 + 32`."""),
                ("Conditions and loops", 20, """\
```python
score = int(input("Score: "))
if score >= 70:
    print("Pass")
elif score >= 50:
    print("Resit")
else:
    print("Fail")

for i in range(1, 6):
    print(i, "squared is", i * i)
```

Indentation defines blocks in Python; use 4 spaces.

### Try it
Print the numbers 1–30, replacing multiples of 3 with "Fizz" and of 5 with "Buzz"."""),
            ]),
            ("Working with Data", [
                ("Lists, dictionaries and sets", 20, """\
```python
fruits = ["apple", "banana", "cherry"]     # ordered list
fruits.append("mango")

ages = {"Ada": 36, "Linus": 28}            # key -> value
ages["Grace"] = 45

unique = set([1, 2, 2, 3])                 # {1, 2, 3}
```

List comprehensions build lists concisely:
`squares = [n * n for n in range(10) if n % 2 == 0]`

### Try it
Count how many times each word appears in a sentence using a dictionary."""),
                ("Functions and modules", 20, """\
Functions package reusable logic.

```python
def average(numbers: list[float]) -> float:
    \"\"\"Return the mean of a non-empty list.\"\"\"
    return sum(numbers) / len(numbers)

print(average([70, 85, 90]))
```

Import code from the standard library or your own files:
`from statistics import median`

### Try it
Write a `grade(score)` function and import it from another file."""),
                ("Files and error handling", 15, """\
```python
try:
    with open("notes.txt", encoding="utf-8") as f:
        for line in f:
            print(line.strip())
except FileNotFoundError:
    print("No notes yet.")
```

`with` closes the file automatically. Catch specific exceptions, not every error.

### Try it
Write a program that appends a line to a diary file each time it runs."""),
            ]),
            ("Real-World Python", [
                ("Object-oriented programming", 20, """\
Classes bundle data and behaviour.

```python
class BankAccount:
    def __init__(self, owner: str, balance: float = 0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.balance += amount
```

### Try it
Add a `withdraw` method that refuses to overdraw the account."""),
                ("Using packages: requests and CSV data", 20, """\
Install packages with `pip install requests`.

```python
import csv, requests

data = requests.get("https://api.github.com/repos/python/cpython").json()
print(data["stargazers_count"])

with open("sales.csv", newline="") as f:
    rows = list(csv.DictReader(f))
print(sum(float(r["amount"]) for r in rows))
```

Use a **virtual environment** (`python -m venv .venv`) per project.

### Try it
Read a CSV of expenses and print the total per category."""),
                ("Final project: automate a task", 25, """\
Put it all together by automating something you do by hand.

### Ideas
- Rename and sort files in your Downloads folder by type.
- Summarise a monthly spending CSV into a report.
- Check a website daily and alert you when it changes.

### Checklist
Break the task into functions, handle errors, and add a short README explaining how to run it."""),
            ]),
        ],
    },
    {
        "title": "Modern React Development",
        "category": "Development",
        "tutor": ("Lucas", "Bennett"),
        "price": "90000", "original_price": "180000", "level": "intermediate",
        "image": "react.jpg",
        "class_hours": 36, "duration_weeks": 9,
        "description": "Build fast, maintainable user interfaces with React and TypeScript: components, hooks, "
                       "routing, data fetching, testing and performance.",
        "modules": [
            ("React Fundamentals", [
                ("Components and JSX", 20, """\
A component is a function that returns JSX.

```tsx
type Props = { title: string; price: number };

function CourseCard({ title, price }: Props) {
  return (
    <article className="card">
      <h3>{title}</h3>
      <p>${price}</p>
    </article>
  );
}
```

Keep components small, and name them for what they show.

### Try it
Create a `ProfileCard` that shows a name, role and avatar."""),
                ("State and events", 20, """\
State is data that changes over time and re-renders the UI.

```tsx
const [query, setQuery] = useState("");
<input value={query} onChange={(e) => setQuery(e.target.value)} />
```

- Never mutate state directly; create new arrays/objects.
- Lift state up to the closest common parent when siblings need it.

### Try it
Build a searchable list that filters as you type."""),
                ("Lists, keys and conditional rendering", 15, """\
```tsx
{courses.length === 0 ? (
  <p>No courses yet.</p>
) : (
  courses.map((c) => <CourseCard key={c.id} {...c} />)
)}
```

Keys must be stable and unique (use IDs, not array indexes) so React can track items.

### Try it
Render a to-do list with done/undone styling and an empty state."""),
            ]),
            ("Hooks and Application Structure", [
                ("useEffect and data fetching", 20, """\
Effects synchronise a component with something outside React.

```tsx
useEffect(() => {
  let cancelled = false;
  fetch(`/api/courses/${id}/`)
    .then((r) => r.json())
    .then((d) => { if (!cancelled) setCourse(d); });
  return () => { cancelled = true; };
}, [id]);
```

List every value the effect uses in the dependency array. Libraries like TanStack Query handle caching and retries for you.

### Try it
Fetch a user profile and show loading, error and success states."""),
                ("Custom hooks and context", 20, """\
**Custom hooks** reuse stateful logic:

```tsx
function useToggle(initial = false) {
  const [on, setOn] = useState(initial);
  return [on, () => setOn((v) => !v)] as const;
}
```

**Context** shares values (theme, signed-in user) without passing props through every level. Use it for app-wide data, not for everything.

### Try it
Create a `ThemeContext` with a light/dark toggle."""),
                ("Routing with React Router", 15, """\
```tsx
<Routes>
  <Route path="/" element={<Home />} />
  <Route path="/courses/:id" element={<CourseDetail />} />
  <Route path="*" element={<NotFound />} />
</Routes>
```

Read URL params with `useParams()` and navigate with `<Link>` or `useNavigate()`. Protect private pages with a wrapper that redirects signed-out users.

### Try it
Add a detail page that reads its ID from the URL."""),
            ]),
            ("Production-Ready React", [
                ("Forms and validation", 15, """\
Controlled inputs keep form values in state. For larger forms, React Hook Form with a schema validator (Zod) reduces boilerplate.

### Good form UX
- Validate on blur and on submit.
- Show errors next to the field.
- Disable the submit button while saving.

### Try it
Build a sign-up form that validates email format and password length."""),
                ("Testing components", 20, """\
Test behaviour the user sees, not implementation details.

```tsx
render(<Counter />);
await userEvent.click(screen.getByRole("button"));
expect(screen.getByText("Clicked 1 times")).toBeInTheDocument();
```

Use **Vitest** or Jest with **React Testing Library**. Mock network calls at the boundary.

### Try it
Write a test that types into your search box and checks the filtered results."""),
                ("Performance and deployment", 15, """\
### Performance
- Measure first with React DevTools Profiler.
- Split large routes with `lazy()` and `Suspense`.
- Use `useMemo`/`memo` only for proven hot spots.
- Optimise images and avoid huge bundles.

### Deployment
`npm run build` produces static files you can host on any CDN. Set API URLs through environment variables.

### Try it
Lazy-load one heavy page and compare bundle sizes before and after."""),
            ]),
        ],
    },
]

COURSES = [
    {
        "title": "Data Science & Machine Learning",
        "category": "Machine Learning",
        "tutor": ("Arthur", "Taylor"),
        "price": "135000", "original_price": "150000", "level": "intermediate",
        "image": "data-science.jpg",
        "class_hours": 54, "duration_weeks": 14,
        "description": "Go from raw data to working predictive models with Python, pandas and scikit-learn, "
                       "including data cleaning, visualisation, model evaluation and deployment.",
        "modules": [
            ("Working with Data", [
                ("The data science workflow", 15, """\
Most projects follow the same loop:
1. **Define** the question and how success is measured.
2. **Collect** and **clean** the data.
3. **Explore** it with statistics and charts.
4. **Model** and **evaluate**.
5. **Communicate** results and deploy.

Cleaning and exploration usually take most of the time.

### Try it
Pick a question you'd like data to answer and write down what data you'd need."""),
                ("Data wrangling with pandas", 25, """\
```python
import pandas as pd

df = pd.read_csv("sales.csv", parse_dates=["date"])
df = df.dropna(subset=["amount"])
df["month"] = df["date"].dt.to_period("M")
monthly = df.groupby("month")["amount"].sum()
```

### Common cleaning tasks
Handle missing values, fix types, remove duplicates, standardise categories and check for outliers.

### Try it
Load a CSV dataset and report its shape, missing values and column types."""),
                ("Exploratory analysis and visualisation", 20, """\
Charts reveal patterns that tables hide.

```python
import matplotlib.pyplot as plt
df["amount"].hist(bins=30)
df.plot.scatter(x="ad_spend", y="revenue")
plt.show()
```

### Choose the right chart
- Distribution → histogram / box plot
- Relationship → scatter plot
- Trend over time → line chart
- Comparison → bar chart

### Try it
Create three charts that each answer a different question about your dataset."""),
            ]),
            ("Machine Learning Models", [
                ("Supervised learning: regression", 25, """\
Regression predicts a number (price, demand, temperature).

```python
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression().fit(X_train, y_train)
print(model.score(X_test, y_test))  # R²
```

Always evaluate on data the model hasn't seen.

### Try it
Predict house prices from size and number of rooms."""),
                ("Supervised learning: classification", 25, """\
Classification predicts a category (spam / not spam).

Popular models: **logistic regression**, **decision trees**, **random forests**, **gradient boosting**.

### Metrics
- **Accuracy** can mislead with imbalanced classes.
- **Precision**: of predicted positives, how many were right?
- **Recall**: of real positives, how many did we find?
- **F1** balances the two.

### Try it
Train a random forest to predict customer churn and print a classification report."""),
                ("Unsupervised learning: clustering", 20, """\
Without labels, clustering finds natural groups.

```python
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=4, n_init="auto").fit(X_scaled)
df["segment"] = kmeans.labels_
```

Scale features first. Choose `k` with the elbow method or silhouette score. Common uses: customer segmentation and anomaly detection.

### Try it
Segment customers by spend and visit frequency and describe each group."""),
            ]),
            ("From Model to Production", [
                ("Feature engineering and pipelines", 20, """\
Better features often beat fancier models.

- Encode categories (one-hot), scale numbers, extract date parts.
- Wrap preprocessing and model in a scikit-learn **Pipeline** so the same steps run in training and prediction.

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
pipe = make_pipeline(StandardScaler(), LogisticRegression())
```

### Try it
Turn your churn model into a pipeline."""),
                ("Model evaluation and avoiding overfitting", 20, """\
**Overfitting** means a model memorises training data and fails on new data.

### Defences
- **Cross-validation** (`cross_val_score`) for reliable estimates.
- Regularisation and simpler models.
- More (and more varied) data.
- Tune hyperparameters with `GridSearchCV`, never on the test set.

### Try it
Compare training and validation scores for a deep vs shallow decision tree."""),
                ("Deploying a model as an API", 20, """\
Save the trained pipeline with `joblib.dump(pipe, "model.joblib")`, then serve it:

```python
from fastapi import FastAPI
import joblib
app = FastAPI()
model = joblib.load("model.joblib")

@app.post("/predict")
def predict(features: dict):
    return {"prediction": model.predict([list(features.values())]).tolist()}
```

Monitor predictions over time; data drift degrades models.

### Try it
Expose your churn model through a `/predict` endpoint."""),
            ]),
        ],
    },
    {
        "title": "Artificial Intelligence Foundations",
        "category": "Machine Learning",
        "tutor": ("Priya", "Nair"),
        "price": "105000", "original_price": "210000", "level": "beginner",
        "image": "ai-foundations.jpg",
        "class_hours": 30, "duration_weeks": 8,
        "description": "Understand how modern AI works, from neural networks to large language models, and learn "
                       "to use, prompt and evaluate AI tools responsibly.",
        "modules": [
            ("What AI Is", [
                ("AI, machine learning and deep learning", 15, """\
- **Artificial intelligence**: systems that perform tasks needing human-like intelligence.
- **Machine learning**: a subset of AI where systems learn patterns from data.
- **Deep learning**: ML using many-layered neural networks.

Today's AI is **narrow**: excellent at specific tasks, without general understanding.

### Try it
List five AI features you used this week (e.g. recommendations, autocorrect)."""),
                ("A short history of AI", 10, """\
- **1950s**: Turing's test; the term "AI" is coined at Dartmouth (1956).
- **1970s–80s**: expert systems, then "AI winters" when promises outran results.
- **2012**: deep learning breakthrough in image recognition.
- **2017**: the **Transformer** architecture.
- **2020s**: large language models and generative AI reach millions of users.

### Try it
Pick one milestone and explain why it mattered in two sentences."""),
                ("How machines learn from data", 15, """\
A model makes a prediction, measures its **error** with a loss function, and adjusts its parameters to reduce that error. Repeating this over many examples is **training**.

### Three learning styles
- **Supervised**: learn from labelled examples.
- **Unsupervised**: find structure in unlabelled data.
- **Reinforcement**: learn by trial, error and reward.

### Try it
Classify five everyday AI systems into these three styles."""),
            ]),
            ("Neural Networks and Language Models", [
                ("Neural networks explained", 20, """\
A neural network is layers of simple units ("neurons"). Each computes a weighted sum of its inputs and applies an activation function.

- **Input layer** receives data (pixels, words).
- **Hidden layers** learn increasingly abstract features.
- **Output layer** gives the prediction.

**Backpropagation** works out how each weight contributed to the error so **gradient descent** can adjust it.

### Try it
Experiment with the TensorFlow Playground and watch a network learn a spiral."""),
                ("Computer vision basics", 15, """\
**Convolutional neural networks (CNNs)** scan images with small filters that detect edges, textures and then whole objects.

### Applications
Image classification, object detection, medical imaging, OCR, quality inspection.

### Limits
Models can fail on images unlike their training data and can inherit dataset bias.

### Try it
Use a free image-recognition demo and find an image it gets wrong. Why might it fail?"""),
                ("How large language models work", 20, """\
LLMs are Transformer networks trained to predict the next **token** (word piece) on huge amounts of text. **Attention** lets the model weigh which earlier words matter for the next one.

After pre-training, models are fine-tuned with human feedback to follow instructions and be helpful and safe.

### Remember
LLMs generate plausible text; they can be confidently wrong ("hallucinate"). Verify important facts.

### Try it
Ask an AI assistant a question you know the answer to and check its accuracy."""),
            ]),
            ("Using AI Responsibly", [
                ("Prompting effectively", 15, """\
Clear prompts get better results.

### Techniques
- Give **context**: who you are and what you need it for.
- Be **specific** about format and length.
- Provide **examples** of good output.
- Ask it to **reason step by step** for complex problems.
- Iterate: refine the prompt based on the response.

### Try it
Rewrite "explain photosynthesis" into a prompt tailored for a 12-year-old, with a quiz at the end."""),
                ("Bias, fairness and ethics", 15, """\
AI learns from human data, including its biases.

### Key concerns
- **Bias**: unequal performance across groups.
- **Privacy**: training on or exposing personal data.
- **Transparency**: explaining automated decisions.
- **Accountability**: who is responsible when AI errs?

### Try it
Find a news story about AI bias and identify where in the pipeline the bias entered."""),
                ("AI in the workplace and your career", 10, """\
AI changes tasks more than it replaces whole jobs. People who combine domain expertise with AI skills become more productive.

### Practical steps
- Use AI for drafts, summaries and brainstorming; keep human review.
- Learn your organisation's rules on data and AI tools.
- Keep building skills AI can't easily replace: judgement, communication, creativity.

### Try it
Identify two tasks in your work or studies that AI could speed up."""),
            ]),
        ],
    },
    {
        "title": "Cloud Architecture Fundamentals",
        "category": "Architecture",
        "tutor": ("Harry", "Porter"),
        "price": "112500", "original_price": "225000", "level": "intermediate",
        "image": "cloud-architecture.jpg",
        "class_hours": 40, "duration_weeks": 10,
        "description": "Design secure, scalable and cost-effective systems in the cloud: core services, "
                       "networking, high availability, containers and infrastructure as code.",
        "modules": [
            ("Cloud Concepts", [
                ("What cloud computing is", 15, """\
Cloud computing rents computing resources on demand instead of buying hardware.

### Service models
- **IaaS**: virtual machines and networks (you manage the OS).
- **PaaS**: platforms that run your code (you manage the app).
- **SaaS**: finished software (you just use it).

### Benefits
Pay-as-you-go pricing, elastic scaling, global reach and managed services.

### Try it
Classify Gmail, AWS EC2 and Heroku into IaaS, PaaS or SaaS."""),
                ("Core services: compute, storage, databases", 20, """\
Every major provider (AWS, Azure, Google Cloud) offers the same building blocks:
- **Compute**: virtual machines, containers, serverless functions.
- **Storage**: object storage (S3), block disks, file shares.
- **Databases**: managed SQL, NoSQL, caches.

Choose managed services where you can; they handle patching, backups and failover.

### Try it
Map a simple blog's components to the cloud services you'd use."""),
                ("Regions, availability zones and pricing", 15, """\
- A **region** is a geographic area; pick one close to users and compliant with data laws.
- **Availability zones** are separate data centres within a region; spreading across them survives a data-centre outage.

### Controlling cost
Right-size instances, shut down idle resources, use reserved or spot pricing, and set budget alerts.

### Try it
Use a provider's pricing calculator to estimate the monthly cost of a small web app."""),
            ]),
            ("Designing Cloud Systems", [
                ("Cloud networking and security", 20, """\
- A **VPC** is your private network in the cloud, split into public and private **subnets**.
- **Security groups** and firewalls control traffic.
- **IAM** controls who can do what: grant the **least privilege** needed.

Keep databases in private subnets, encrypt data at rest and in transit, and never hard-code credentials.

### Try it
Sketch a VPC with a public load balancer and private app and database tiers."""),
                ("Scalability and high availability", 20, """\
- **Vertical scaling**: a bigger machine (has limits).
- **Horizontal scaling**: more machines behind a **load balancer**.
- **Auto-scaling** adds or removes instances based on load.

Design **stateless** app servers, use managed databases with replicas, and cache with a CDN.

### Try it
Design an architecture that survives the loss of one availability zone."""),
                ("Well-architected design principles", 15, """\
Cloud providers group best practice into pillars:
1. Operational excellence
2. Security
3. Reliability
4. Performance efficiency
5. Cost optimisation
6. Sustainability

Use them as a checklist when reviewing any design.

### Try it
Review your earlier architecture against each pillar and note one improvement."""),
            ]),
            ("Modern Cloud Practices", [
                ("Containers and serverless", 20, """\
- **Containers** (Docker) package an app with its dependencies; orchestrators like Kubernetes run them at scale.
- **Serverless** (AWS Lambda, Cloud Functions) runs code on demand with no servers to manage, billed per request.

Containers suit long-running services; serverless suits event-driven, spiky workloads.

### Try it
Containerise a small app with a Dockerfile and run it locally."""),
                ("Infrastructure as code", 20, """\
Define infrastructure in versioned files instead of clicking in a console.

```hcl
resource "aws_s3_bucket" "assets" {
  bucket = "my-app-assets"
}
```

Tools: **Terraform**, AWS CloudFormation, Pulumi. Benefits: repeatable environments, code review and easy rollback.

### Try it
Write Terraform for a storage bucket and run `terraform plan`."""),
                ("Monitoring, logging and disaster recovery", 15, """\
You can't fix what you can't see.

- **Metrics and alerts** for CPU, latency and errors.
- **Centralised logs** and **tracing** across services.
- **Backups** tested by actually restoring them.
- Define **RPO** (how much data you can lose) and **RTO** (how long you can be down).

### Try it
Write a disaster-recovery plan for your web app in five steps."""),
            ]),
        ],
    },
    {
        "title": "Computer Networking Fundamentals",
        "category": "Architecture",
        "tutor": ("Kwame", "Asante"),
        "price": "52500", "original_price": "105000", "level": "beginner",
        "image": "networking.jpg",
        "class_hours": 26, "duration_weeks": 6,
        "description": "Learn how data moves across networks and the internet: the OSI and TCP/IP models, "
                       "IP addressing, routing, switching, wireless and troubleshooting.",
        "modules": [
            ("How Networks Work", [
                ("Networks, devices and topologies", 15, """\
A network connects devices so they can share data.

### Devices
- **Switch**: connects devices within a local network (LAN).
- **Router**: connects different networks and forwards traffic between them.
- **Access point**: provides Wi-Fi.

### Types
LAN (home/office), WAN (across cities), and the internet (a network of networks).

### Try it
Draw your home network: every device, your router and your internet connection."""),
                ("The OSI and TCP/IP models", 20, """\
Models split networking into layers, each with one job.

**TCP/IP layers**
1. **Link**: Ethernet, Wi-Fi.
2. **Internet**: IP addressing and routing.
3. **Transport**: TCP (reliable) or UDP (fast).
4. **Application**: HTTP, DNS, email.

The **OSI model** has 7 layers and is the common language for troubleshooting ("it's a layer 2 problem").

### Try it
Place HTTP, IP, Ethernet and TCP in their layers."""),
                ("Common protocols: DNS, HTTP, DHCP", 15, """\
- **DHCP** gives your device an IP address when it joins a network.
- **DNS** translates names (example.com) into IP addresses.
- **HTTP/HTTPS** carries web traffic; HTTPS encrypts it with TLS.

### Try it
Run `nslookup example.com` and find the IP address it resolves to."""),
            ]),
            ("Addressing and Routing", [
                ("IPv4 addressing and subnetting", 25, """\
An IPv4 address has 32 bits, written as four numbers: `192.168.1.10`.

The **subnet mask** (or CIDR suffix) separates network and host parts:
- `192.168.1.0/24` → 256 addresses, 254 usable hosts.
- `/26` splits it into four subnets of 64 addresses.

Private ranges: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`.

### Try it
How many usable hosts does a `/27` network have?"""),
                ("IPv6 essentials", 15, """\
IPv4 addresses ran out; **IPv6** uses 128-bit addresses like `2001:db8::1`.

### Highlights
- Practically unlimited addresses, so no need for NAT.
- Built-in autoconfiguration (SLAAC).
- Shortened notation: leading zeros and one run of zeros (`::`) can be omitted.

### Try it
Check whether your device has an IPv6 address (`ipconfig` or `ip a`)."""),
                ("Routing and switching", 20, """\
- **Switches** forward frames using **MAC addresses** and can split a network into **VLANs**.
- **Routers** forward packets using **routing tables**; dynamic protocols (OSPF, BGP) share routes automatically.
- **NAT** lets many private devices share one public IP.

### Try it
Run `tracert` (Windows) or `traceroute` to a website and count the hops."""),
            ]),
            ("Practical Networking", [
                ("Wireless networking", 15, """\
Wi-Fi standards (Wi-Fi 5, 6, 7) differ in speed and capacity. 2.4 GHz reaches further; 5 and 6 GHz are faster but shorter-range.

### Securing Wi-Fi
- Use **WPA3** (or WPA2) with a strong passphrase.
- Change default router passwords and update firmware.
- Put guests and smart devices on a separate network.

### Try it
Check your router's security settings and Wi-Fi standard."""),
                ("Network security basics", 15, """\
- **Firewalls** allow or block traffic by rules.
- **VPNs** encrypt traffic over untrusted networks.
- **Segmentation** limits how far an attacker can move.
- Close unused ports and keep devices patched.

### Try it
List the open ports on your computer with `netstat -an` and identify two of them."""),
                ("Troubleshooting networks", 15, """\
Work through the layers methodically:
1. Is the cable/Wi-Fi connected? (physical)
2. Do you have an IP address? `ipconfig` / `ip a`
3. Can you reach the router? `ping 192.168.1.1`
4. Can you reach the internet by IP? `ping 1.1.1.1`
5. Does DNS work? `nslookup example.com`

### Try it
Write a one-page troubleshooting checklist for a friend's "the internet is down" call."""),
            ]),
        ],
    },
]

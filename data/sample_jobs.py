"""
Sample job postings dataset.
Each entry is a plain Python dict — no external dependencies required.
"""

SAMPLE_JOBS = [
    {
        "title": "Senior Data Scientist",
        "company": "TechCorp Analytics",
        "description": (
            "We are looking for a Senior Data Scientist to join our growing analytics team. "
            "You will build and deploy machine learning models, perform advanced statistical analysis, "
            "and collaborate with cross-functional teams to deliver data-driven insights. "
            "Experience with Python, scikit-learn, TensorFlow, and cloud platforms is essential."
        ),
        "required_skills": [
            "Python", "Machine Learning", "scikit-learn", "TensorFlow",
            "Statistics", "Pandas", "NumPy", "SQL", "Data Visualization",
        ],
        "nice_to_have_skills": ["PyTorch", "Spark", "AWS", "MLflow", "Docker"],
        "experience_required": 4,
        "salary_range": "$110,000 – $140,000",
        "location": "New York, NY",
        "job_type": "Full-time",
    },
    {
        "title": "Machine Learning Engineer",
        "company": "AI Innovations Inc.",
        "description": (
            "Join our ML platform team to design, build, and maintain production-grade ML systems. "
            "You will work on model training pipelines, serving infrastructure, and monitoring. "
            "Strong Python skills, MLOps knowledge, and experience with Docker/Kubernetes required."
        ),
        "required_skills": [
            "Python", "Machine Learning", "Deep Learning", "Docker",
            "Kubernetes", "TensorFlow", "PyTorch", "CI/CD", "AWS",
        ],
        "nice_to_have_skills": ["MLflow", "Airflow", "Spark", "Terraform", "Go"],
        "experience_required": 3,
        "salary_range": "$120,000 – $155,000",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
    },
    {
        "title": "Frontend Developer",
        "company": "WebStudio Creative",
        "description": (
            "We need a talented Frontend Developer to create engaging, responsive web applications. "
            "You will work closely with designers and backend engineers to deliver pixel-perfect UIs. "
            "Proficiency in React, TypeScript, and modern CSS frameworks is required."
        ),
        "required_skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS",
            "Git", "REST API",
        ],
        "nice_to_have_skills": ["Next.js", "GraphQL", "Tailwind CSS", "Jest", "Figma"],
        "experience_required": 2,
        "salary_range": "$80,000 – $110,000",
        "location": "Austin, TX",
        "job_type": "Full-time",
    },
    {
        "title": "Backend Software Engineer",
        "company": "CloudBase Solutions",
        "description": (
            "We are hiring a Backend Software Engineer to design scalable microservices and APIs. "
            "You will work with Python or Java, relational and NoSQL databases, and cloud infrastructure. "
            "Strong understanding of system design and RESTful principles required."
        ),
        "required_skills": [
            "Python", "Java", "REST API", "PostgreSQL", "Docker",
            "AWS", "Git", "SQL",
        ],
        "nice_to_have_skills": ["Kubernetes", "Redis", "Kafka", "Spring Boot", "Terraform"],
        "experience_required": 3,
        "salary_range": "$95,000 – $130,000",
        "location": "Seattle, WA",
        "job_type": "Full-time",
    },
    {
        "title": "Full Stack Developer",
        "company": "Startup Ventures",
        "description": (
            "As a Full Stack Developer you will own features end-to-end, from database schema design "
            "to React components. We work in an agile environment with frequent releases. "
            "Experience with Node.js, React, and PostgreSQL is a must."
        ),
        "required_skills": [
            "React", "Node.js", "JavaScript", "PostgreSQL", "HTML", "CSS",
            "Git", "REST API", "Agile",
        ],
        "nice_to_have_skills": ["TypeScript", "Docker", "Redis", "GraphQL", "AWS"],
        "experience_required": 2,
        "salary_range": "$85,000 – $115,000",
        "location": "Remote",
        "job_type": "Full-time",
    },
    {
        "title": "DevOps Engineer",
        "company": "InfraGlobal",
        "description": (
            "We are looking for a DevOps Engineer to manage our cloud infrastructure and CI/CD pipelines. "
            "You will automate deployments, monitor systems, and ensure high availability. "
            "Expertise with AWS, Kubernetes, Terraform, and Jenkins is required."
        ),
        "required_skills": [
            "AWS", "Docker", "Kubernetes", "Terraform", "Jenkins",
            "CI/CD", "Linux", "Git", "Python",
        ],
        "nice_to_have_skills": ["Ansible", "Helm", "Prometheus", "Grafana", "Azure"],
        "experience_required": 3,
        "salary_range": "$100,000 – $135,000",
        "location": "Chicago, IL",
        "job_type": "Full-time",
    },
    {
        "title": "Data Analyst",
        "company": "RetailMetrics Co.",
        "description": (
            "Join our data team to analyse sales and customer data, build dashboards, and present insights "
            "to stakeholders. Proficiency in SQL, Excel, and data visualisation tools is essential. "
            "Experience with Python or R is a plus."
        ),
        "required_skills": [
            "SQL", "Excel", "Data Visualization", "Statistics", "Tableau",
        ],
        "nice_to_have_skills": ["Python", "Power BI", "R", "Pandas", "ETL"],
        "experience_required": 1,
        "salary_range": "$60,000 – $85,000",
        "location": "Dallas, TX",
        "job_type": "Full-time",
    },
    {
        "title": "Python Developer",
        "company": "FinTech Forward",
        "description": (
            "We are building financial data pipelines and APIs and need an experienced Python Developer. "
            "You will write clean, tested Python code, design REST APIs with FastAPI or Django, "
            "and work with PostgreSQL and Redis."
        ),
        "required_skills": [
            "Python", "FastAPI", "PostgreSQL", "REST API", "Git",
            "SQL", "Docker",
        ],
        "nice_to_have_skills": ["Redis", "Celery", "AWS", "pytest", "Pandas"],
        "experience_required": 2,
        "salary_range": "$90,000 – $120,000",
        "location": "Boston, MA",
        "job_type": "Full-time",
    },
    {
        "title": "AI Research Scientist",
        "company": "DeepMind Labs",
        "description": (
            "We are seeking an AI Research Scientist to advance the state of the art in NLP and "
            "computer vision. You will design experiments, publish research, and collaborate with "
            "engineering teams to bring models to production."
        ),
        "required_skills": [
            "Python", "PyTorch", "Deep Learning", "NLP", "Machine Learning",
            "TensorFlow", "Statistics", "Research",
        ],
        "nice_to_have_skills": ["BERT", "Computer Vision", "CUDA", "C++", "Generative AI"],
        "experience_required": 4,
        "salary_range": "$140,000 – $180,000",
        "location": "Palo Alto, CA",
        "job_type": "Full-time",
    },
    {
        "title": "Cloud Solutions Architect",
        "company": "Enterprise Cloud Co.",
        "description": (
            "Design and implement cloud-native solutions on AWS and Azure. "
            "Work with enterprise clients to migrate workloads, architect multi-tier applications, "
            "and define infrastructure-as-code strategies."
        ),
        "required_skills": [
            "AWS", "Azure", "Terraform", "Docker", "Kubernetes",
            "Python", "CI/CD", "Linux",
        ],
        "nice_to_have_skills": ["GCP", "Ansible", "Helm", "Prometheus", "Grafana"],
        "experience_required": 5,
        "salary_range": "$130,000 – $170,000",
        "location": "Washington, D.C.",
        "job_type": "Full-time",
    },
    {
        "title": "NLP Engineer",
        "company": "Language AI Corp",
        "description": (
            "Build and improve natural language processing models for text classification, "
            "entity extraction, and conversational AI. You will work with large language models, "
            "fine-tune transformers, and deploy them to production."
        ),
        "required_skills": [
            "Python", "NLP", "PyTorch", "Hugging Face", "Deep Learning",
            "BERT", "Machine Learning",
        ],
        "nice_to_have_skills": ["TensorFlow", "FastAPI", "Docker", "AWS", "Generative AI"],
        "experience_required": 3,
        "salary_range": "$115,000 – $150,000",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
    },
    {
        "title": "iOS Mobile Developer",
        "company": "AppVenture Studio",
        "description": (
            "Develop and maintain consumer-facing iOS applications with a focus on performance "
            "and smooth UX. Work alongside designers and backend engineers. "
            "Proficiency in Swift and Xcode required."
        ),
        "required_skills": [
            "iOS", "Swift", "Xcode", "REST API", "Git",
        ],
        "nice_to_have_skills": ["Kotlin", "React Native", "Firebase", "CI/CD", "Agile"],
        "experience_required": 2,
        "salary_range": "$95,000 – $125,000",
        "location": "Los Angeles, CA",
        "job_type": "Full-time",
    },
    {
        "title": "Android Developer",
        "company": "MobileFirst Technologies",
        "description": (
            "Design and build advanced Android applications. "
            "You will be responsible for the development and maintenance of Android applications "
            "and their integration with back-end services."
        ),
        "required_skills": [
            "Android", "Kotlin", "Java", "REST API", "Git",
        ],
        "nice_to_have_skills": ["Firebase", "React Native", "Flutter", "CI/CD", "Docker"],
        "experience_required": 2,
        "salary_range": "$90,000 – $120,000",
        "location": "Denver, CO",
        "job_type": "Full-time",
    },
    {
        "title": "Cybersecurity Analyst",
        "company": "SecureNet Systems",
        "description": (
            "Monitor, detect, and respond to security incidents. Conduct vulnerability assessments, "
            "penetration testing, and security audits. Ensure compliance with security policies and standards."
        ),
        "required_skills": [
            "Cybersecurity", "Penetration Testing", "Linux", "Python",
            "OWASP", "SSL/TLS",
        ],
        "nice_to_have_skills": ["AWS", "Docker", "Cryptography", "Ansible", "Splunk"],
        "experience_required": 3,
        "salary_range": "$95,000 – $130,000",
        "location": "Remote",
        "job_type": "Full-time",
    },
    {
        "title": "Database Administrator",
        "company": "DataVault Corp",
        "description": (
            "Manage, optimise, and maintain our PostgreSQL and MySQL databases. "
            "Handle backups, performance tuning, query optimisation, and replication. "
            "Collaborate with developers on schema design."
        ),
        "required_skills": [
            "PostgreSQL", "MySQL", "SQL", "Linux", "Backup & Recovery",
        ],
        "nice_to_have_skills": ["MongoDB", "Redis", "AWS", "Python", "Elasticsearch"],
        "experience_required": 3,
        "salary_range": "$85,000 – $115,000",
        "location": "Atlanta, GA",
        "job_type": "Full-time",
    },
    {
        "title": "React Native Developer",
        "company": "CrossPlatform Labs",
        "description": (
            "Build cross-platform mobile applications using React Native. "
            "Work with REST APIs, manage state with Redux or Context API, "
            "and ensure performance on both iOS and Android."
        ),
        "required_skills": [
            "React Native", "JavaScript", "React", "REST API", "Git",
        ],
        "nice_to_have_skills": ["TypeScript", "iOS", "Android", "Firebase", "Jest"],
        "experience_required": 2,
        "salary_range": "$88,000 – $118,000",
        "location": "Remote",
        "job_type": "Full-time",
    },
    {
        "title": "Data Engineer",
        "company": "StreamData Inc.",
        "description": (
            "Design, build, and maintain scalable data pipelines and infrastructure. "
            "Work with Spark, Airflow, and cloud data warehouses to enable analytics at scale. "
            "Strong SQL and Python skills are a must."
        ),
        "required_skills": [
            "Python", "SQL", "Apache Spark", "Airflow", "ETL",
            "AWS", "PostgreSQL",
        ],
        "nice_to_have_skills": ["Kafka", "dbt", "BigQuery", "Snowflake", "Hadoop", "Docker"],
        "experience_required": 3,
        "salary_range": "$105,000 – $140,000",
        "location": "New York, NY",
        "job_type": "Full-time",
    },
    {
        "title": "Site Reliability Engineer",
        "company": "UptimeCloud",
        "description": (
            "Ensure the reliability, scalability, and performance of our distributed systems. "
            "You will automate toil, build monitoring dashboards, respond to incidents, "
            "and drive post-mortem processes."
        ),
        "required_skills": [
            "Linux", "Python", "Docker", "Kubernetes", "Prometheus",
            "Grafana", "AWS", "CI/CD",
        ],
        "nice_to_have_skills": ["Go", "Terraform", "Helm", "Ansible", "Elasticsearch"],
        "experience_required": 4,
        "salary_range": "$120,000 – $160,000",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
    },
    {
        "title": "Business Intelligence Developer",
        "company": "Insight Analytics",
        "description": (
            "Build BI dashboards and reports using Tableau and Power BI. "
            "Work with data warehouses, write complex SQL queries, and collaborate with "
            "stakeholders to understand reporting requirements."
        ),
        "required_skills": [
            "Tableau", "Power BI", "SQL", "Data Visualization", "Excel",
        ],
        "nice_to_have_skills": ["Python", "dbt", "Snowflake", "BigQuery", "ETL"],
        "experience_required": 2,
        "salary_range": "$75,000 – $105,000",
        "location": "Chicago, IL",
        "job_type": "Full-time",
    },
    {
        "title": "Flutter Developer",
        "company": "Nexus Mobile",
        "description": (
            "Develop high-quality cross-platform mobile apps with Flutter and Dart. "
            "Integrate with REST and GraphQL APIs, write clean and testable code, "
            "and collaborate with a remote-first team."
        ),
        "required_skills": [
            "Flutter", "iOS", "Android", "REST API", "Git",
        ],
        "nice_to_have_skills": ["Firebase", "GraphQL", "CI/CD", "JavaScript", "React Native"],
        "experience_required": 1,
        "salary_range": "$80,000 – $110,000",
        "location": "Remote",
        "job_type": "Full-time",
    },
    {
        "title": "Java Backend Developer",
        "company": "Enterprise Systems Ltd",
        "description": (
            "Develop and maintain Java-based microservices using Spring Boot. "
            "Work with SQL databases, message queues, and REST APIs in a large enterprise environment."
        ),
        "required_skills": [
            "Java", "Spring Boot", "SQL", "REST API", "Git",
            "MySQL", "Docker",
        ],
        "nice_to_have_skills": ["Kubernetes", "Redis", "Kafka", "AWS", "PostgreSQL"],
        "experience_required": 3,
        "salary_range": "$95,000 – $125,000",
        "location": "Austin, TX",
        "job_type": "Full-time",
    },
    {
        "title": "Computer Vision Engineer",
        "company": "VisionAI Systems",
        "description": (
            "Build real-time computer vision systems for object detection, tracking, and classification. "
            "Work with deep learning models, optimise for embedded hardware, and deploy to cloud."
        ),
        "required_skills": [
            "Python", "Computer Vision", "OpenCV", "PyTorch", "Deep Learning",
            "Machine Learning",
        ],
        "nice_to_have_skills": ["TensorFlow", "CUDA", "C++", "Docker", "AWS", "Kubernetes"],
        "experience_required": 3,
        "salary_range": "$115,000 – $150,000",
        "location": "Boston, MA",
        "job_type": "Full-time",
    },
    {
        "title": "Scrum Master / Agile Coach",
        "company": "AgileWorks Consulting",
        "description": (
            "Facilitate Scrum ceremonies, remove impediments, and coach teams on Agile best practices. "
            "Work across multiple squads to improve delivery velocity and quality."
        ),
        "required_skills": [
            "Scrum", "Agile", "Project Management", "JIRA", "Communication",
            "Leadership",
        ],
        "nice_to_have_skills": ["Confluence", "Kanban", "SAFe", "Coaching", "Problem Solving"],
        "experience_required": 3,
        "salary_range": "$90,000 – $120,000",
        "location": "Remote",
        "job_type": "Full-time",
    },
    {
        "title": "Generative AI Engineer",
        "company": "FutureAI Labs",
        "description": (
            "Work on cutting-edge generative AI products leveraging LLMs and diffusion models. "
            "Fine-tune large language models, build RAG pipelines, and create production AI APIs."
        ),
        "required_skills": [
            "Python", "Generative AI", "Hugging Face", "PyTorch", "NLP",
            "REST API", "Docker",
        ],
        "nice_to_have_skills": ["BERT", "AWS", "FastAPI", "Machine Learning", "Deep Learning"],
        "experience_required": 2,
        "salary_range": "$130,000 – $175,000",
        "location": "San Francisco, CA",
        "job_type": "Full-time",
    },
]

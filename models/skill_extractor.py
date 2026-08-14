import re
from typing import Dict, List, Set

# ─── Master skills dictionary ──────────────────────────────────────────────────
# Keys are canonical display names; values are all recognised aliases (lower-case).

SKILLS_DB: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": ["python"],
        "Java": ["java"],
        "JavaScript": ["javascript", "js"],
        "TypeScript": ["typescript", "ts"],
        "C++": ["c++", "cpp", "c plus plus"],
        "C#": ["c#", "csharp", "c sharp"],
        "C": ["c language", " c "],
        "R": [" r ", "r language", "r programming"],
        "Go": ["golang", " go "],
        "Swift": ["swift"],
        "Kotlin": ["kotlin"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "Scala": ["scala"],
        "Rust": ["rust"],
        "MATLAB": ["matlab"],
        "Perl": ["perl"],
        "Shell/Bash": ["bash", "shell script", "shell scripting", "zsh", "powershell"],
        "SQL": ["sql", "t-sql", "pl/sql", "plsql"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
    },
    "Web Frameworks & Libraries": {
        "React": ["react", "react.js", "reactjs"],
        "Angular": ["angular", "angularjs", "angular.js"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Node.js": ["node", "node.js", "nodejs"],
        "Django": ["django"],
        "Flask": ["flask"],
        "FastAPI": ["fastapi"],
        "Spring Boot": ["spring boot", "spring framework", "spring"],
        "Laravel": ["laravel"],
        "Express.js": ["express", "express.js", "expressjs"],
        "Next.js": ["next.js", "nextjs"],
        "Nuxt.js": ["nuxt", "nuxt.js"],
        "Svelte": ["svelte"],
        "jQuery": ["jquery"],
        "Bootstrap": ["bootstrap"],
        "Tailwind CSS": ["tailwind", "tailwind css"],
        "GraphQL": ["graphql"],
        "REST API": ["rest api", "restful", "rest"],
        "gRPC": ["grpc"],
    },
    "Machine Learning & AI": {
        "TensorFlow": ["tensorflow", "tf"],
        "PyTorch": ["pytorch"],
        "Keras": ["keras"],
        "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "OpenCV": ["opencv", "cv2"],
        "NLP": ["nlp", "natural language processing"],
        "Computer Vision": ["computer vision", "image recognition", "object detection"],
        "Deep Learning": ["deep learning", "neural network", "neural networks"],
        "Machine Learning": ["machine learning", "ml"],
        "Reinforcement Learning": ["reinforcement learning", "rl"],
        "Generative AI": ["generative ai", "genai", "llm", "large language model"],
        "Hugging Face": ["hugging face", "transformers"],
        "XGBoost": ["xgboost", "xgb"],
        "LightGBM": ["lightgbm", "lgbm"],
        "BERT": ["bert", "roberta", "gpt"],
        "Time Series": ["time series", "forecasting"],
        "MLflow": ["mlflow"],
        "Weights & Biases": ["wandb", "weights and biases", "weights & biases"],
    },
    "Databases": {
        "MySQL": ["mysql"],
        "PostgreSQL": ["postgresql", "postgres"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "SQLite": ["sqlite"],
        "Oracle": ["oracle", "oracle db"],
        "Cassandra": ["cassandra", "apache cassandra"],
        "DynamoDB": ["dynamodb", "amazon dynamodb"],
        "Firebase": ["firebase", "firestore"],
        "Elasticsearch": ["elasticsearch", "elastic search"],
        "Neo4j": ["neo4j"],
        "MS SQL Server": ["sql server", "mssql", "ms sql"],
        "BigQuery": ["bigquery", "google bigquery"],
        "Snowflake": ["snowflake"],
    },
    "Cloud & DevOps": {
        "AWS": ["aws", "amazon web services"],
        "Azure": ["azure", "microsoft azure"],
        "GCP": ["gcp", "google cloud", "google cloud platform"],
        "Docker": ["docker", "containerization", "containers"],
        "Kubernetes": ["kubernetes", "k8s"],
        "Jenkins": ["jenkins"],
        "CI/CD": ["ci/cd", "continuous integration", "continuous deployment", "cicd"],
        "Terraform": ["terraform", "infrastructure as code", "iac"],
        "Ansible": ["ansible"],
        "GitLab CI": ["gitlab ci", "gitlab-ci"],
        "GitHub Actions": ["github actions"],
        "Nginx": ["nginx"],
        "Linux": ["linux", "unix"],
        "Git": ["git", "github", "gitlab", "version control"],
        "Helm": ["helm"],
        "Prometheus": ["prometheus"],
        "Grafana": ["grafana"],
    },
    "Data Science & Analytics": {
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "Matplotlib": ["matplotlib"],
        "Seaborn": ["seaborn"],
        "Tableau": ["tableau"],
        "Power BI": ["power bi", "powerbi"],
        "Excel": ["excel", "ms excel", "microsoft excel"],
        "Apache Spark": ["spark", "apache spark", "pyspark"],
        "Hadoop": ["hadoop", "apache hadoop", "hdfs"],
        "Airflow": ["airflow", "apache airflow"],
        "dbt": ["dbt", "data build tool"],
        "Looker": ["looker"],
        "SAS": ["sas"],
        "SPSS": ["spss"],
        "Statistics": ["statistics", "statistical analysis", "statistical modeling"],
        "Data Visualization": ["data visualization", "data viz"],
        "ETL": ["etl", "data pipeline", "data pipelines"],
    },
    "Soft Skills": {
        "Leadership": ["leadership", "team lead", "leading teams"],
        "Communication": ["communication", "verbal communication", "written communication"],
        "Teamwork": ["teamwork", "team player", "collaboration", "collaborative"],
        "Problem Solving": ["problem solving", "problem-solving", "analytical thinking"],
        "Project Management": ["project management", "pmp", "program management"],
        "Agile": ["agile", "agile methodology"],
        "Scrum": ["scrum", "scrum master"],
        "Time Management": ["time management"],
        "Mentoring": ["mentoring", "mentorship", "coaching"],
        "Critical Thinking": ["critical thinking"],
        "Attention to Detail": ["attention to detail"],
        "Adaptability": ["adaptability", "flexible"],
        "JIRA": ["jira", "confluence", "atlassian"],
        "Presentation": ["presentation skills", "presenting"],
    },
    "Security": {
        "Cybersecurity": ["cybersecurity", "information security", "infosec"],
        "Penetration Testing": ["penetration testing", "pen testing", "pentesting"],
        "OWASP": ["owasp"],
        "Cryptography": ["cryptography", "encryption"],
        "OAuth": ["oauth", "oauth2", "openid connect", "oidc"],
        "SSL/TLS": ["ssl", "tls", "https"],
    },
    "Mobile Development": {
        "iOS": ["ios", "xcode"],
        "Android": ["android", "android studio"],
        "React Native": ["react native"],
        "Flutter": ["flutter", "dart"],
        "Xamarin": ["xamarin"],
    },
    "Testing": {
        "Unit Testing": ["unit testing", "unit test"],
        "pytest": ["pytest"],
        "Jest": ["jest"],
        "Selenium": ["selenium"],
        "Cypress": ["cypress"],
        "TDD": ["tdd", "test driven development", "test-driven development"],
        "BDD": ["bdd", "behavior driven development"],
        "JUnit": ["junit"],
        "Postman": ["postman"],
    },
}


# ─── Flat lookup built at import time ─────────────────────────────────────────
# alias_lower → (category, canonical_name)
_ALIAS_MAP: Dict[str, tuple] = {}

for _category, _skills in SKILLS_DB.items():
    for _canonical, _aliases in _skills.items():
        for _alias in _aliases:
            _ALIAS_MAP[_alias.lower()] = (_category, _canonical)


def extract_skills(text: str) -> Dict[str, List[str]]:
    """
    Scan *text* for known skills using substring / word-boundary matching.

    Returns a dict  { category: [canonical_skill, ...] }
    """
    if not text:
        return {}

    text_lower = " " + text.lower() + " "
    # Normalise punctuation so 'c++' etc. still match
    text_normalised = re.sub(r"[^\w\s#+./]", " ", text_lower)

    found: Dict[str, Set[str]] = {}

    for alias, (category, canonical) in _ALIAS_MAP.items():
        # Use word-boundary aware check
        pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
        if re.search(pattern, text_normalised):
            found.setdefault(category, set()).add(canonical)

    # Convert sets to sorted lists
    return {cat: sorted(skills) for cat, skills in found.items()}


def get_all_skills_flat(text: str) -> List[str]:
    """Return a flat list of all found skill canonical names."""
    categorized = extract_skills(text)
    flat: List[str] = []
    for skills in categorized.values():
        flat.extend(skills)
    return sorted(set(flat))


def get_skill_categories() -> List[str]:
    """Return the list of skill category names."""
    return list(SKILLS_DB.keys())


def skills_to_text(categorized: Dict[str, List[str]]) -> str:
    """Flatten a categorised skill dict into a single space-separated string."""
    flat: List[str] = []
    for skills in categorized.values():
        flat.extend(skills)
    return " ".join(flat)

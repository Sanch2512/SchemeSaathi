# Phase 0: Project overview and skeleton

## 1. What we built in this phase

SchemeSaathi addresses a common information gap: people may be eligible for hundreds of government welfare schemes but never find out that those schemes exist.
The intended user is an ordinary citizen who wants to describe a need by voice or text and receive a simple, relevant answer.
In this phase, we created only the project skeleton; there is no application logic yet.
The backend, frontend, datasets, vector index, evaluation work, and learning notes each have a clear place.
We also listed the future Python packages and provided a safe environment-variable template.
Generated data, secrets, audio uploads, and machine-specific files are protected from accidental Git commits.
This structure gives later phases a predictable foundation without building ahead.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/main.py` | Marks the future FastAPI entry point | Gives the web API one obvious starting file |
| `backend/app/config.py` | Marks the future settings loader | Keeps secrets and model choices out of feature code |
| `backend/app/routes/.gitkeep` | Preserves the empty routes folder | Reserves a place for API endpoints |
| `backend/app/services/.gitkeep` | Preserves the empty services folder | Reserves a place for reusable operations |
| `backend/scripts/.gitkeep` | Preserves the scripts folder | Separates one-off jobs from the running API |
| `backend/data/raw/.gitkeep` | Preserves the raw-data folder | Keeps untouched source data separate |
| `backend/data/processed/.gitkeep` | Preserves the processed-data folder | Holds cleaned data used for retrieval |
| `backend/index/.gitkeep` | Preserves the index folder | Holds generated FAISS files later |
| `backend/eval/.gitkeep` | Preserves the evaluation folder | Keeps quality checks and results together |
| `backend/requirements.txt` | Lists compatible dependency versions | Makes Python setup repeatable |
| `backend/.env.example` | Shows required settings with dummy values | Documents configuration without exposing secrets |
| `frontend/index.html` | Marks the future page structure | Gives the browser interface an entry point |
| `frontend/style.css` | Marks the future page styles | Keeps presentation separate from HTML |
| `frontend/script.js` | Marks future browser behaviour | Keeps interactions separate from markup |
| `.gitignore` | Excludes secrets and generated files | Prevents unsafe or unnecessary commits |
| `README.md` | Introduces the project and setup | Helps a new student start quickly |
| `docs/00-project-overview.md` | Explains Phase 0 | Records both project decisions and concepts |

## 3. The concept behind it

The main CS concept is **separation of concerns**. Imagine a college canteen: the counter takes an order, the kitchen prepares food, and the storeroom holds ingredients. Putting all three jobs on one table would create confusion. Similarly, the frontend accepts user input, the backend performs private and expensive work, and the data folders hold information.

`app/` is like the kitchen during opening hours: it must be ready whenever a request arrives. `scripts/` is like the weekly stock-counting job: it runs only when someone starts it. Separating them prevents a scraping or index-building job from accidentally running during a user request.

The later system will use **retrieval-augmented generation (RAG)**. RAG first retrieves trustworthy scheme information and then lets an LLM explain that information. It is like giving a student the correct textbook pages before asking them to answer, instead of asking them to rely only on memory.

```text
voice input
     |
     v
  Whisper
     |
     v
    text
     |
     v
 embedding
     |
     v
FAISS search
     |
     v
 top schemes
     |
     v
    LLM
     |
     v
grounded answer
```

## 4. Why this approach

We did not put every file in the project root. That would look simpler on day one, but scraping code, API code, generated data, and browser files would quickly become difficult to distinguish.

We also did not create separate Git repositories for the frontend and backend. Two repositories can help large independent teams, but they add setup and coordination work that a student full-stack project does not need yet.

## 5. Code walkthrough

There is deliberately no function to walk through in Phase 0 because the request is for structure only. The most important future code file is `backend/app/main.py`, and it currently has one line:

1. `# The FastAPI application and API startup code will be added here in a later phase.` — This comment makes the file's future responsibility clear while preventing Phase 0 from adding unrequested API logic.

The same placeholder approach is used for `config.py`, frontend files, and empty folders. A `.gitkeep` file has no special Git behaviour; it is simply a conventional file that allows Git to preserve a folder that would otherwise be empty.

## 6. How to run and test this phase

From the project root, create the Python environment and install the declared packages:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

Expected result: Python reports version 3.10 or newer, installation finishes without an error, and the prompt usually begins with `(.venv)`. Large AI packages may take several minutes to download. Phase 0 has no server output because `main.py` is intentionally a placeholder.

Check the important folders with:

```bash
find backend frontend docs -maxdepth 3 -print | sort
```

Expected result: the command lists the backend, frontend, data, index, evaluation, and documentation paths described in the README. If package installation reports no compatible distribution, install Python 3.10 or newer and recreate `.venv`. If downloading fails, check the internet connection and run the install command again.

## 7. Interview questions

**Why did you separate the frontend and backend?**  
I separated them because the browser interface and server have different responsibilities. The backend protects secrets and performs retrieval and model calls, while the frontend displays the interface and sends requests.

**Why is `scripts/` outside `app/`?**  
I use `app/` for code that serves live API requests. I use `scripts/` for manually started jobs such as scraping, cleaning, and rebuilding an index, so those jobs cannot accidentally slow down a user request.

**What is RAG?**  
I describe RAG as retrieving relevant trusted information first and then giving it to an LLM to write the answer. This reduces dependence on the model's memory and helps keep answers grounded in scheme data.

**Why do you have both raw and processed data?**  
I keep raw data unchanged so I can trace or repeat my cleaning decisions. Processed data contains the consistent fields that the search system will actually use.

**Why are `.env` and generated indexes ignored by Git?**  
I ignore `.env` because it contains secrets. I ignore generated indexes because they can be large and can be rebuilt from processed data, while the lightweight `.env.example` documents required settings safely.

## 8. Problems I hit and how I fixed them

(fill this in as you go)

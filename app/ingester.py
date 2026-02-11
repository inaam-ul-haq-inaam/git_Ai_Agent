import os
import shutil
from git import Repo
from github import Github
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

def ingest_github_repo(repo_url):
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    local_path = f"./data/repos/{repo_name}"
    token = os.getenv("GITHUB_TOKEN")
    
    # 1. Purana folder saaf karna
    if os.path.exists(local_path):
        shutil.rmtree(local_path, ignore_errors=True)
    os.makedirs(local_path, exist_ok=True)

    # 2. Private Repo URL banana
    authenticated_url = repo_url.replace("https://", f"https://{token}@")

    # 3. Manual Cloning (GitLoader ke baghair)
    print(f"Cloning Repo: {repo_url}...")
    try:
        # Yeh command default branch ko khud hi utha legi
        repo_obj = Repo.clone_from(authenticated_url, local_path)
        print(f"Successfully cloned branch: {repo_obj.active_branch.name}")
    except Exception as e:
        print(f"Clone failed: {e}")
        raise e

    # 4. Files ko Documents mein convert karna
    documents = []
    for root, dirs, files in os.walk(local_path):
        if '.git' in dirs:
            dirs.remove('.git') # Git folder ignore karein
        for file in files:
            try:
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    documents.append(Document(page_content=content, metadata={"source": file}))
            except:
                continue # Binary files ko skip karein

    # 5. GitHub API for Issues/Commits
    g = Github(token)
    parts = repo_url.rstrip("/").split("/")
    full_repo_path = f"{parts[-2]}/{parts[-1]}".replace(".git", "")
    repo_api = g.get_repo(full_repo_path)
    
    for issue in repo_api.get_issues(state='all'):
        documents.append(Document(page_content=f"ISSUE: {issue.title}\n{issue.body}", metadata={"source": "issue"}))
    
    for commit in repo_api.get_commits()[:5]:
        documents.append(Document(page_content=f"COMMIT: {commit.commit.message}", metadata={"source": "commit"}))
        
    print(f"Ingestion Successful! Total docs: {len(documents)}")
    return documents, repo_name
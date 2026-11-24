import requests

def fetch_prs(repo_full_name: str, token: str = None):
    # Fetch ALL PRs (Open and Closed)
    url = f"https://api.github.com/repos/{repo_full_name}/pulls?state=open&sort=created&direction=desc&per_page=5"
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"
    
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        return {"error": f"Failed to fetch PRs from {repo_full_name}. Make sure it is public."}
        
    prs = response.json()
    if len(prs) == 0:
        return {"error": f"Repository '{repo_full_name}' has ZERO Pull Requests in its history. You likely pushed code directly to main. Create a Pull Request on GitHub to analyze it!"}

    result = []
    for pr in prs:
        result.append({
            "id": str(pr["number"]),
            "title": pr["title"],
            "author": pr["user"]["login"],
            "status": pr["state"].upper(),
            "url": pr["html_url"],
            "diff_url": pr["diff_url"],
            "error_logs": "AI Code Review requested. Scanning diff...",
            "ai_review": None
        })
    return result

def get_pr_diff(repo_full_name: str, pr_id: str):
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_id}"
    headers = {"Accept": "application/vnd.github.v3.diff"}
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.text[:2000] # Limit tokens for local LLM
    return "Failed to fetch code diff."

import sys
import re

with open('src/App.jsx', 'r') as f:
    c = f.read()

# Let's use regex to replace the entire approveIncident function!
pattern = r"const approveIncident = async \(id\) => \{[\s\S]*?setApprovingId\(null\);\n  \}"

new_func = """const approveIncident = async (id) => {
    if (selectedIncident._isGithub && !githubToken) {
      alert("Please save your GitHub token first!");
      return;
    }
    setApprovingId(id);
    try {
      if (selectedIncident._isGithub) {
         const pr = selectedIncident._githubPr;
         let res;
         if (pr.number === 'SCAN') {
           res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/scan/fix?branch=${pr.branch}&file_path=${encodeURIComponent(pr.file_path)}`, {token: githubToken});
         } else {
           res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/prs/${pr.id}/fix`, {token: githubToken});
         }
         await axios.post(`http://localhost:8001/api/incidents/log_github_fix`, { id: pr.id, title: pr.title, fix_body: "Fixed by AutoHealOps AI on GitHub" });
         fetchData();
         setSelectedIncident({...selectedIncident, resolved: true});
         alert("Success! Fix pushed to GitHub and logged to Kubernetes History.");
      } else {
         await axios.post(`http://localhost:8001/api/incidents/${id}/approve`);
         fetchData();
         setSelectedIncident(null);
      }
    } catch(err) {
      alert(err.response?.data?.detail || "Error applying fix");
    }
    setApprovingId(null);
  }"""

c = re.sub(pattern, new_func, c)

with open('src/App.jsx', 'w') as f:
    f.write(c)

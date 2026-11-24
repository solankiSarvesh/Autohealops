import sys

with open('src/App.jsx', 'r') as f:
    c = f.read()

# Add states
states_hook = "const [githubPRs, setGithubPRs] = useState([])"
new_states = """  const [githubPRs, setGithubPRs] = useState([])
  const [repoBranches, setRepoBranches] = useState([])
  const [scanBranch, setScanBranch] = useState('')
  const [repoFiles, setRepoFiles] = useState([])
  const [scanFile, setScanFile] = useState('')
  const [isScanning, setIsScanning] = useState(false)

  const loadBranches = async () => {
    if (!repoInput) return alert('Enter a repo first');
    try {
      const res = await axios.get(`http://localhost:8001/api/github/repos/${repoInput}/branches?token=${githubToken || ''}`);
      if (res.data.length > 0) {
        setRepoBranches(res.data);
        setScanBranch(res.data[0]);
        loadFiles(res.data[0]);
      } else {
        alert('No branches found or permission denied');
      }
    } catch(err) {
      alert('Failed to load branches');
    }
  }

  const loadFiles = async (b) => {
    try {
      const res = await axios.get(`http://localhost:8001/api/github/repos/${repoInput}/tree/${b}?token=${githubToken || ''}`);
      setRepoFiles(res.data);
      if (res.data.length > 0) setScanFile(res.data[0]);
    } catch(err) {
      console.log(err);
    }
  }

  const handleScanFile = async () => {
    if (!scanFile) return;
    setIsScanning(true);
    try {
      const res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/scan_file?branch=${scanBranch}&file_path=${encodeURIComponent(scanFile)}`, {token: githubToken});
      if (res.data.error) {
        alert(res.data.message);
      } else {
        // Add the scanned fake PR to the top of the list!
        setGithubPRs([res.data, ...githubPRs]);
        alert("Scan complete! Vulnerabilities found. Check the list below.");
      }
    } catch(err) {
      alert("Failed to scan file");
    }
    setIsScanning(false);
  }
"""

if "const [scanBranch" not in c:
    c = c.replace(states_hook, new_states)

# Update the handleFixPR to know if it's a scan or regular PR
old_fix_logic = "const res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/prs/${selectedPR.id}/fix`, {token: githubToken})"
new_fix_logic = """
      let res;
      if (selectedPR.number === 'SCAN') {
        res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/scan/fix?branch=${selectedPR.branch}&file_path=${encodeURIComponent(selectedPR.file_path)}`, {token: githubToken});
      } else {
        res = await axios.post(`http://localhost:8001/api/github/repos/${repoInput}/prs/${selectedPR.id}/fix`, {token: githubToken});
      }
"""
if "selectedPR.number === 'SCAN'" not in c:
    c = c.replace(old_fix_logic, new_fix_logic)

# Update the UI
old_ui = """                <button onClick={fetchRealPRs} style={{...s.btnOutline, flex: 'none'}}>{isFetchingRepo ? 'Fetching...' : 'Fetch PRs'}</button>
              </div>
            </div>"""
new_ui = """                <button onClick={fetchRealPRs} style={{...s.btnOutline, flex: 'none'}}>{isFetchingRepo ? 'Fetching...' : 'Fetch PRs'}</button>
                <button onClick={loadBranches} style={{...s.btnOutline, flex: 'none', borderColor: '#e67e22', color: '#e67e22'}}>Load Scanner</button>
              </div>
            </div>

            {repoBranches.length > 0 && (
              <div style={{background: 'rgba(230, 126, 34, 0.1)', padding: '16px', borderRadius: '8px', marginBottom: '20px', border: '1px solid rgba(230, 126, 34, 0.2)'}}>
                <h3 style={{marginTop: 0, fontSize: '14px', color: '#e67e22'}}>AI File Scanner</h3>
                <div style={{display: 'flex', gap: '10px'}}>
                  <select style={{...s.input, width: '150px'}} value={scanBranch} onChange={e => {setScanBranch(e.target.value); loadFiles(e.target.value);}}>
                    {repoBranches.map(b => <option key={b} value={b}>{b}</option>)}
                  </select>
                  <select style={{...s.input, flex: 1}} value={scanFile} onChange={e => setScanFile(e.target.value)}>
                    {repoFiles.map(f => <option key={f} value={f}>{f}</option>)}
                  </select>
                  <button onClick={handleScanFile} style={{...s.btn, background: '#e67e22'}} disabled={isScanning}>
                    {isScanning ? 'Scanning...' : 'Scan File'}
                  </button>
                </div>
              </div>
            )}"""

if "AI File Scanner" not in c:
    c = c.replace(old_ui, new_ui)

with open('src/App.jsx', 'w') as f:
    f.write(c)

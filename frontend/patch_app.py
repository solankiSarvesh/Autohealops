import sys
with open('src/App.jsx', 'r') as f:
    c = f.read()

c = c.replace('alert("Error fetching PRs: " + res.data.message)', 'alert("Error fetching PRs: " + res.data.error)')

with open('src/App.jsx', 'w') as f:
    f.write(c)

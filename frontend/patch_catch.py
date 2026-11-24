import sys

with open('src/App.jsx', 'r') as f:
    c = f.read()

c = c.replace("} catch(err) {}", "} catch(err) { alert('Network Error: Could not connect to the backend API. Is the server running?'); }")

with open('src/App.jsx', 'w') as f:
    f.write(c)

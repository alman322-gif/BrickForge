BRICKFORGE – DEPLOYMENT PACKAGE

This package is prepared for Render. It does NOT create a public website by itself.
To publish it, the project must be placed in a Git repository and connected to a hosting account.

1. Upload all files in this folder to a GitHub repository.
2. In Render, choose New > Blueprint and connect that repository.
3. Render reads render.yaml and creates the web service.
4. Wait for deployment. Render will show the public https://...onrender.com address.

Notes:
- No local Python installation is needed for visitors. Python runs on the hosting server.
- Render's free web services sleep after 15 minutes without traffic and can take about a minute to wake.
- Do not enter payment details or upgrade plans for this test; the free tier is enough for a prototype.
- This is still a prototype. It does not yet provide robust account-based cloud saving or fully validated LEGO building instructions.

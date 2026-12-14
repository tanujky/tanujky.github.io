# Step-by-Step Maintenance & Update Guide

This guide is written specifically for **Dr. Tanuj Kumar Yadav** so you can update any text, add new research papers, replace your photo, enable direct contact form emails, or publish changes live to **https://tanujky.github.io/** in minutes.

---

## 1. How to Edit Text, Add Publications, or Re-Add Your Phone Number

All text on your website is controlled by one clean data file:
- **`data/resume-data.json`** (loaded automatically on your live website and local HTTP server)

> **Important Note for Offline Preview:** If you double-click `index.html` directly without running a local server, browsers restrict reading external `.json` files, so `js/app.js` uses its built-in `EMBEDDED_RESUME_DATA` fallback copy. When updating your live site, editing `data/resume-data.json` is enough for GitHub Pages—and if you also mirror the change in `EMBEDDED_RESUME_DATA` inside `js/app.js`, direct `file://` opens will match too.

### A. Edit Your Headline, About Text, or Location
Open **`data/resume-data.json`** in Notepad, VS Code, or any text editor:
1. Find `"profile"` (around lines 10–25):
   - Edit `"headline"` to change the italic tagline under your name.
   - Edit `"location"` or `"locationBadge"` to update your address.
   - Add your LinkedIn URL inside `"links"`:
     ```json
     "links": {
       "linkedin": "https://www.linkedin.com/in/your-handle/",
       "github": "https://github.com/tanujky",
       "pdfResume": "Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf"
     }
     ```
2. Find `"about"` (around lines 33–45) to edit `"paragraphs"` or `"highlights"`.

### B. Add a New Research Paper, Conference, or Workshop
1. Open **`data/resume-data.json`**:
   - Add peer-reviewed journal papers or applied projects under **`"researchAndProjects"`** (currently focused on your Doctoral Dissertation, Scopus paper, ABDC paper, and Quantitative Strategy).
   - Add conferences, workshops, or certifications under **`"certifications"`** (rendered in the **`CERTIFICATIONS & WORKSHOPS (3)`** section — the count `(3)` updates automatically from the array length).
2. Copy one existing `{ ... }` block, paste it at the top of the relevant array (remember the comma `,` between blocks!), and update its fields:
   ```json
   {
     "type": "RESEARCH PAPER • SCOPUS INDEXED",
     "year": "2027",
     "title": "Your New Paper Title",
     "venue": "Journal Name • Vol. X, Issue Y, 2027",
     "description": "Concise 1–2 sentence executive summary of methodology and findings.",
     "categories": ["academic", "finance"],
     "badge": "SCOPUS"
   }
   ```
   - Valid `"categories"` values for the Research filter buttons are `"academic"`, `"finance"`, and `"admin"`.

### C. Unhide / Re-Add Your Phone Number Anytime (Takes 5 Seconds)
Your phone number is currently hidden (`""`) for public privacy.
1. Open **`data/resume-data.json`** and locate line 20:
   ```json
   "phone": "",
   ```
2. Change `""` to your formatted phone number string:
   ```json
   "phone": "+91-XXXXXXXXXX",
   ```
3. Save the file. The website automatically displays it in the Hero badges and the Contact footer section! (To hide it again, simply set `"phone": ""`.)
4. If you also want your phone number on the downloadable PDF, replace `Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf` with your updated PDF file using the same filename.

### D. Update Your Featured LinkedIn Article Link
1. Open **`data/resume-data.json`** and locate `"featuredArticle"` (right under `"profile"`).
2. Paste your exact LinkedIn post URL into `"linkedinPostUrl": ""`:
   ```json
   "linkedinPostUrl": "https://www.linkedin.com/pulse/your-article-url/"
   ```
   Both the main resume page and `articles/systematic-credit-spreads-nifty-banknifty.html` will automatically display a **`LINKEDIN POST ↗`** button linking back to the original LinkedIn post.

---

## 2. How to Replace Your Profile Photo

Your portrait image is stored in the `assets/` folder:
- `assets/profile-photo.webp` (primary modern format)
- `assets/profile-photo.png` (fallback format)

To replace it:
1. Crop your new headshot cleanly to a **4:5 portrait aspect ratio** (for example, `360 × 450` px or `720 × 900` px).
2. Overwrite **`assets/profile-photo.png`** and **`assets/profile-photo.webp`** with your new photo (keeping the exact same filenames).
3. If you only have a `.jpg` or `.png`, you can also update `"photo"` and `"photoFallback"` inside `data/resume-data.json` (and `<source srcset="...">` / `<img src="...">` in `index.html`).

---

## 3. Exact Git Commands to Publish Updates Live

Whenever you finish making edits locally inside `C:\Users\tanni\Desktop\Resume Website`:

1. **Test locally first** (recommended):
   ```powershell
   python -m http.server 8000
   ```
   Open **http://localhost:8000** to verify your changes look clean. Press `Ctrl + C` in PowerShell to stop the server.

2. **Publish to GitHub Pages:**
   ```powershell
   git add .
   git commit -m "Update resume content"
   git push origin main
   ```

3. **Wait for GitHub Pages to Refresh:**
   - GitHub Pages usually builds and publishes your changes within **1 to 3 minutes**.
   - Visit **https://tanujky.github.io/** and press **`Ctrl + Shift + R`** (hard refresh) to bypass browser cache and see your live update immediately.

> **Privacy Reminder:** `.gitignore` is configured so `Tanuj Resume With Photo 2026.pdf` (your original PDF containing your phone number) and `scrolling screenshot resume.png` are **never** uploaded to GitHub when you run `git add .`. Keep `.gitignore` intact!

---

## 4. Credentials & Accounts Checklist

| Item | Location / URL | Notes |
| :--- | :--- | :--- |
| **Live Public Website** | https://tanujky.github.io/ | Hosted free on GitHub Pages |
| **GitHub Code Repository** | https://github.com/tanujky/tanujky.github.io | Public repository on account `tanujky` |
| **GitHub Pages Settings** | https://github.com/tanujky/tanujky.github.io/settings/pages | Manage build source (`main` / `/ (root)`) or custom domain |
| **Primary Contact Email** | `raotanujkumaryadav@gmail.com` | Displayed on site & used by `mailto:` fallback |

### A. Activate Direct Contact Form Submissions (No Backend Required)
Right now, clicking **SEND MESSAGE** opens the visitor's email client pre-addressed to `raotanujkumaryadav@gmail.com`. To make the form send emails silently in the background:

- **Option 1 — Web3Forms (Free, 250 submissions/month, no server needed):**
  1. Go to **https://web3forms.com/** and enter `raotanujkumaryadav@gmail.com` to receive a free Access Key in your inbox.
  2. Open **`data/resume-data.json`**, find `"web3formsAccessKey": ""` under `"contact"`, and paste your key:
     ```json
     "web3formsAccessKey": "YOUR-ACCESS-KEY-HERE"
     ```
  3. Commit and push (`git add .`, `git commit -m "Enable Web3Forms"`, `git push origin main`).

- **Option 2 — Formspree (Free tier):**
  1. Create a form at **https://formspree.io/** linked to `raotanujkumaryadav@gmail.com`.
  2. Paste your endpoint URL into `"formspreeEndpoint"` in `data/resume-data.json`:
     ```json
     "formspreeEndpoint": "https://formspree.io/f/yourFormId"
     ```

### B. Connect a Custom Domain Later (Optional, e.g., `drtanujyadav.in`)
1. Purchase your domain from any registrar (Cloudflare, Namecheap, GoDaddy, etc.).
2. In your registrar's DNS settings, create four `A` records pointing `@` to GitHub Pages IPs (`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`) and a `CNAME` record for `www` pointing to `tanujky.github.io`.
3. Open **https://github.com/tanujky/tanujky.github.io/settings/pages**, enter your domain under **Custom domain**, click **Save**, and enable **Enforce HTTPS**.

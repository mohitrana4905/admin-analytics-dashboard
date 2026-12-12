# PulseBoard — Admin Analytics Dashboard

A responsive admin dashboard I built to practise the pieces almost every
product needs: a sidebar layout, charts that actually respond to filters,
and a user table you can search, sort and edit.

There are two versions in this repo:

- **React app** (`src/`) — React + Tailwind CSS + Recharts. This is the main
  version. User edits, theme and settings are saved in `localStorage`.
- **Streamlit app** (`streamlit_app.py`) — the same dashboard in Python with
  Plotly charts, so it can be deployed free on Streamlit Community Cloud
  (which can't host a React build).

## Features

- Sidebar navigation with Overview, Analytics, User Management and Settings
  pages (off-canvas drawer with a hamburger menu on mobile)
- KPI cards for revenue, active users, orders and conversion rate, each
  compared against the previous period
- Interactive charts — area, bar, line and donut — with hover tooltips
- Date-range switcher (7D / 30D / 90D / 12M) that recalculates every KPI
  and chart, plus a metric picker on the Analytics page
- User management table with live search, role/status/plan filters, sorting,
  pagination, row selection with bulk activate/suspend/delete, add/edit
  forms with validation, delete confirmation, and CSV export
- Dark and light mode (remembered between visits, respects your system
  setting on first load)
- Notifications panel that surfaces pending approvals and suspended accounts
- Fully responsive — tables scroll sideways on small screens instead of
  breaking the layout

The numbers come from a seeded sample dataset (48 users, two years of daily
traffic), so the dashboard looks the same on every load and every figure on
screen is computed from that data rather than hard-coded.

## Run the React app

```bash
npm install
npm run dev
```

Then open the URL Vite prints (usually http://localhost:5173).
`npm run build` creates a production build in `dist/`.

## Run the Streamlit app

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy it

**Streamlit Community Cloud (free, easiest):**

1. Create a public GitHub repository named `admin-analytics-dashboard`.
2. Upload everything inside this folder to it (keep `streamlit_app.py` and
   `requirements.txt` at the top level) and commit.
3. Go to [share.streamlit.io](https://share.streamlit.io), sign in with
   GitHub, and click **Create app**.
4. Pick your repository, set the main file path to `streamlit_app.py`, and
   click **Deploy**. You get a public link in a minute or two.

**Vercel / Netlify (for the React version):** import the same GitHub repo,
keep the default Vite settings (build command `npm run build`, output
directory `dist`), and deploy.

## Project structure

```
src/
  App.jsx                  layout, sidebar, top bar, pages, theme
  data.js                  seeded dataset + KPI/aggregation helpers
  components/
    Charts.jsx             Recharts area/bar/line/donut components
    UsersTable.jsx         search, filters, sorting, CRUD, CSV export
streamlit_app.py           Streamlit + Plotly version of the dashboard
```

## Tech stack

React, Tailwind CSS, Recharts, Lucide icons, Vite — and Python, Streamlit,
Pandas and Plotly for the deployable version.

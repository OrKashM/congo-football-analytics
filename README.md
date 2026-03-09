# 🇨🇩 DR Congo National Team Analytics

## Squad Proposal – Playoff FIFA World Cup 2026

This project explores a data-driven approach to selecting the best possible squad for the DR Congo national football team.

The analysis combines player performance metrics, playing time, market value, and tactical compatibility to propose an optimized national team selection.

---

## Project Goals

- Build a database of professional football players of Congolese origin
- Scrape player information from football data sources
- Compute a performance index for each player
- Evaluate tactical systems based on player availability
- Identify the best possible squad and starting XI

---

## Data Sources

The data used in this project was collected from:

- Transfermarkt
- SofaScore

Information includes:

- player position
- club and league
- market value
- minutes played
- national team status
- age group

---

## Project Structure
congo-football-analytics
│
├── src
│ └── congo_football
│ analyzer_index.py
│ system_optimizer.py
| selection_optimizer.py
| feature_engineering.py
│ transfermarkt_scraper.py
│ export_selection.py
│
├── notebooks
│ congo_squad_analysis.ipynb
│
├── data
│ raw
│ processed
│
├── figures
│ starting_xi_visualizations
│
├── reports
│ leopards_selection.pdf
│
├── requirements.txt
└── README.md


---

## Key Features

### Player Performance Index

A custom performance index based on:

- player level
- age group
- playing time
- national team status
- market value ranking

---

### Tactical System Optimization

Different formations are evaluated:

- 4-3-3
- 4-2-3-1
- 3-5-2
- 5-3-2
- 4-4-2

Each system is scored according to player performance compatibility.

---

### Starting XI Visualization

Best lineups are visualized on a football pitch.

---

### Squad Report

A PDF report is automatically generated containing the selected players by position.

---

## Technologies Used

- Python
- Pandas
- BeautifulSoup
- Matplotlib
- mplsoccer
- ReportLab

---

## Author

**Olivier Kashala**

Football Data Analytics Project
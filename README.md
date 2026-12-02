# Data Dreamers Dashboard

This repository contains the interactive dashboard for the CS 133 Data Visualization semester project.

## Files

- `index.html`: published interactive dashboard
- `build_dashboard.py`: source script used to regenerate the dashboard
- `albums_clean.csv`: cleaned album-level data
- `album_genres.csv`: one row per album-genre assignment
- `cleaning_log.txt`: record of data-cleaning decisions

The dashboard includes filters for decade, genre, descriptor, artist, and minimum rating count. Those filters update every view together. It shows average rating by decade, genre presence and rating, album-level rating count versus average rating, and an album list. A missing rating count is labeled “No data.”

Regenerate the page with `python3 build_dashboard.py`. The script reads `albums_clean.csv` and `album_genres.csv` and does not need pandas.

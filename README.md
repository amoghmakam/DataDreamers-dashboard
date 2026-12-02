# Data Dreamers Dashboard

This repository contains the interactive dashboard for the CS 133 Data Visualization semester project.

## Open the dashboard

Open `index.html` in Chrome, Safari, or another modern browser. No software installation or separate data files are required to view the dashboard because the cleaned data is embedded in the HTML file.

## Publish with GitHub Pages

1. Create a new GitHub repository named `DataDreamers-dashboard`.
2. Upload every file in this folder to the repository's top level.
3. Confirm that `index.html` appears in the top level, not inside another folder.
4. Open the repository's **Settings** tab.
5. Select **Pages** in the left sidebar.
6. Under **Build and deployment**, choose **Deploy from a branch**.
7. Select the `main` branch and the `/ (root)` folder, then click **Save**.
8. Wait a few minutes and refresh the Pages screen.
9. Open the generated URL. It will look like:

   `https://YOUR-USERNAME.github.io/DataDreamers-dashboard/`

10. Test the link in a private/incognito window to confirm that it opens without signing in.

## Files

- `index.html`: published interactive dashboard
- `build_dashboard.py`: source script used to regenerate the dashboard
- `albums_clean.csv`: cleaned album-level data
- `album_genres.csv`: one row per album-genre assignment
- `cleaning_log.txt`: record of data-cleaning decisions

The dashboard includes filters for decade, genre, and minimum rating count. It shows average rating by decade, genre presence and rating, and album-level rating count versus average rating.

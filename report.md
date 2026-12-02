# Sound Check: The RYM Top 5,000 Albums

Team: Data Dreamers

| Part | Name | Work |
| --- | --- | --- |
| 1 | Richa | Data cleaning |
| 2 |  | First dashboard views |
| 3 |  | Filters, layout, missing data, color, and these report sections |
| 4 |  | Final PDF, screenshots, and Canvas submission |

## Description and source of the dataset

The dataset is the instructor’s modified file `rym_clean1.csv`, also called Rate Your Music: The Top 5,000 Most Popular Albums. It contains the top 5,000 most-reviewed albums on the music-reviewing site Rate Your Music. The original table has 5,000 rows and 12 columns: an unnamed copy of position, position, release name, artist name, release date, release type, primary genres, secondary genres, descriptors, average rating, rating count, and review count.

Source: https://www.kaggle.com/datasets/tobennao/rym-top-5000

The dashboard does not read `rym_clean1.csv` directly. It reads the cleaned tables `albums_clean.csv` (one row per album) and `album_genres.csv` (one row per album and genre).

## Data cleaning steps and justification

Cleaning kept all 5,000 albums. Every change is listed in `needs_review.csv`, and the counts are in `cleaning_log.txt`.

- The unnamed first column was an exact copy of position, so it was dropped.
- Two titles that Excel had reformatted were restored: `76:14:00` to `76:14` (Global Communication) and `99.90%` to `99.9%` (Kaytranada). The album file stores those corrected titles.
- One blank primary genre, Iggy Pop’s Lust for Life, was set to Unknown so the album still appears in genre views.
- Delaware’s rating count was negative (`-3065`). The list is ordered by rating count, and `3065` sits between its neighbors, so only the sign was wrong.
- Silent Hill 2 had `78` in the rating-count column and a blank review count. `78` is far too small for position 1546, whose neighbors are about 5,845 to 5,849 ratings, so `78` was moved to the review count. The true rating count is unknown, so it was left blank rather than stored as zero. One album therefore has no rating count and no review rate.
- Untrue’s release date had a 3-digit year (`11/5/207`). It is stored as `2007-11-05`.
- 243 dates from 1954–1968 had been read as 2054–2068. Those were corrected, and every date was stored as YYYY-MM-DD. The cleaned dates run from 1954 to 2022.
- 28 rows across 20 artists used two spellings of the same name, such as Cure and The Cure. One spelling was kept in `artist_name`, and the original credit was kept in `artist_credit`.
- No exact duplicate rows were removed. Twelve title-and-artist pairs have different dates and are different albums, including Peter Gabriel’s self-titled albums, so they were kept. Positions run from 1 to 5,000 with no repeats.
- New fields: release year, decade, main genre (the first primary genre), genre count, and review rate (reviews per rating). `album_genres.csv` has 20,270 album-genre rows and 737 genres.

Checks: ratings stayed on Rate Your Music’s 0.5 to 5 scale, no album has more reviews than ratings, and the only remaining missing rating count is Silent Hill 2.

## Intended audience

The dashboard is for classmates and other listeners who want to compare the albums people rate most often on Rate Your Music. It assumes the reader can use a dropdown and a search box, and it does not assume they know the site’s genre tags.

## Context or problem

This list is a popularity list. An album is here because many people rated it, not because its average rating is high. A high score and a large audience are different questions, and the raw table makes that hard to see. The same album title can also belong to different artists, and a few artist names were written two ways before cleaning.

## Primary and secondary questions

Primary question: among the 5,000 most-rated albums, how does the average rating vary by decade, genre, and how many people rated the album?

Secondary questions:

- Which genres combine a high average rating with enough albums to compare?
- Do albums with more ratings also have higher average ratings inside this already popular list?
- What does a single album look like when a count is missing?

## Description and purpose of each view

The summary numbers answer “what am I looking at?” They show how many albums passed the filters, their average rating, the most common main genre, and the median release year.

Average rating by release decade is the overview. Each point is the mean of album average ratings in that decade. It shows whether older or newer albums in this list score higher, and the note includes the number of albums so a small decade is not treated like a large one.

Genre presence and average rating is a detail view. Bar length is how many albums carry that genre. Color repeats the average rating, and the count and the rating are also printed. It shows which tags are common and which of those common tags score higher.

Audience attention versus average rating is a detail view. Each point is one album. It shows whether a larger rating count sits with a higher score. Albums with no rating count are left off the plot.

Albums in this selection is the album-level detail. It lists albums with a missing rating count first, then the highest average ratings in the current filter, so a gap in the data is visible next to the chart.

## Chart types and visual encodings

- Decade view: a line chart. Position on the horizontal axis is the decade. Position on the vertical axis is the average rating on the 0.5 to 5 scale. The number is also printed by each point.
- Genre view: a horizontal bar chart. Length is the album count. A light-to-dark blue scale repeats the average rating. The count and the rating are printed in text, so the value does not depend on color.
- Attention view: a scatter plot. The horizontal axis is rating count on a log scale, because counts run from about 2,000 to about 74,000. The vertical axis is the average rating.
- Album list: a table. A missing rating count is the words “No data,” not a bar at zero and not the number 0.

## Interactive filters and controls

Five controls filter every view together: decade, genre, descriptor, artist, and minimum rating count. A status line under the controls names the active filters and the number of albums. Reset clears all five.

- Decade limits albums to one release decade. Clicking a point on the decade chart sets the same filter.
- Genre keeps albums tagged with that genre, including a secondary genre. Clicking a genre bar sets the same filter.
- Descriptor keeps albums whose mood-word list contains that word. Glued site tags such as malevocals are shown as “male vocals.”
- Artist is a search box because there are 2,070 names. Typing “cure” matches “The Cure.”
- Minimum number of ratings drops albums below 4,000, 10,000, or 25,000 ratings. The label says this is how many people rated the album, not the 0.5 to 5 score. The old “1,000+” choice was removed because every album that has a count has at least 2,169 ratings, so that choice changed nothing.

Changing any control redraws the summary numbers, the decade chart, the genre chart, the scatter plot, the finding notes, and the album list. Hovering a decade point, a genre bar, or a scatter point shows the name, the average rating, and the count.

If a minimum count hides Silent Hill 2, the note says it was hidden because the rating count is missing, not because the count is zero.

## Layout, hierarchy, color, annotation, and accessibility

The title and one-line purpose come first, then the filters, then four summary numbers, then the decade overview. The genre chart, the scatter plot, and the album table sit below that, under a “Details” label. On a narrow screen the two detail charts stack and the summary numbers wrap to two columns.

The palette is blue (`#0072B2`) and amber (`#E69F00`) on a light background. The rating scale runs from light blue to dark blue. It does not use red versus green as the only distinction. Ratings and counts are also written as numbers.

Each chart has a one-line finding computed from the albums currently shown, so the sentence stays true after a filter change. Axes are labeled with the unit: average rating on the 0.5 to 5 scale, and rating count on a log scale.

Missing data is a text callout and a table cell, both reading “No data.” Buttons and menus use a visible amber focus outline. The filter group, the summary numbers, and the charts have text labels. The status line uses a live region so a filter change is announced.

## Major findings

With no filters applied, the page shows 5,000 albums, an average rating of 3.54, Alternative Rock as the most common main genre, and a median release year of 2000.

The 1950s have the highest decade average, 3.83, but that decade has only 37 albums, so the average is less stable. The average then falls from the 1970s (3.74, 644 albums) toward the 2010s (3.33, 1,231 albums). Newer decades contribute more albums to this popularity list and a lower average rating.

Among the twelve most common genres drawn on the chart, Art Rock has the highest average, 3.64 across 310 albums. Using main genre only, and keeping genres with at least 40 albums, rock styles such as Progressive Rock and Art Rock sit near 3.7, while Trap (2.82, 52 albums) and Pop Rap (2.82, 50 albums) sit lower. Those genre gaps are descriptive of this list, not proof that one style is better.

Albums in the upper half of rating count average 3.63, compared with 3.45 for the lower half. The 100 most-rated albums average about 4.02. Inside an already popular list, the albums more people rated also tend to have higher scores.

Silent Hill 2 has an average rating of 4.11 and 78 reviews. Its rating count is missing. The dashboard labels that count “No data” and does not plot the album at zero.

## Limitations, uncertainty, bias, and possible misinterpretations

- The list is selected by popularity. A high rating count is both a reason an album is included and a measure the scatter plot uses. Patterns here do not describe albums outside the top 5,000.
- Rate Your Music raters are not a sample of all listeners. Scores can reflect the site’s users, era, and taste.
- An album can carry several genres, so genre bars count the same album more than once. The “most common genre” summary uses only the main genre.
- Small groups move the average. The 1950s note exists because 37 albums should not be read as a stable era effect. The same caution applies to a genre bar with few albums.
- Assignment 1 warns that albums with the same title can be mixed together, and that a duplicate row could appear. Cleaning found no exact duplicate rows. Same titles with different artists or dates were kept as separate albums, but a merged album would not be visible from these fields alone.
- Silent Hill 2’s true rating count is unknown. Leaving it blank is safer than inventing a number, and it means the album drops out whenever a minimum count is set.
- Average rating is an average of user scores. It is not a measure of influence, sales, or quality outside this site.
- A rising or falling decade line is not, by itself, evidence that music got better or worse. The mix of genres and the number of albums both change by decade.

## Instructions for accessing the dashboard

Open `index.html` in a browser. The page is one file with the data inside it, so it does not need a login, a Tableau account, or the CSV files next to it. To rebuild the page after a data change, run `python3 build_dashboard.py` in this folder. The script uses only the Python standard library.

The published page is https://amoghmakam.github.io/DataDreamers-dashboard/. It opens in a browser with no login.

## Evaluation and proposed improvements

Classmates were not available to sit with the dashboard, so the page was read from three different points of view. Each point of view names a real place the page could be misread, and that place was changed.

A first-time reader can mix up the score with the number of people who gave a score. The control used to say “Minimum rating count,” which sounds like a minimum score such as 4.0. It now says “Minimum number of ratings,” with the hint “How many people rated it. This is not the 0.5 to 5 score.”

A reader who does not know Rate Your Music’s tags can get stuck on the words. “Descriptor” does not say what is being filtered, and tags such as malevocals look like typos. The control now says these are mood words, malevocals is shown as “male vocals,” and the artist box says that typing Cure finds The Cure. The genre menu has hundreds of names, so the hint says to click a bar in the genre chart instead of hunting through the list.

A reader who sets a filter can think the chart broke. Choosing one decade leaves a single point, so the note now says the other decades are hidden by the filter and that Reset brings them back. Genre bars can add up to more than “albums shown,” because one album can carry several genres, and the caption says so. On the scatter plot, 10k can be read as 10 rather than 10,000, so the caption says 10k means 10,000 ratings. A missing rating count could be read as zero. Silent Hill 2 stays off that plot and is labeled “No data.”

What is still worth doing later is a shorter genre menu grouped by family.

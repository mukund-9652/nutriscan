# UX review, 2 January 2027

Reviewed on a 390 x 844 screen with made-up data, and read against the code. Each point says what changes.

## The main problem

The app is arranged by feature (scan, pantry, planner, dashboard), not by what a person wants to know.
Those questions are: *How am I doing today? What can I eat next? Is this safe for me?*
It opens on a barcode form with an empty half screen, so the first thing it does is ask for work.

## Could harm someone

| # | Finding | Change |
|---|---|---|
| 1 | The scanner only says good or bad. Nutella is "Good for you" for someone with obesity who wants to lose weight. | Four results: avoid, think twice, fine, can't tell. Fixed rules use the allergies, diet, health and goal. |
| 2 | Vegan, vegetarian, halal and kosher were never checked, so a ham could be "Good for you" for a vegan. | Check the product's ingredients. Say so when they can't confirm it. |
| 3 | A product without an allergen list counted as free from allergens. | "Can't tell. Read the pack." |
| 4 | AI meal plans were shown without checking them against the allergies. The project's own rule forbids that. | Every AI meal goes through the same fixed word check. Anything that fails is removed. |
| 5 | "Lose weight" always took off 500 kcal, with no lower limit. | Never below 1,200 kcal (women) or 1,500 (men). |

## Broken or unreachable

| # | Finding | Change |
|---|---|---|
| 6 | Every meal is saved as a snack. | The meal is picked from the time of day and can be changed. |
| 7 | A pantry item can't be deleted, and nothing lets you enter an expiry date, so "Expiring soon" can never fill up. | One sheet to add, edit, set the date and delete. |
| 8 | A new account has no calorie target, which makes the server fail. | A short setup after signing up, and a safe default. |
| 9 | Food words match inside other words: "steak" is read as tea, "pancake" as cake, "eggplant" as egg. | Only exact names use the built-in list. |
| 10 | The server's day ends at 5:30 in the morning in India. | The phone sends its own date. |
| 11 | Cloudflare's answer was read from the wrong place, so the AI would never have worked online. | One AI client, tested with the real service. |

## Hard to use

| # | Finding | Change |
|---|---|---|
| 12 | Logging food, the most common task, hides behind a small plus in the far corner and takes three pop-ups in a row. | A large button in the middle of the tab bar opens one sheet: type it, photograph it, scan it, or repeat a recent meal. |
| 13 | Allergies, the most important setting, are at the very bottom of the profile, in a drop-down with names like `tree_nuts`. | First on the page, as chips that are tapped on and off. |
| 14 | "Save Profile" appears twice and never says it saved. | Saves by itself and says so. |
| 15 | The week plan is one scroll of seven long cards, and a planned meal can't be logged or changed. | One day at a time, opened on today, with "I ate this" and "Swap". |
| 16 | A notification request appears three seconds after the first start, before the app has shown why, and nothing ever sends one. | Asked only when a reminder is switched on. |
| 17 | Errors talk to developers ("Is Ollama running?"). | Say what happened and what to do next. |
| 18 | The log out icon sits alone in the top corner, next to where other pages have "add". | A labelled row at the end of the profile. |

## Why it feels off

| # | Finding | Change |
|---|---|---|
| 19 | The same green to blue gradient is on titles, buttons, the ring, the logo and the bars. When everything glows, nothing stands out. | One accent colour, only for the main action and progress. Titles are white. |
| 20 | Small grey text on dark green: labels of 10 px at 40 % white. | Nothing under 12 px. Secondary text at least 4.5:1. |
| 21 | Going over the target turns the chart red, and a BMI of 26 gets a red ring. It feels like being told off. | Amber at most. Red is only for allergens and deleting. |
| 22 | Cards in cards, with a border on each. | Flat surfaces, separated by space. |
| 23 | Dates are written as 2027-01-01, and food that has already expired is listed as "expiring soon". | "Expired yesterday", "Use by tomorrow". |
| 24 | The tab bar is a black block that is unrelated to the page. | Same colour as the page, with a thin line. |

## Where AI helps

AI estimates and suggests. It never decides what is safe.

- **Describe a meal:** "2 idli with sambar" becomes separate foods with values that can be corrected.
- **Photograph a meal:** the same, from a picture. The picture isn't saved.
- **What to eat next:** uses what is left of today's calories and the food that expires first.
- **Plan a week, or swap one meal.**
- **After drinking:** tips, made once for each evening instead of each time the page opens.

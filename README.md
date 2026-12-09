# From BEx to LookML

Course material for SAP BW / BEx practitioners moving to Looker on Google Cloud.

| Path | What it is |
|---|---|
| `Looker Learning Roadmap.md` | The original learning roadmap |
| `Looker Learning Roadmap - Assessment and v2.md` | Its assessment and the enhanced v2 roadmap |
| `Lecture/Looker_Lecture_Notes.docx` | Lecture notes for a 75-minute session |
| `Lecture/Looker_Lecture_Slides.pptx` | The 29-slide deck, with speaker notes |
| `Lecture/lab/` | 12 exercises, each on two stacks: DuckDB + Apache Superset (free, offline) and BigQuery + Looker (`lab/google/`). Start with `lab/README.md` |
| `Lecture/webapp/` | "The LookML Trail": an interactive course (8 lessons) plus the notes, slides and lab in one page |
| `Lecture/tools/` | The scripts that generate the deck, the notes and the web app's content |

## Web app online

**https://dhnguyends.github.io/bex_to_looker/**

GitHub Pages publishes the `main` branch as it is (Settings → Pages → Source: **Deploy from a branch**, `main`, `/ (root)`), so every push updates the site.
The root `index.html` forwards visitors to the app in `Lecture/webapp/`, and `.nojekyll` tells GitHub to serve the files without a Jekyll build.

## Run the web app locally

The page loads `content.json`, so serve the folder instead of opening the file:

```powershell
python -m http.server 8731 --directory Lecture/webapp
```

Then open http://localhost:8731.

## Note for instructors

The lab's solutions (`lab/solutions/`, `lab/google/`) and the answer key (`lab/instructor/solutions_output.txt`) are in this repository, and the web app shows the solutions on request.

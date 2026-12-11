# Palmer Penguins ETL

This pipeline summarizes penguin body mass by species and island. It reads a fixed CSV, drops rows with missing species or island and missing, nonnumeric, or nonpositive mass, converts grams to kilograms, and calculates the count and average mass for each group.

## Architecture

![The sample CSV enters the Docker container, where pandas reads and summarizes it. The load step writes both outputs to the mounted host directory.](assets/architecture.png)

## Run locally with Docker

From the project folder, build the image and create the host output directory.

```bash
docker build -t penguin-etl:1.0.0 .
mkdir -p output
```

Run the complete pipeline.

```bash
docker run --rm -v "$PWD/output:/app/output" penguin-etl:1.0.0
```

Run all five automated tests inside the image.

```bash
docker run --rm penguin-etl:1.0.0 python -m tests.test_pipeline
```

The CSV stays in `output/penguin_summary.csv` on the host. Compare it with [the expected sample result](expected/penguin_summary.csv). The sample has 344 observations, of which 2 are rejected and 342 are used to produce 5 summary rows.

## Extra credit

- **Run metrics.** Each run prints records read, rejected, and used, summary rows written to each destination, and elapsed seconds.
- **Database.** The same summary is stored in the `penguin_summary` table in `output/penguins.sqlite`. SQLite uses a local file and has no login credentials. The default works without configuration. To change the filename, copy `.env.example` to `.env`, keep the path inside `output/`, and add `--env-file .env` before the image name in the run command. Each run replaces the existing summary table.
- **Cloud run and GHCR.** After pushing this project to a public GitHub repo, open **Actions → Cloud run and image publication → Run workflow**. The hosted runner builds the image, runs the tests and pipeline, checks the saved CSV, and uploads the log, CSV, and database as the `penguin-etl-cloud-output` artifact. It also publishes the image with tag `1.0.0`. Link the successful workflow run when submitting. If the GHCR package is private after publication, set its visibility to public in the package settings so the grader can pull it.

Use this command after the image is published. Replace `your-github-owner` and `your-repo-name` with the lowercase owner and repository name from the workflow summary.

```bash
mkdir -p output
docker run --rm -v "$PWD/output:/app/output" ghcr.io/your-github-owner/your-repo-name:1.0.0
```

The diagram labels can be edited in `assets/architecture.dot`. To regenerate the PNG with Graphviz, run `dot -Tpng assets/architecture.dot -o assets/architecture.png`.

## Credits

The bundled [Palmer Penguins CSV](https://github.com/allisonhorst/palmerpenguins/blob/main/inst/extdata/penguins.csv) is from *palmerpenguins* by Allison Marie Horst, Alison Presmanes Hill, and Kristen B. Gorman. The data were collected by Kristen B. Gorman and the Palmer Station Long Term Ecological Research Program and are available under CC0. [Dataset documentation](https://allisonhorst.github.io/palmerpenguins/) and [dataset citation](https://doi.org/10.5281/zenodo.3960218).

The pipeline follows the structure of the DS 2022 Data Project 1 assignment. ChatGPT assisted with drafting the code, tests, and documentation. The project code is provided under the MIT license.

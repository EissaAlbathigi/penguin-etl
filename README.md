# Palmer Penguins ETL

This pipeline summarizes penguin body mass by species and island. It reads a fixed CSV, drops rows with missing species or island and missing, nonnumeric, or nonpositive mass, converts grams to kilograms, and calculates the count and average mass for each group.

## Architecture
![Architecture diagram](assets/architecture.png)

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

The CSV stays in `output/penguin_summary.csv` on the host. Compare it with [the expected sample result](expected/penguin_summary.csv).. The sample has 344 observations, of which 2 are rejected and 342 are used to produce 5 summary rows.

## Extra credit

- **Run metrics.** The pipeline reports records read, rejected, used, and written, along with elapsed time.
- **SQLite output.** The same summary is saved in the `penguin_summary` table in `output/penguins.sqlite`. The default run needs no configuration. To use a different database filename, copy `.env.example` to `.env`, set `ETL_DB_PATH` to a path inside `output/`, and add `--env-file .env` before the image name in the Docker command.
- **Cloud execution.** GitHub Actions built the image, passed all five tests, and ran the pipeline. The `penguin-etl-cloud-output` artifact contains the run log, CSV, and SQLite database. (https://github.com/EissaAlbathigi/penguin-etl/actions/runs/48897014183)
- **Published image.** Version `1.0.0` is public (https://github.com/EissaAlbathigi/penguin-etl/pkgs/container/penguin-etl)

Run the published image from the project folder.

```bash
mkdir -p output
docker run --rm -v "$PWD/output:/app/output" ghcr.io/eissaalbathigi/penguin-etl:1.0.0
```

## Credits

The bundled [Palmer Penguins CSV](https://github.com/allisonhorst/palmerpenguins/blob/main/inst/extdata/penguins.csv) is from *palmerpenguins* by Allison Marie Horst, Alison Presmanes Hill, and Kristen B. Gorman. The data were collected by Kristen B. Gorman and the Palmer Station Long Term Ecological Research Program and are available under CC0. (https://allisonhorst.github.io/palmerpenguins/) and (https://doi.org/10.5281/zenodo.3960218).


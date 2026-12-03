# Exploring Original Languages in OCLC’s Top 500 Novels

[novel_original_languages.ipynb](novel_original_languages.ipynb) uses Pandas to inspect the dataset and count novels by original language. An Altair bar chart shows the counts. Hover over a bar to see its count and percentage of the collection.

## Run the notebook

From the repository root, run these commands with Python 3.10 or newer.

```bash
python3 -m pip install jupyterlab pandas 'altair>=5,<7'
python3 -m jupyterlab pandas-eda/novel_original_languages.ipynb
```

In JupyterLab, choose **Run → Run All Cells**. The notebook downloads the CSV from GitHub when it runs, so an internet connection is required.

## Dataset

Anna Preus and Aashna Sheth, [Top 500 “Greatest” Novels (1021–2015)](https://www.responsible-datasets-in-context.com/posts/top-500-novels/top-500-novels.html), *Responsible Datasets in Context*. The [January 11, 2025 metadata CSV](https://raw.githubusercontent.com/melaniewalsh/responsible-datasets-in-context/refs/heads/main/datasets/top-500-novels/top-500-novels-metadata_2025-01-11.csv) is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

ChatGPT helped draft and test the notebook and README.

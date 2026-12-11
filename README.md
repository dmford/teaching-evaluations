# Teaching Evaluation Analytics

A Python-based analysis of university teaching evaluations,
combining quantitative performance benchmarking, statistical
analysis, and qualitative student feedback.

## Project Overview

This project transforms university-issued PDF evaluation reports
into structured datasets, statistical summaries, and professional
visualizations.

The initial analysis covers my teaching experience at the
University of California, Riverside (UCR).

| Dataset | Observations |
|---|---:|
| Teaching sections | 40 |
| Teaching assistant sections | 38 |
| Instructor sections | 2 |
| Evaluation question observations | 690 |
| Written student comments | 131 |
| Substantive student comments | 125 |

## Quantitative Results

### Overall Evaluation Ratings

- 81.1% of TA ratings fall within the two highest rating categories
- 65.7% of TA ratings are the maximum possible rating
- 96.2% of instructor ratings fall within the two highest rating categories

![Rating distributions](figures/09_rating_distributions.png)

### Evaluation Scores by Academic Field

Teaching assignments span macroeconomics, microeconomics,
econometrics, statistics, and financial economics.

Particularly strong aggregate evaluation scores include:

| Academic field | Normalized score (0-100) |
|---|---:|
| Econometrics and Statistics | 92.31 |
| Macroeconomics | 89.44 |

![Field benchmarks](figures/05_field_benchmarks.png)

### Course-Level Performance

Course-level comparisons provide additional detail on
instructional experience across undergraduate and graduate
economics courses.

![Course benchmarks](figures/06_course_benchmarks.png)

## Qualitative Results

### Student Feedback

Text analysis identifies recurring vocabulary and teaching
themes in written student evaluations.

![Student feedback word cloud](figures/15_comment_wordcloud.png)

Instructional clarity, student support, and subject expertise
are among the most frequently discussed teaching dimensions.

![Teaching themes](figures/17_theme_frequency.png)

### Thematic Sentiment

AI-assisted thematic classification was supplemented by a
blinded human-AI agreement exercise involving 30 comments.

The coding framework distinguishes eight teaching dimensions
and four sentiment categories.

## Technical Skills Demonstrated

- Automated PDF extraction and parsing
- Data cleaning and transformation
- Dataset validation
- Weighted statistical aggregation
- Institutional benchmarking
- Pearson and Spearman correlation analysis
- Text preprocessing and frequency analysis
- AI-assisted thematic classification
- Cohen's kappa agreement analysis
- Data visualization
- Git version control

## Technology Stack

- Python
- pandas
- NumPy
- SciPy
- scikit-learn
- pdfplumber
- Matplotlib
- Seaborn
- WordCloud

## Repository Structure

```text
teaching-evaluations/
├── docs/
│   └── methodology.md
├── figures/
├── src/
│   ├── parsers/
│   ├── inventory.py
│   ├── extract.py
│   ├── extract_comments.py
│   ├── classifications.py
│   ├── clean.py
│   ├── analyze.py
│   ├── analyze_response_rates.py
│   ├── analyze_comments.py
│   ├── prepare_coding.py
│   ├── prepare_validation.py
│   ├── validate_coding.py
│   ├── visualize.py
│   ├── visualize_extended.py
│   ├── visualize_comments.py
│   └── visualize_themes.py
├── tests/
├── .gitignore
└── requirements.txt
```

## Additional Visualizations

- [Question-level benchmark comparisons](figures/10_question_benchmarks.png)
- [Student feedback word frequencies](figures/13_word_frequencies.png)
- [Theme-specific sentiment](figures/18_theme_sentiment.png)

The complete analytical pipeline generates 19 figures.
Selected aggregate visualizations are included in this repository.

## Methodology

Detailed documentation of extraction, normalization,
weighting, response rates, thematic coding, agreement
assessment, and analytical limitations is available in
[docs/methodology.md](docs/methodology.md).

## Installation

```bash
python -m venv .venv
pip install -r requirements.txt
```

Full execution requires access to the private evaluation
reports and retained qualitative coding datasets.

## Data Privacy

Original evaluation reports, individual student comments,
and private intermediate datasets are excluded from this
repository.

## Author

David Ford, Ph.D. in Economics

## Automated Testing

The project includes 11 automated tests covering:

- Evaluation metadata and rating extraction
- Academic term standardization
- Course classification
- Score normalization
- Respondent-weighted aggregation
- Missing benchmark handling
- Text preprocessing

All 11 tests pass using synthetic data, without requiring
private student evaluation reports.

Run the test suite with:

```bash
python -m pytest tests/ -v
```

# Teaching Evaluation Methodology

## 1. Project Overview

This project develops a Python-based pipeline for extracting,
cleaning, analyzing, and visualizing university teaching
evaluations.

The project combines quantitative evaluation scores with
qualitative student feedback to examine teaching experiences,
relative performance, recurring strengths, and opportunities
for improvement.

## 2. Data Sources

The University of California, Riverside (UCR) dataset covers
teaching evaluations from 2020 through 2025.

| Dataset characteristic | Count |
|---|---:|
| Evaluated teaching sections | 40 |
| Teaching assistant sections | 38 |
| Instructor sections | 2 |
| Quantitative question observations | 690 |
| Extracted written comments | 131 |
| Substantive written comments | 125 |
| Non-substantive written comments | 6 |

Teaching assistant evaluations include discussion and
laboratory sections. Instructor evaluations correspond to
courses taught as the primary instructor.

The project is structured to accommodate additional
institutions, including Bellarmine University (BU), as
evaluation data become available.

Current reported results pertain exclusively to UCR.

## 3. Data Extraction and Cleaning

Python scripts extract quantitative evaluation statistics
and written student feedback from university-issued PDF
reports.

Extracted information includes:

- Institution
- Academic term and year
- Course identifier and title
- Section identifier
- Instructional role
- Evaluation instrument
- Enrollment
- Evaluation respondents
- Response rate
- Evaluation question
- Rating frequency distribution
- Reported evaluation mean
- Department benchmark
- Campus benchmark
- Written student feedback

Extraction checks compare calculated evaluation means
against university-reported means and identify potential
parsing discrepancies.

The initial UCR extraction produced 690 quantitative
question observations without identified extraction errors
or mean discrepancies.

Course and term identifiers are standardized to support
aggregation and longitudinal analysis.

## 4. Course Classification

Courses are classified along two dimensions.

### Academic Field

- Microeconomics
- Macroeconomics
- Econometrics and Statistics
- Other

### Instructional Level

- Introductory
- Intermediate
- Advanced
- Graduate

Classifications are used to examine differences across
teaching assignments and instructional contexts.

## 5. Quantitative Analysis

### Evaluation Instruments

UCR teaching assistant evaluations use a seven-point
rating scale, while instructor evaluations use a
five-point scale.

The instruments differ in question wording and
instructional responsibilities.

Teaching assistant and instructor evaluations are
therefore analyzed separately.

### Score Normalization

Evaluation scores are transformed to a common
0-100 scale using:

Normalized score = 100 * (rating - minimum) / (maximum - minimum)

This transformation facilitates descriptive comparisons
while preserving relative positions within each scale.

Normalization does not establish measurement equivalence
between different evaluation instruments.

Original rating scales are retained when presenting
rating frequency distributions.

### Aggregation and Weighting

Aggregate evaluation scores are weighted by the number
of valid responses to the relevant evaluation question.

Weighted score = sum(score * valid responses) / sum(valid responses)

Missing benchmark observations are excluded from the
corresponding benchmark calculation.

Overall evaluation scores are based on the designated
overall effectiveness question rather than an average
of all evaluation questions.

Aggregate results are calculated by:

- Instructional role
- Academic term
- Teaching section
- Academic field
- Course
- Instructional level
- Course and term
- Field and term
- Instructional level and term

Sample sizes displayed in benchmark figures represent
valid responses to the overall evaluation question.

These counts may differ from total evaluation respondents
because individual respondents may omit particular
questions or select N/A.

### Institutional Benchmarks

Department and campus averages are retained where
available.

Benchmark gaps are calculated as:

Department gap = Personal score - Department average

Campus gap = Personal score - Campus average

Positive gaps indicate above-benchmark ratings.
Negative gaps indicate below-benchmark ratings.

Benchmarks are aggregated using the corresponding
personal evaluation response counts.

### Question-Level Comparisons

Conceptually comparable questions are harmonized across
the teaching assistant discussion and laboratory
evaluation instruments.

Question-level analysis examines dimensions including:

- Goals and objectives
- Preparation and organization
- Subject knowledge
- Student participation
- Appropriate language
- Feedback
- Student motivation
- Accessibility
- Approachability
- Respect for perspectives
- Sensitive situations
- Learning environment
- English proficiency
- Overall effectiveness

Only questions identified as conceptually comparable
are pooled across these instruments.

## 6. Response Rates and Nonresponse Bias

Aggregate response rates are calculated by dividing
total evaluation respondents by total enrollment.

Response rate = 100 * sum(respondents) / sum(enrollment)

This approach accounts for differences in section size
and avoids averaging rounded section-level percentages.

### Aggregate Response Rates

| Instructional role | Respondents | Enrollment | Response rate |
|---|---:|---:|---:|
| Teaching assistant | 206 | 931 | 22.13% |
| Instructor | 26 | 159 | 16.35% |

### Teaching Assistant Response Rates by Field

| Academic field | Respondents | Enrollment | Response rate | Evaluation score |
|---|---:|---:|---:|---:|
| Microeconomics | 94 | 316 | 29.75% | 84.05 |
| Macroeconomics | 64 | 314 | 20.38% | 89.44 |
| Econometrics/Statistics | 39 | 211 | 18.48% | 92.31 |
| Other | 9 | 90 | 10.00% | 88.89 |

### Section-Level Correlation Analysis

Pearson and Spearman correlations are used to examine
associations between response rates and evaluation
outcomes across 38 teaching assistant sections.

| Outcome | Pearson r | p-value | Spearman rho | p-value |
|---|---:|---:|---:|---:|
| Overall evaluation score | -0.037 | 0.825 | -0.194 | 0.242 |
| Department benchmark gap | 0.042 | 0.802 | -0.078 | 0.644 |
| Campus benchmark gap | -0.037 | 0.825 | -0.164 | 0.326 |

Each section receives equal weight in the correlation
analysis.

Instructor evaluations are excluded because only two
instructor sections are available.

No statistically significant associations were detected
using conventional significance thresholds.

These exploratory results do not establish the absence
of nonresponse bias. Limited sample size and potential
dependence across teaching sections constrain statistical
inference.

Evaluation scores are not adjusted for response rates
because the evaluations of nonresponding students are
unobserved.

The analysis is implemented in
`src/analyze_response_rates.py`.

## 7. Textual Analysis

Written student feedback is analyzed using:

- Word frequencies
- Two-word phrase frequencies
- Word clouds
- Written feedback participation
- Teaching theme identification
- Theme-specific sentiment
- Overall comment sentiment

### Text Preprocessing

Text preprocessing includes:

- Conversion to lowercase
- Standardization of apostrophes
- Removal of punctuation other than apostrophes
- Standardization of whitespace
- Exclusion of common stopwords
- Exclusion of instructor names
- Exclusion of common teaching-role identifiers
- Exclusion of selected singular and plural identifiers
- Normalization of specified possessive identifiers

Individual word frequency analysis excludes tokens
shorter than three characters.

Phrase analysis uses adjacent two-word combinations
from cleaned text, excluding combinations containing
stopwords.

The complete stopword list and preprocessing rules are
retained in `src/analyze_comments.py`.

Words are not selectively excluded based on whether
they communicate favorable or unfavorable feedback.

Word frequencies represent occurrences of individual
words, not the number of distinct comments containing
those words.

Word clouds communicate relative word frequency rather
than sentiment or contextual meaning.

### Written Feedback Participation

Written feedback participation is measured as the number
of extracted written responses per 100 evaluation
respondents.

This measure is distinct from the overall evaluation
response rate.

## 8. Thematic Classification

AI-assisted coding identifies recurring teaching themes
within substantive student comments.

Non-substantive responses are excluded from thematic
and sentiment analysis.

Eight teaching themes are used:

| Theme | Definition |
|---|---|
| Instructional clarity | Explanations, examples, and comprehensibility |
| Accessibility | Availability, approachability, and office hours |
| Subject expertise | Knowledge and command of course material |
| Student engagement | Participation, interest, and instructional interaction |
| Student support | Helpfulness and assistance with student learning |
| Preparation and organization | Preparedness, structure, and instructional materials |
| Assessment and feedback | Grading, examinations, assignments, and feedback |
| Instructional pacing | Speed of instruction and time management |

Comments may reference multiple themes.

Theme prevalence is calculated as:

Theme prevalence = 100 * comments mentioning theme / substantive comments

Theme prevalence includes positive, mixed, neutral,
and negative references.

Because individual comments may reference multiple
themes, prevalence percentages do not sum to 100%.

Overall comment sentiment is classified separately
from theme-specific sentiment.

## 9. Sentiment Classification

The revised sentiment coding framework uses the
following categories:

| Code | Category | Definition |
|---|---|---|
| 2 | Positive | Praise or demonstrated satisfaction |
| 1 | Mixed | Meaningful positive and negative feedback |
| 0 | Neutral / Constructive | Descriptive feedback or minor constructive criticism without clear dissatisfaction |
| -1 | Negative | Explicit dissatisfaction or substantive criticism |
| Missing | Not mentioned | Insufficient evidence to classify a theme |

Additional coding rules include:

- Overall sentiment reflects the dominant tone of
  the comment.
- Theme-specific sentiment is evaluated independently
  of overall sentiment.
- Theme identification requires specific textual
  evidence.
- General helpfulness qualifies as student support.
- Minor constructive criticism does not automatically
  constitute negative sentiment.
- Unmentioned themes remain missing rather than being
  classified as neutral.

The sentiment categories are treated as categorical
classifications rather than continuous numerical scores.

Theme-specific sentiment percentages are conditional
on comments mentioning the relevant theme.

## 10. Human-AI Agreement Assessment

Initial thematic and sentiment classifications were
generated using AI-assisted coding.

A stratified random sample of 30 comments was selected
using random seed 42.

The sample consisted of:

- 25 teaching assistant comments
- 5 instructor comments

The instructor classified these comments without
viewing their initial AI classifications.

The sample contained 29 substantive comments and
one non-substantive response.

Agreement was evaluated using exact percentage
agreement and unweighted Cohen's kappa.

### Initial Agreement Results

| Metric | Observations | Agreement | Cohen's kappa |
|---|---:|---:|---:|
| Substantive comment identification | 30 | 100.0% | 1.000 |
| Theme identification | 232 | 84.5% | 0.630 |
| Sentiment within mutually identified themes | 51 | 82.4% | 0.595 |
| Overall sentiment | 29 | 79.3% | 0.496 |
| Combined theme and sentiment classification | 232 | 80.6% | 0.576 |

Theme identification and combined classification
agreement are evaluated across eight themes for each
of the 29 substantive comments.

Thematic sentiment agreement is conditional on both
coders identifying the same theme.

Combined classification agreement distinguishes
unmentioned themes from all four sentiment categories.

The agreement statistics describe the initial
classifications before reconciliation.

The human coder was the instructor being evaluated,
not an independent third-party evaluator.

Agreement measures classification consistency rather
than objective classification accuracy.

The results are reproducible using
`src/validate_coding.py` and the retained original
coding datasets.

## 11. Reconciliation and Revised Coding

Initial classification disagreements were reviewed
to clarify:

- Dominant versus mixed overall sentiment
- Independent theme-specific sentiment
- Explicit versus inferred teaching themes
- Minor constructive criticism versus substantive
  dissatisfaction
- General helpfulness as evidence of student support

Following reconciliation, the complete dataset was
recoded using the revised classification framework.

A total of 50 classifications changed across
33 comments.

Original AI classifications, human classifications,
revised classifications, and a revision audit are
retained separately.

The original agreement statistics are preserved rather
than recalculated using reconciled classifications.

### Sensitivity to Coding Criteria

| Overall sentiment | Initial coding | Revised coding |
|---|---:|---:|
| Positive | 88 (70.4%) | 105 (84.0%) |
| Mixed | 28 (22.4%) | 11 (8.8%) |
| Neutral / Constructive | 3 (2.4%) | 3 (2.4%) |
| Negative | 6 (4.8%) | 6 (4.8%) |
| Total | 125 | 125 |

The increase in the positive classification share
reflects changes in coding criteria rather than
changes in the underlying student feedback.

The revised definition of neutral also accommodates
minor constructive criticism, so identically named
categories are not necessarily equivalent across
coding versions.

The revised classifications are informed by the
agreement and reconciliation exercise but have not
undergone independent validation.

## 12. Visualization

Visualizations are generated using Matplotlib,
Seaborn, and WordCloud.

The visual presentation uses institution-specific
color palettes and consistent headings, labels,
and methodological footnotes.

Quantitative visualizations include:

- Evaluation scores over time
- Evaluation scores by academic field
- Evaluation scores by course
- Evaluation scores by instructional level
- Institutional benchmark comparisons
- Benchmark gaps
- Repeated-course comparisons
- Original rating frequency distributions
- Question-level benchmark comparisons
- Question-level annual heatmaps
- Evaluation response rates

Qualitative visualizations include:

- Word frequencies
- Phrase frequencies
- Word clouds
- Written feedback participation
- Teaching theme prevalence
- Theme-specific sentiment distributions
- Positive thematic sentiment over time

Selected quantitative charts display a restricted
score range to improve readability. The displayed
range is identified in the corresponding footnote.

Benchmark comparison charts use horizontally aligned
markers and connecting segments to improve readability.

Connecting segments identify related observations
within a category and do not represent confidence
intervals.

Time-series connections link observed teaching terms
and do not establish continuous performance between
observations.

Annual thematic sentiment cells with fewer than
three theme mentions are suppressed.

Figure outputs are generated in PNG and SVG formats.

## 13. Limitations

Several limitations affect interpretation:

- Student evaluations measure reported perceptions
  rather than causal teaching effectiveness.
- Evaluation participation and written comment
  submission may be selective.
- Response rates vary considerably across sections.
- Correlation analysis cannot establish the absence
  of nonresponse bias.
- Evaluation instruments differ across instructional
  roles.
- Normalization does not establish measurement
  equivalence between instruments.
- Course composition and instructional responsibilities
  vary over time.
- Longitudinal comparisons do not isolate changes
  in teaching effectiveness.
- Some course-level and annual estimates rely on
  small samples.
- Response counts do not necessarily represent
  distinct individuals across teaching assignments.
- Word frequencies do not capture contextual meaning,
  negation, or sentiment.
- AI-assisted thematic coding involves subjective
  classification decisions.
- The human coder was the instructor being evaluated.
- Agreement statistics measure consistency rather
  than classification accuracy.
- Revised sentiment criteria affect the measured
  distribution of sentiment.
- Revised classifications have not been independently
  validated.

Results should therefore be interpreted as descriptive
summaries of available evaluation feedback.

## 14. Privacy and Reproducibility

Original evaluation reports, individual student
comments, comment-level classifications, and private
intermediate datasets are excluded from the public
repository.

The private project retains:

- Original evaluation reports
- Extracted quantitative observations
- Extracted written comments
- Cleaned datasets
- Original AI-assisted classifications
- Blinded human classifications
- Revised classifications
- Classification revision audit
- Complete analytical tables
- Complete visualization outputs

Public project materials include analysis code,
methodological documentation, and selected aggregate
visualizations.

Full reproduction requires access to the original
evaluation reports and retained qualitative coding
datasets.

The publicly available code documents the analytical
pipeline, while the retained coding datasets preserve
the classifications used to generate qualitative
results.

Public-facing teaching portfolio materials and social
media posts present selected results rather than
exhaustive summaries of every analysis.

All underlying analyses are retained privately,
including results not selected for public presentation.

## 15. Implementation

The analytical pipeline is implemented primarily
in Python.

Key libraries include:

- pandas
- NumPy
- SciPy
- scikit-learn
- Matplotlib
- Seaborn
- WordCloud

Git is used for version control.

The project separates source data, processed data,
analysis scripts, documentation, and visualization
outputs to support maintainability and reproducibility.

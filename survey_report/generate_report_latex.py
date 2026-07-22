"""
Generate LaTeX report for NMDOT Transportation Policy Survey.
Reads CSVs and figures from output/ and produces a .tex file, then compiles to PDF.
"""

import os
import subprocess

import pandas as pd

OUT = "output"
TEX_PATH = f"{OUT}/NMDOT_Survey_Analysis_Report.tex"
PDF_PATH = f"{OUT}/NMDOT_Survey_Analysis_Report.pdf"


def esc(text):
    """Escape LaTeX special characters."""
    text = str(text)
    replacements = {
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text


def make_table(df, columns, col_format=None, font_size="small", caption=None,
               label=None, widths=None, resizebox=False):
    """Generate a booktabs table from a DataFrame."""
    if col_format is None:
        col_format = "l" + "c" * (len(columns) - 1)

    lines = []
    if caption:
        lines.append(r"\begin{table}[htbp]")
        lines.append(r"\centering")
        lines.append(f"\\caption{{{caption}}}")
        if label:
            lines.append(f"\\label{{{label}}}")
    lines.append(f"\\{font_size}")
    if resizebox:
        lines.append(r"\resizebox{\textwidth}{!}{")
    lines.append(f"\\begin{{tabular}}{{{col_format}}}")
    lines.append(r"\toprule")

    # Header
    header = " & ".join(f"\\textbf{{{esc(c)}}}" for c in columns)
    lines.append(header + r" \\")
    lines.append(r"\midrule")

    # Rows
    for _, row in df.iterrows():
        vals = []
        for c in columns:
            v = row.get(c, "")
            if pd.notna(v):
                # Round floats, strip .0 from integers
                if isinstance(v, float):
                    if v == int(v):
                        vals.append(esc(str(int(v))))
                    else:
                        vals.append(esc(f"{v:.2f}"))
                else:
                    vals.append(esc(str(v)))
            else:
                vals.append("")
        lines.append(" & ".join(vals) + r" \\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    if resizebox:
        lines.append(r"}")
    if caption:
        lines.append(r"\end{table}")
    return "\n".join(lines)


def build_tex():
    """Build the full LaTeX document."""
    # Load all data
    quota_df = pd.read_csv(f"{OUT}/quota_compliance.csv")
    demo_df = pd.read_csv(f"{OUT}/demographics_summary.csv")
    bws_df = pd.read_csv(f"{OUT}/bws_scores.csv")
    lik_df = pd.read_csv(f"{OUT}/likert_summary.csv", index_col=0)
    fu_df = pd.read_csv(f"{OUT}/followup_summary.csv")
    sent_sum = pd.read_csv(f"{OUT}/sentiment_summary.csv")

    # Absolute path for figures
    abs_out = os.path.abspath(OUT)

    # Build Likert table separately (backslash in column names breaks f-strings)
    lik_table_df = lik_df.reset_index().rename(columns={
        "index": "Policy", "mean": "Mean", "std": "Std Dev",
        "Support %": "Support %", "Oppose %": "Oppose %",
    })[["Policy", "Mean", "Std Dev", "Support %", "Oppose %"]]
    likert_table = make_table(
        lik_table_df, ["Policy", "Mean", "Std Dev", "Support %", "Oppose %"],
        col_format="lcccc", font_size="small",
        caption="Likert support ratings for 13 policies (sorted by mean)",
        label="tab:likert", resizebox=True,
    )

    # Build quota table separately to avoid f-string escaping hell
    quota_table = r"""
\begin{table}[H]
\centering
\caption{Quota compliance: observed vs.\ target percentages}
\label{tab:quota}
\small
\begin{tabular}{llcccc}
\toprule
\textbf{Quota} & \textbf{Category} & \textbf{Target \%} & \textbf{Observed \%} & \textbf{Dev.\ (pp)} & \textbf{Status} \\
\midrule
\multicolumn{6}{l}{\textit{Panel A: Enforced quotas}} \\
\midrule
Age        & 18--34  & 30   & 21.9 & $-8.1$  & OK \\
           & 35--54  & 32   & 40.8 & $+8.8$  & OK \\
           & 55+     & 38   & 37.3 & $-0.7$  & OK \\
Gender     & Male    & 48   & 36.6 & $-11.4$ & \textbf{OUT} \\
           & Female  & 52   & 62.9 & $+10.9$ & \textbf{OUT} \\
Children   & Yes     & 30--35 & 30.1 & ---   & OK \\
           & No      & 65--70 & 69.9 & ---   & OK \\
\\[0.3em]
\multicolumn{6}{l}{\textit{Panel B: Soft quotas}} \\
\midrule
Race       & White        & 75 & 79.6 & $+4.6$  & OK \\
           & Black        & 13 & 4.7  & $-8.3$  & OK \\
           & Asian/PI     & 6  & 5.2  & $-0.8$  & OK \\
           & AI/AN+Other  & 6  & 15.5 & $+9.5$  & OK \\
Ethnicity  & Hispanic     & 48 & 34.4 & $-13.6$ & \textbf{OUT} \\
           & Non-Hispanic & 52 & 65.6 & $+13.6$ & \textbf{OUT} \\
Income     & $<$\$15k       & 10--14 & 15.6 & --- & OK \\
           & \$15--35k      & 20--25 & 23.0 & --- & OK \\
           & \$35--50k      & 10--15 & 16.4 & --- & OK \\
           & \$50--75k      & 15--20 & 18.5 & --- & OK \\
           & \$75--100k     & 10--15 & 10.8 & --- & OK \\
           & \$100--150k    & 10--15 & 9.1  & --- & OK \\
           & \$150--200k    & 5--10  & 4.4  & --- & OK \\
           & \$200k+        & 5--10  & 2.2  & --- & OK \\
\bottomrule
\end{tabular}
\end{table}
"""

    tex = rf"""
\documentclass[12pt]{{article}}
\usepackage[margin=1in]{{geometry}}
\usepackage{{setspace}}
\usepackage{{amsmath,amssymb}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{threeparttable}}
\usepackage{{hyperref}}
\hypersetup{{colorlinks=true,linkcolor=blue!60!black,urlcolor=blue!60!black}}
\usepackage{{titling}}
\usepackage{{float}}
\usepackage{{caption}}
\usepackage{{xcolor}}
\usepackage{{enumitem}}
\usepackage{{fancyhdr}}
\usepackage{{lastpage}}

% Title formatting
\pretitle{{\begin{{center}}\LARGE\bfseries}}
\posttitle{{\end{{center}}}}
\preauthor{{\begin{{center}}\large}}
\postauthor{{\end{{center}}}}
\predate{{\begin{{center}}\large}}
\postdate{{\end{{center}}}}

% Header/footer
\pagestyle{{fancy}}
\fancyhf{{}}
\fancyhead[L]{{\small\textit{{NMDOT Transportation Policy Survey}}}}
\fancyhead[R]{{\small\textit{{Analysis Report}}}}
\fancyfoot[C]{{\small Page \thepage\ of \pageref{{LastPage}}}}
\renewcommand{{\headrulewidth}}{{0.4pt}}

% Section formatting
\usepackage{{titlesec}}
\titleformat{{\section}}{{\Large\bfseries\color{{blue!40!black}}}}{{\thesection.}}{{0.5em}}{{}}
\titleformat{{\subsection}}{{\large\bfseries\color{{blue!30!black}}}}{{\thesubsection}}{{0.5em}}{{}}

\title{{NMDOT Transportation Policy Survey\\[0.3em]
\large Analysis Report}}
\author{{Dr.\ Yuting Yang\\
University of New Mexico, Department of Economics}}
\date{{April 2026}}

\begin{{document}}

\maketitle
\thispagestyle{{empty}}

\vspace{{1em}}
\begin{{abstract}}
\noindent\singlespacing
This report presents the results of a Qualtrics survey of 996 New Mexico residents evaluating 13 transportation funding policies using Best-Worst Scaling (BWS) and Likert rating methodologies. The survey employed enforced quota sampling on age, gender, household composition, race, ethnicity, and income. Key findings: (1) respondents most prefer Statewide Transportation Infrastructure Bonds, Weight-Distance Tax Increase, and Green Bonds; (2) respondents least prefer Increased Vehicle Registration Fees, Mileage-Based User Fees, and Fuel Tax Increases; (3) 91\% are open to exploring new funding methods; (4) mean road condition rating is 5.4/10. Policy preferences are broadly consistent across political parties, age groups, and racial/ethnic groups, with modest heterogeneity.
\end{{abstract}}

\vspace{{0.5em}}
\noindent\textbf{{Keywords:}} transportation policy, Best-Worst Scaling, survey analysis, New Mexico, infrastructure funding

\newpage
\setcounter{{page}}{{1}}
\onehalfspacing
\tableofcontents
\newpage

%% ================================================================
\section*{{Executive Summary}}
\addcontentsline{{toc}}{{section}}{{Executive Summary}}
%% ================================================================

This report analyzes 996 survey responses collected between January and April 2026. The survey evaluates public preferences for 13 transportation funding policies in New Mexico using two complementary methods: Best-Worst Scaling (BWS) and 5-point Likert support ratings.

\vspace{{0.5em}}
\noindent\textbf{{Most Preferred Policies (BWS):}}
\begin{{itemize}}[nosep]
    \item Statewide Transportation Infrastructure Bonds (score: $+1.19$)
    \item Weight-Distance Tax Increase (score: $+0.93$)
    \item Green Bonds for Transportation (score: $+0.93$)
\end{{itemize}}

\vspace{{0.5em}}
\noindent\textbf{{Least Preferred Policies (BWS):}}
\begin{{itemize}}[nosep]
    \item Increased Vehicle Registration Fees (score: $-1.24$)
    \item Mileage-Based User Fee (score: $-1.16$)
    \item Fuel Tax Increase (score: $-1.14$)
\end{{itemize}}

\vspace{{0.5em}}
\noindent\textbf{{Key Takeaways:}}
\begin{{itemize}}[nosep]
    \item 91\% of respondents are open to exploring new funding methods.
    \item Only 25\% knew New Mexico's current gas and diesel tax rates.
    \item Mean road condition rating: 5.4 out of 10 (moderate dissatisfaction).
    \item BWS and Likert rankings are highly consistent, strengthening confidence in the preference ordering.
    \item Gender and Hispanic ethnicity quotas slightly exceeded the $\pm10$ percentage point flexibility band.
\end{{itemize}}

\newpage
%% ================================================================
\section{{Introduction}}
%% ================================================================

\subsection{{Background and Objectives}}

New Mexico's transportation infrastructure faces two interrelated funding challenges. On the cost side, infrastructure expenses are rising due to inflation, higher material prices, and climate-related impacts, while growing demands remain only partially addressed by current funding sources. On the revenue side, traditional funding---primarily gasoline and diesel taxes---is declining because improved vehicle fuel efficiency and increased electric vehicle (EV) adoption mean fewer gallons of fuel purchased per mile driven. Since EV owners pay no gasoline tax at all, the shift toward electrification creates a growing class of road users who contribute nothing to fuel-tax-funded maintenance. New Mexico's gasoline tax of 17 cents per gallon has not been adjusted since 1996, and the diesel tax of 21 cents per gallon was last changed in 2004, further eroding their real value over time. Together, these forces create a structural funding gap that will widen as the vehicle fleet continues to electrify.

The purpose of this research is to help policymakers make informed decisions regarding transportation policies in New Mexico amidst these evolving conditions, by understanding public preferences for alternative funding mechanisms. The research was approved by the UNM Office of the IRB (Protocol \#2505200611).

\subsection{{Survey Design}}

The New Mexico Transportation Policy Survey was administered online via Qualtrics between January and April 2026. Eligibility was restricted to current residents of New Mexico aged 18 or older. The survey consists of five blocks:

\begin{{enumerate}}[nosep]
    \item \textbf{{Socio-demographics}} (11 questions): age, gender, education, income, household composition, ZIP code, ethnicity, race, transportation mode, political party, and EV ownership plans.
    \item \textbf{{Awareness}} (5 questions): knowledge of current funding sources, tax rates, openness to alternatives, and perceived road conditions.
    \item \textbf{{Best-Worst Scaling}} (13 choice sets + 1 attention check): respondents evaluate 13 transportation policies in a Balanced Incomplete Block Design (BIBD), selecting the most and least preferred policy from each set of four.
    \item \textbf{{Likert policy support}} (13 ratings + 1 attention check): each policy rated on a 5-point scale from ``Strongly Oppose'' to ``Strongly Support.''
    \item \textbf{{Follow-up}} (5 questions): confidence, clarity, behavioral intent, satisfaction with NMDOT, and open-ended feedback.
\end{{enumerate}}

The 13 policies evaluated span four categories: tax-based mechanisms (Fuel Tax Increase, Carbon Offset Fuel Tax, Weight-Distance Tax Increase), fee-based mechanisms (Emission-Based Registration Fees, Increased Registration Fees, EV Registration Fees, Mileage-Based User Fee, Electricity Tax for EVs, Express Toll Lanes, Delivery Surcharge), bond instruments (Statewide Infrastructure Bonds, Green Bonds), and incentive programs (Clean Car Income Tax Credit). A cheap-talk script was included before the BWS section to mitigate hypothetical bias.

\subsection{{Data Quality \& Sample Validation}}

A total of 996 complete responses were collected. The following quality checks were applied:

\begin{{table}}[H]
\centering
\caption{{Data quality checks}}
\label{{tab:quality}}
\small
\begin{{tabular}}{{lrl}}
\toprule
\textbf{{Check}} & \textbf{{Count}} & \textbf{{Notes}} \\
\midrule
Total responses & 996 & \\
Unfinished & 0 & All complete \\
Duplicate respondents & 0 & No duplicates flagged \\
BWS attention check failures & 0 & Q\_b\_AC: select indicated options \\
Likert attention check failures & 0 & Q\_L\_AC: select ``Strongly oppose'' \\
Speeders ($<1/3$ median duration) & 1 & Median duration: 1,010 sec \\
Non-NM ZIP codes & 5 & 0.5\% of sample \\
\midrule
\textbf{{Clean sample}} & \textbf{{995}} & \textbf{{Pass all checks}} \\
\bottomrule
\end{{tabular}}
\end{{table}}

The single speeder completed the survey in under 337 seconds (one-third of the median completion time of approximately 17 minutes). Respondent ZIP codes were validated against the NM ZIP code reference list supplemented by the NM prefix range (87xxx--88xxx). A total of 991 of 996 respondents (99.5\%) provided valid NM ZIP codes spanning 135 unique areas. Only 5 responses came from out-of-state ZIPs: El Paso TX, Fountain Inn SC, Tampa FL, Davenport IA, and Boise ID.

\subsection{{Quota Compliance}}

The survey employed enforced quota sampling with $\pm 10$ percentage point flexibility on age, gender, household composition, race, ethnicity, and income. Two quotas exceeded the flexibility band:

\begin{{itemize}}[nosep]
    \item \textbf{{Gender:}} Female respondents are over-represented at 62.9\% (target: 52\%), males under-represented at 36.6\% (target: 48\%).
    \item \textbf{{Ethnicity (soft):}} Hispanic respondents are under-represented at 34.4\% (target: 48\%), a deviation of $-13.6$ percentage points.
\end{{itemize}}

All other quotas (age, children, race, income) fall within the acceptable range. Post-stratification weighting may be warranted for analyses where gender or ethnic balance is critical.

{quota_table}

%% ================================================================
\section{{Sample Demographics}}
%% ================================================================

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_demographics.png}}
    \caption{{Distribution of key demographic variables ($N=996$)}}
    \label{{fig:demographics}}
\end{{figure}}

%% ================================================================
\section{{Geographic Distribution}}
%% ================================================================

Geographic distribution is based on respondents' self-reported 5-digit ZIP codes (Q\_D\_6), matched to Census ZCTA boundaries. Of 996 respondents, 991 (99.5\%) provided valid NM ZIP codes spanning 135 unique ZIP code areas.

\begin{{figure}}[H]
    \centering
    \includegraphics[width=0.75\textwidth]{{{abs_out}/fig_response_map.png}}
    \caption{{Response density by ZIP code (ZCTA choropleth)}}
    \label{{fig:map}}
\end{{figure}}

Responses cluster around Albuquerque (Bernalillo County), Las Cruces (Do\~{{n}}a Ana County), Santa Fe, and Rio Rancho.

%% ================================================================
\section{{Awareness \& Current Knowledge}}
%% ================================================================

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_awareness.png}}
    \caption{{Awareness questions (left) and road condition rating distribution (right)}}
    \label{{fig:awareness}}
\end{{figure}}

Key findings:
\begin{{itemize}}[nosep]
    \item 59\% were aware that gas/diesel taxes and registration fees are the primary funding sources.
    \item Only 25\% knew NM's specific tax rates (17 cents/gal gas, 21 cents/gal diesel, unchanged since 1996/2004).
    \item 91\% are open to exploring new funding methods---a strong mandate for policy innovation.
    \item Only 11\% could name specific alternative funding methods.
    \item Road condition rating averages 5.4/10, indicating moderate dissatisfaction.
\end{{itemize}}

%% ================================================================
\section{{Best-Worst Scaling (BWS) Analysis}}
%% ================================================================

Respondents evaluated 13 transportation policies through 13 choice sets (Balanced Incomplete Block Design). In each set, 4 policies were shown and respondents selected the most and least preferred. Each policy appeared in exactly 4 choice sets. The BWS score $= \text{{count(best)}} - \text{{count(worst)}}$ for each respondent-policy pair, ranging from $-4$ to $+4$.

{make_table(bws_df, ["Policy", "Mean BWS Score", "Std Dev", "Best %", "Worst %"],
            col_format="lcccc", font_size="small",
            caption="BWS scores for 13 transportation policies (sorted by mean score)",
            label="tab:bws", resizebox=True)}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=0.85\textwidth]{{{abs_out}/fig_bws_scores.png}}
    \caption{{Mean BWS scores by policy (blue = net preferred, red = net averse)}}
    \label{{fig:bws}}
\end{{figure}}

The three most preferred policies share a common feature: they do not directly increase costs for individual drivers in a visible, per-transaction way. Infrastructure Bonds ($+1.19$) and Green Bonds ($+0.93$) spread costs across future budgets, while Weight-Distance Tax ($+0.93$) targets heavy commercial vehicles rather than personal car owners.

The least preferred policies---Increased Registration Fees ($-1.24$), Mileage-Based User Fee ($-1.16$), and Fuel Tax Increase ($-1.14$)---all represent direct, visible costs on everyday drivers. This suggests respondents prefer policies that are either deferred (bonds), targeted at commercial users, or framed as incentives rather than fees.

%% ================================================================
\section{{Likert Policy Support Ratings}}
%% ================================================================

Each of the 13 policies was also evaluated on a 5-point Likert scale (1 = Strongly Oppose to 5 = Strongly Support). The table below reports mean support, standard deviation, and the share of respondents rating each policy 4 or 5 (``Support \%'') or 1 or 2 (``Oppose \%'').

{likert_table}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_likert_diverging.png}}
    \caption{{Diverging stacked bar chart of Likert support ratings}}
    \label{{fig:likert_div}}
\end{{figure}}

The BWS and Likert rankings are highly consistent. The top 3 policies by BWS (Infrastructure Bonds, Weight-Distance Tax, Green Bonds) are also the top 3 by mean Likert rating. Similarly, the bottom 3 by BWS are the bottom 3 by Likert. This convergence across methods strengthens confidence in the preference ordering.

%% ================================================================
\section{{Heterogeneity by Demographics}}
%% ================================================================

This section examines how policy preferences vary across six demographic dimensions. For each group, we present the BWS scores as a grouped bar chart (positive = preferred, negative = averse) and the Likert support as a heatmap (centered at 3; blue = support, red = oppose).

\subsection{{By Ethnicity}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_Q_D_7.png}}
    \caption{{Mean BWS score by ethnicity}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_Q_D_7.png}}
    \caption{{Mean Likert support by ethnicity}}
\end{{figure}}

Hispanic and Non-Hispanic respondents agree on the overall ranking: Infrastructure Bonds is the most preferred policy for both groups ($+1.23$ and $+1.15$, respectively), and Increased Registration Fees is the least preferred ($-1.33$ and $-1.20$). The largest cross-group difference appears in EV Registration Fees, where Non-Hispanic respondents are notably more supportive ($+0.72$) than Hispanic respondents ($+0.53$). Hispanic respondents show slightly stronger aversion to direct fee increases (Increased Reg.\ Fees: $-1.33$ vs.\ $-1.20$), consistent with income-sensitivity patterns given the lower median income among Hispanic households in NM.

\subsection{{By Race}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_race_simple.png}}
    \caption{{Mean BWS score by race}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_race_simple.png}}
    \caption{{Mean Likert support by race}}
\end{{figure}}

The most striking racial difference is in Green Bonds: Black respondents rank it as their top policy ($+1.55$), far above any other group (Asian: $+0.53$, White: $+0.75$). This 1.02-point spread is the largest cross-group difference in the entire analysis. AI/AN respondents most prefer Infrastructure Bonds ($+1.33$) and show the strongest aversion to Mileage-Based User Fees ($-1.31$), possibly reflecting concerns about the long driving distances typical in rural tribal communities. Asian respondents uniquely favor Weight-Distance Tax as their top policy ($+1.14$) and show the least opposition to Express Toll Lanes ($-0.22$ vs.\ the sample average of $-0.50$). White respondents track closest to the overall sample means, consistent with their majority representation (75\%).

\subsection{{By Age Group}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_age_grp.png}}
    \caption{{Mean BWS score by age group}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_age_grp.png}}
    \caption{{Mean Likert support by age group}}
\end{{figure}}

Age group produces the smallest heterogeneity of any demographic dimension, with cross-group spreads under 0.35 points for all policies. All three age groups rank Infrastructure Bonds first. The main difference is in the least preferred policy: younger respondents (18--34) most dislike Increased Registration Fees ($-1.42$), while older respondents (55+) most dislike Mileage-Based User Fees ($-1.17$). Younger respondents also show somewhat higher support for Clean Car Tax Credit ($+0.89$ vs.\ $+0.62$ for 35--54), consistent with greater EV interest among younger cohorts.

\subsection{{By Education}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_edu_grp.png}}
    \caption{{Mean BWS score by education level}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_edu_grp.png}}
    \caption{{Mean Likert support by education level}}
\end{{figure}}

Education shows moderate heterogeneity. All groups rank Infrastructure Bonds near the top, but Bachelor's degree holders are a notable exception: they rank Green Bonds as their top policy ($+0.97$), slightly above Infrastructure Bonds ($+0.94$). The largest education-based spread is in Weight-Distance Tax, where HS-or-less respondents are most supportive ($+1.08$) and Bachelor's holders least ($+0.67$). Graduate degree holders show the strongest support for EV Electricity Tax in the Likert ratings ($3.79$ vs.\ $3.45$ for HS-or-less), suggesting higher-educated respondents are more receptive to EV-specific policies.

\subsection{{By Household Income}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_income_grp.png}}
    \caption{{Mean BWS score by household income}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_income_grp.png}}
    \caption{{Mean Likert support by household income}}
\end{{figure}}

Income produces a clear gradient in EV-related policies. Higher-income households (\$150k+) rank EV Electricity Tax as their top policy ($+1.17$), while lower-income households ($<$\$35k) rank it much lower ($+0.67$)---a 0.50-point spread. Similarly, EV Registration Fees support rises with income (\$150k+: $+0.97$; $<$\$35k: $+0.49$). This likely reflects that higher-income households are more likely to own EVs and view EV-specific taxes as equitable. Conversely, lower-income households show stronger preference for Infrastructure Bonds ($+1.27$) and greater aversion to Increased Registration Fees ($-1.29$ vs.\ $-1.44$ for \$150k+), consistent with cost sensitivity to direct fees.

\subsection{{By Political Party}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_bws_bar_by_Q_D_10.png}}
    \caption{{Mean BWS score by political party}}
\end{{figure}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_heatmap_likert_by_Q_D_10.png}}
    \caption{{Mean Likert support by political party}}
\end{{figure}}

Political party produces the largest heterogeneity of any demographic on one policy: Carbon Offset Fuel Tax. Republicans strongly oppose it ($-0.67$) while Democrats are near-neutral ($-0.45$) and ``Others'' mildly favor it ($+0.27$)---a 0.94-point spread. Despite this, the overall ranking is remarkably bipartisan: Infrastructure Bonds is the top policy for Democrats ($+1.22$), Republicans ($+1.20$), and Independents ($+1.16$). Increased Registration Fees is the bottom policy for Democrats ($-1.28$), Independents ($-1.29$), and Others ($-1.50$), while Republicans most dislike Fuel Tax Increase ($-1.22$). Likert ratings confirm broad consensus: Infrastructure Bonds receives the highest mean support across all five party groups, ranging from 3.27 (Others) to 3.73 (Republican).

%% ================================================================
\section{{Survey Quality \& Follow-Up}}
%% ================================================================

Four follow-up questions assessed respondent confidence, survey clarity, behavioral intent, and satisfaction with NMDOT, each on a 1--5 scale.

{make_table(fu_df, ["Question", "Mean", "Median", "Std", "N"],
            col_format="lcccc", font_size="small",
            caption="Follow-up question summary statistics",
            label="tab:followup")}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_followup.png}}
    \caption{{Distribution of follow-up responses (1--5 scale)}}
    \label{{fig:followup}}
\end{{figure}}

Respondents expressed high confidence in their answers (mean $= 4.35/5$) and found the survey statements clear (mean $= 4.35/5$). The likelihood to support policies in real life is moderate (mean $= 3.77$), suggesting some hypothetical bias but generally credible stated preferences. Satisfaction with NMDOT's consideration of public opinion is moderate (mean $= 3.85$), indicating room for improved public engagement.

%% ================================================================
\section{{Open-Ended Feedback \& Sentiment Analysis}}
%% ================================================================

Q\_F\_5 invited respondents to share thoughts, concerns, or ideas about transportation policies in New Mexico. Sentiment analysis was performed using TextBlob, which assigns each response a polarity score ($-1$ = very negative, $+1$ = very positive) and a subjectivity score ($0$ = objective, $1$ = subjective).

{make_table(sent_sum, ["Metric", "Value"], col_format="lc", font_size="small",
            caption="Sentiment analysis summary", label="tab:sentiment")}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=\textwidth]{{{abs_out}/fig_sentiment.png}}
    \caption{{Sentiment distribution, polarity histogram, and polarity vs.\ subjectivity}}
    \label{{fig:sentiment}}
\end{{figure}}

\subsection{{Most Common Words in Feedback}}

\begin{{figure}}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{{{abs_out}/fig_word_freq.png}}
    \caption{{Top 30 most frequent words in open-ended feedback (stop words removed)}}
    \label{{fig:wordfreq}}
\end{{figure}}

\subsection{{Sample Responses}}

"""
    # Add sample positive/negative responses
    if os.path.exists(f"{OUT}/sentiment_top_positive.csv"):
        pos = pd.read_csv(f"{OUT}/sentiment_top_positive.csv")
        tex += r"\noindent\textbf{Most positive responses:}" + "\n"
        tex += r"\begin{itemize}[nosep]" + "\n"
        for _, row in pos.head(5).iterrows():
            text = esc(str(row["text"])[:200])
            tex += f"    \\item \\textit{{``{text}''}} (polarity: {row['polarity']:+.2f})\n"
        tex += r"\end{itemize}" + "\n\n"

    if os.path.exists(f"{OUT}/sentiment_top_negative.csv"):
        neg = pd.read_csv(f"{OUT}/sentiment_top_negative.csv")
        tex += r"\noindent\textbf{Most negative responses:}" + "\n"
        tex += r"\begin{itemize}[nosep]" + "\n"
        for _, row in neg.head(5).iterrows():
            text = esc(str(row["text"])[:200])
            tex += f"    \\item \\textit{{``{text}''}} (polarity: {row['polarity']:+.2f})\n"
        tex += r"\end{itemize}" + "\n\n"

    tex += r"""
\end{document}
"""
    return tex


def main():
    print("Building LaTeX document...")
    tex_content = build_tex()

    with open(TEX_PATH, "w") as f:
        f.write(tex_content)
    print(f"  TeX saved to {TEX_PATH}")

    # Compile twice for TOC
    for i in range(2):
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode",
             "-output-directory", OUT,
             TEX_PATH],
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0 and i == 1:
            print("LaTeX compilation errors:")
            # Print only error lines
            for line in result.stdout.split("\n"):
                if line.startswith("!") or "Error" in line:
                    print(f"  {line}")

    if os.path.exists(PDF_PATH):
        size_mb = os.path.getsize(PDF_PATH) / 1024 / 1024
        print(f"  PDF saved to {PDF_PATH} ({size_mb:.1f} MB)")
    else:
        print("  PDF compilation failed. Check .log file.")


if __name__ == "__main__":
    main()

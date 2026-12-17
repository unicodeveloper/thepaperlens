"""Passage-level assessments recorded after comparison with the PDFs, 17 December 2026.
Keys combine catalogue ID and Crossref deposit order. Page numbers are PDF pages.
"""

# Page, printed title fragment for local verification, short description of each side, optional title match.
pairs = {
    "CA11-7": (
        16,
        "Fluid Transformers",
        "creative analogies using language models",
        "suggesting queries from notes with CoNotate",
        "10.1145/3591196.3593516",
    ),
    "EG05-43": (
        33,
        "ihow optimization",
        "iHOW feature selection",
        "student surveys and predictive analytics in higher education",
        "10.21608/jaiep.2024.386694",
    ),
    "EG09-40": (
        35,
        "Glutathione synthesis",
        "neurological regulation of glutathione synthesis",
        "iron release in ferroptosis, also cited in entry 42",
        "",
    ),
    "EG10-21": (
        4,
        "Linguistic bias",
        "linguistic bias in automated grading",
        "teachers’ views on responsibility and artificial intelligence",
        "",
    ),
    "EG11-58": (
        26,
        "Building dynamic capabilities",
        "digital transformation capabilities",
        "stakeholder engagement and new drinks",
        "",
    ),
    "ET01-184": (
        58,
        "Comparative impact assessment",
        "environmental impacts of flax versus glass composites",
        "strength of bolted carbon-fibre joints",
        "10.1016/j.cirp.2014.03.061",
    ),
    "ET01-194": (
        58,
        "Flax fibre and its composites",
        "a review of flax composites",
        "layer sequence in hybrid laminates",
        "10.1016/j.compositesb.2013.08.014",
    ),
    "ET01-197": (
        59,
        "sodium bicarbonate",
        "sodium bicarbonate in natural-fibre composites",
        "radiation effects on jute and glass composites",
        "",
    ),
    "DE11-26": (
        15,
        "privacy-preserving and federated",
        "privacy-preserving federated learning in medical imaging",
        "the PRISMA 2020 reporting guideline",
        "10.1038/s42256-020-0186-1",
    ),
    "GH03-68": (
        19,
        "sleep and work",
        "a meta-analysis of sleep and work",
        "predictors in personnel selection",
        "10.1037/apl0000169",
    ),
    "GH03-76": (
        19,
        "family conflict, burnout",
        "work–family conflict and teacher burnout",
        "antidepressant use by adolescents who use cannabis",
        "",
    ),
    "GH09-36": (
        12,
        "Biocultural diversity",
        "biocultural diversity in food systems",
        "measuring iodine in salt",
        "10.1177/156482650402500207",
    ),
    "GH12-50": (
        21,
        "Metal contamination in urban",
        "metal contamination in Hong Kong soils",
        "calcium and cadmium toxicity in tobacco",
        "",
    ),
    "IT03-53": (
        47,
        "tomato leaf diseases",
        "tomato leaf disease detection",
        "plant protein rheology, also listed on page 57",
        "10.1016/j.heliyon.2025.e42575",
    ),
    "IT03-172": (
        53,
        "fish disease detection",
        "fish disease detection",
        "plant protein rheology, also listed on page 57",
        "10.1016/j.procs.2025.04.551",
    ),
    "PH02-52": (
        13,
        "Predicting factors influencing",
        "prospective teachers’ plans to use STEM education",
        "capacity allocation and demand in a supply chain",
        "",
    ),
    "ES09-33": (
        20,
        "physical activity and depressive",
        "physical activity and depressive symptoms in the fifth COVID-19 wave",
        "an occupational health intervention for teachers",
        "",
    ),
    "UG12-116": (
        34,
        "Followers’ PsyCap",
        "followers’ psychological capital and job performance",
        "social relationships and work engagement, also listed on page 30",
        "10.1177/21582440231201702",
    ),
}
# Label, PDF page, summary. No verdict on a whole paper or the people involved.
notes = {
    "JP02": [
        (
            "reproduced",
            12,
            "The three public CSVs give median update intervals of 22.3, 68.0 and 23.8 hours for Codex, Copilot and Claude. Grouping by repository and file reproduces all three effect sizes.",
        ),
        (
            "clarify",
            12,
            "The manuscript gives p < 0.001 for all three pairs. For Codex versus Claude we get p ≈ 0.0105 with a two-sided Mann–Whitney test. It remains below 0.05. Check grouping, filters and which run supplied the text. The notebook reloads the CSVs after its dummy example.",
        ),
    ],
    "UG06": [
        (
            "correct",
            5,
            "The 36 health workers are reported as 53% (20/36) and 47% (16/36). The counts give 55.56% and 44.44%. Counts of 19 and 17 would give the printed percentages. Check which figures should change. The 48 focus group participants are separate.",
        )
    ],
    "PK01": [
        (
            "clarify",
            3,
            "Pages 3–4 describe a protocol with simulated results. The abstract and the consent statement in §2.11 use completed-study language. Labelling the simulation in the abstract would make this clearer. We excluded these figures as evidence about real participants.",
        ),
        (
            "clarify",
            8,
            "In the simulated Table 2 the six city means, each for 300 students, average to PKR 106,800 in monthly family income. The table gives PKR 106,100. Check the total or state any different weighting.",
        ),
    ],
    "PK02": [
        (
            "context",
            8,
            "Pages 3 and 8 specify a simulated fish population and forecast results. We excluded these figures as evidence of observations on live fish.",
        )
    ],
    "PK03": [
        (
            "correct",
            2,
            "The manuscript calls 30 April 2025 the first posting. NCT06963957 gives that date for the submission meeting quality criteria. The first public posting was 9 May. Both precede the recorded 20 June start. The timing still supports prospective registration.",
        ),
        (
            "reproduced",
            1,
            "The registration and manuscript agree on 44 participants and the diagnostic reasoning outcome. The registry had no results to compare.",
        ),
    ],
    "CN02": [
        (
            "correct",
            35,
            "The manuscript gives 62.99% (80/189) for replication packages and repeats the percentage on page 36. The fraction gives 42.33%. A denominator of 127 would fit 62.99%. Check the eligible set before changing either number.",
        )
    ],
    "IT04": [
        (
            "clarify",
            15,
            "The manuscript gives 85% for 60 out of 70 in §6.2.3 and 14% for 9 out of 70 on page 16. These give 85.71% and 12.86%. Truncation could explain the first. Check the counts in each category.",
        )
    ],
    "US03": [
        (
            "clarify",
            11,
            "For t(200) = 1.90 the usual two-sided calculation gives p ≈ 0.0589. The manuscript gives 0.057. Check unrounded estimates, degrees of freedom and the test used. Both exceed 0.05.",
        )
    ],
    "DE03": [
        (
            "clarify",
            32,
            "For χ²(2) = 0.01 the upper tail is 0.9950. The article gives 0.992. Truncation of the statistic could explain the small difference. Both exceed 0.05.",
        )
    ],
    "NL04": [
        (
            "clarify",
            12,
            "F(2, 64) = 1.19 gives an upper-tail probability of 0.3109. The article gives 0.30. Check unrounded output and the rounding rule. Both exceed 0.05.",
        )
    ],
    "GH07": [
        (
            "clarify",
            13,
            "Reference 107, listed on page 44, has a 2024 retraction notice. The discussion of carbon nanotubes also cites 108 or 109. Check whether those other sources independently support the descriptions. The notice concerns the cited work alone.",
        )
    ],
    "DE12": [
        (
            "context",
            0,
            "In HMM_main.py the test branch randomly selects diseases before overwriting the selection with a fixed disease. This is not evidence of generated patient measurements. See lines 386–391.",
        )
    ],
    "FR03": [
        (
            "context",
            0,
            "The Figure S4 script sets a seed and adds plotting jitter. This cannot establish that any experimental observations were generated.",
        )
    ],
    "AR02": [
        (
            "context",
            0,
            "The library uses random draws in simulated annealing and tests. These draws serve the algorithm and its tests.",
        )
    ],
}
extra = {
    "PK03": {"Registration": "https://clinicaltrials.gov/study/NCT06963957"},
    "JP02": {
        "Recalculation": "https://github.com/unicodeveloper/the-paper-lens/blob/main/international/REPORT.md#update-intervals-in-agent-readmes"
    },
    "GH07": {"Retraction notice": "https://doi.org/10.1155/2024/9812157"},
}

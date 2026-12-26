#set page(
  paper: "a1",
  flipped: true,
  margin: (x: 1.5cm, y: 1.5cm),
  fill: rgb("#070d18"),
)
#set text(
  fill: rgb("#f8fafc"),
  size: 11pt,
  font: "Liberation Sans",
)

#let card(title: "", badge: "", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"), stroke-color: rgb("#334155"), body) = {
  block(
    fill: rgb("#0f172a").lighten(10%),
    stroke: 1.5pt + stroke-color,
    radius: 10pt,
    inset: 14pt,
    width: 100%,
    [
      #if title != "" or badge != "" [
        #grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          [#text(weight: "bold", size: 14pt, fill: rgb("#38bdf8"))[#title]],
          [
            #if badge != "" [
              #box(
                fill: badge-color,
                inset: (x: 10pt, y: 4pt),
                radius: 12pt,
                text(size: 9pt, weight: "bold", fill: badge-text-color)[#badge]
              )
            ]
          ]
        )
        #v(6pt)
        #line(length: 100%, stroke: 0.5pt + rgb("#334155"))
        #v(6pt)
      ]
      #body
    ]
  )
}

#let stat-card(num: "", label: "") = {
  block(
    fill: rgb("#1e293b").lighten(10%),
    stroke: 1.5pt + rgb("#38bdf8").transparentize(50%),
    radius: 8pt,
    inset: (x: 14pt, y: 10pt),
    width: 100%,
    align(center)[
      #text(fill: rgb("#38bdf8"), size: 28pt, weight: "black")[#num] \
      #v(2pt)
      #text(fill: rgb("#94a3b8"), size: 9pt, weight: "bold")[#upper(label)]
    ]
  )
}

// HEADER BANNER
#block(
  fill: gradient.linear(rgb("#0b192c"), rgb("#1e1b4b"), rgb("#062c21"), angle: 135deg),
  stroke: 2pt + rgb("#38bdf8").transparentize(40%),
  radius: 12pt,
  inset: 16pt,
  width: 100%,
  [
    #grid(
      columns: (1fr, auto, auto),
      gutter: 16pt,
      align: (left + horizon, right + horizon, right + horizon),
      [
        #text(size: 28pt, weight: "black", fill: rgb("#ffffff"))[Tempe Urban Heat Equity & Resilient Cooling Decision-Support Framework] \
        #v(4pt)
        #text(size: 14pt, weight: "medium", fill: rgb("#94a3b8"))[Multi-Sensor Geospatial Analytics, Data Quality Auditing, and Botanical Interventions for Municipal Climate Action]
      ],
      [
        #text(size: 13pt, weight: "bold", fill: rgb("#38bdf8"))[Filsan Musa · Joseph 'Joop' Stark · Quynh Nguyen · Vaishnavi Anish Kanse] \
        #v(4pt)
        #text(size: 11pt, fill: rgb("#cbd5e1"))[Data4Good 2026 · In Collaboration with City of Tempe Sustainability & Resilience Office]
      ],
      [
        #block(
          fill: rgb("#0f172a"),
          stroke: 1pt + rgb("#38bdf8").transparentize(40%),
          radius: 8pt,
          inset: 6pt,
          align(center)[
            #block(fill: white, inset: 3pt, radius: 4pt)[
              #image("images/github_qr.png", width: 46pt, height: 46pt)
            ]
            #v(2pt)
            #text(size: 7.5pt, weight: "bold", fill: rgb("#38bdf8"))[GitHub Repo]
          ]
        )
      ]
    )
  ]
)

#v(10pt)

// STAT RIBBON
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  gutter: 14pt,
  stat-card(num: "143.6°F", label: "Peak Summer Daytime Surface LST"),
  stat-card(num: "+83%", label: "Stronger Cooling: Satellite NDVI vs. Street Trees"),
  stat-card(num: "41 Tracts", label: "Census Tracts Audited & Ranked"),
  stat-card(num: "0-Nodata", label: "Critical Spatial Join Defect Caught & Fixed")
)

#v(10pt)

// 3 COLUMNS
#columns(3, gutter: 16pt)[

  // ==================== COLUMN 1 ====================
  #card(title: "Business Problem Framing", badge: "IAF Domain I", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *The Tempe Heat Crisis:* Urban surface temperatures regularly exceed 140°F in unshaded asphalt corridors, intensifying cardiovascular distress, elevating power burdens, and straining municipal water infrastructure.

    - *Affected Stakeholders:* Vulnerable seniors (over 35% in mobile home communities), public transit commuters at unshaded bus stops, lower-income households facing severe electric bills, and municipal arborists managing water constraints.
    - *Scope & Boundary:* 41 municipal census tracts within the City of Tempe, Maricopa County, Arizona.
    - *Decision Improved:* Replaces blanket "tree-planting-only" mandates by matching specific tract physical and demographic constraints to 3 targeted municipal intervention tools under Tempe's Climate Action Plan.
  ]

  #v(10pt)

  #card(title: "City of Tempe Strategic Alignment", badge: "Strategic Priority · 15 Pts", badge-color: rgb("#064e3b"), badge-text-color: rgb("#a7f3d0"), stroke-color: rgb("#10b981"))[
    *Official City Council Priority:* _Sustainable Growth and Development_

    - *Primary Performance Measure 4.23 (Urban Cooling):* Directly operationalizes the NASA/ASU Heat Vulnerability Index (HVI) by coupling satellite heat exposure with demographic vulnerability.
    - *Secondary Resilience Measures:* *4.11* Tree Canopy, *4.16* Groundwater Supply, *4.22* Water Conservation, and *3.30* Age-Friendly Community.
    - *Tertiary Holistic Goals:* *1.33* Alley Quality Index, *1.02* Cardiac Arrest Survival Rate, and *5.18* Household Economic Stability.
    - *Measurable Progress Assessment:* Tract-level progress is tracked through multi-year Landsat NDVI increases, surface LST reduction, and tree sapling survival rates.
  ]

  #v(10pt)

  #card(title: "Analytics Problem Framing", badge: "IAF Domain II", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *Analytics Question:* _How can spaceborne thermal radiometry, spectral albedo, and vegetation indices be synthesized with Census demographics to build an auditable, tract-level priority index for climate intervention?_

    - *Inputs:* Landsat 9 Band 10 (thermal), Bands 2–7 (surface reflectance), City of Tempe Tree Inventory (26,000+ points), Census ACS 2017–2021 Age & Sex.
    - *Outputs:* Multi-Criteria Priority Score (0–100), ranked GIS shapefiles, and categorized municipal action plans.
    - *Success Measures:* Physical thermodynamic validity (realistic baseline temperature, negative cooling slopes) and stakeholder interpretability.
    - *Assumptions & Constraints:* 30m raster grid aggregation; street tree database reflects public right-of-way only; single morning overpass (~10:30 AM local time).
  ]

  #v(10pt)

  #card(title: "Data & The Quality Audit", badge: "IAF Domain III", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *Preparation & Calibration:* Reprojected all layers to EPSG:32612 (UTM Zone 12N). Converted Landsat 9 ST_B10 to Fahrenheit using USGS Collection 2 coefficients; derived shortwave albedo via Liang (2001).

    *The Data Quality Audit (Credibility Moment):* An initial regional OLS regression produced a spurious correlation of `R² = 0.96` with a baseline of `3.97°F` and an absurd albedo slope of `+673.23` (implying white roofs cause extreme heating).

    #v(4pt)
    #image("../output/data_cleaning_audit_comparison.png", width: 100%)
    #v(4pt)

    - *Root Cause:* Maricopa County Census layer (73 tracts) mismatched Tempe's bounding box; missing nodata tags caused `zonal_stats` to zero-pad outer areas, artificially downscaling peripheral tract means.
    - *The Fix:* Explicit nodata masking (`nodata = 0.0`) and clipping to 41 Tempe tracts restored physically verified baseline: `R² = 0.024`, intercept `138.75°F`, albedo slope `-3.94`.
  ]

  #colbreak()

  // ==================== COLUMN 2 ====================
  #card(title: "Methodology Selection", badge: "IAF Domain IV", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *Selected Approach: Multi-Criteria Decision Analysis (MCDA) + OLS Regression*

    - *Why Chosen:* High mathematical transparency, direct policy auditability, and clear sensitivity tuning aligned with Tempe City Council goals.
    - *Alternative Trade-Off Considered:* Black-box machine learning (Random Forests, Gradient Boosting) achieved marginal fit gains but introduced uninterpretable feature weights that risk policy rejection by municipal planners and community residents.
    - *Formulaic Transparency:* Min-max normalized components into an auditable 0–100 equity scale.

    #v(4pt)
    #block(
      fill: rgb("#020617"),
      stroke: 0.5pt + rgb("#38bdf8").transparentize(50%),
      radius: 6pt,
      inset: 8pt,
      width: 100%,
      text(size: 8.5pt, font: "Liberation Mono", fill: rgb("#7dd3fc"))[
        #raw("Priority_Score = (0.35*LST_norm + 0.20*Albedo_inv + 0.25*NDVI_inv + 0.20*Age65_norm) * 100")
      ]
    )
  ]

  #v(10pt)

  #card(title: "Model Development & Empirical Findings", badge: "IAF Domain V", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *Public Street Trees vs. Total Satellite Canopy:* City street tree inventory exhibits weak cooling correlation (`r = -0.12`) because it omits private yards, campus greenspaces, and parks. Total satellite canopy (NDVI) reveals an 83% stronger signal (`r = -0.22`, slope `-14.85°F` per NDVI unit). Every 0.1 NDVI increase yields an estimated *1.5°F surface cooling*.

    #v(4pt)
    #image("../output/heat_drivers_comparison.png", width: 100%)
    #v(4pt)

    *Multivariate OLS Regression (Tempe Core N = 39):*
    #block(
      fill: rgb("#020617"),
      stroke: 0.5pt + rgb("#38bdf8").transparentize(50%),
      radius: 6pt,
      inset: 8pt,
      width: 100%,
      text(size: 8.5pt, font: "Liberation Mono", fill: rgb("#7dd3fc"))[
        #raw("LST = 141.14 - 0.0015*(trees/km²) - 4.91*(albedo) - 14.85*(NDVI)  [R² = 0.063]")
      ]
    )
  ]

  #v(10pt)

  #card(title: "Spatial Risk Distribution & Priority Rankings", badge: "IAF Domain V · Results", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    #image("../output/tempe_heat_equity_3panel_map.png", width: 100%)
    #v(4pt)

    #table(
      columns: (auto, auto, auto, auto, auto, auto, 1fr),
      stroke: 0.5pt + rgb("#334155"),
      fill: (col, row) => if row == 0 { rgb("#1e293b") } else if calc.even(row) { rgb("#0f172a") } else { rgb("#1e293b").transparentize(60%) },
      align: (col, row) => if col in (2, 3, 4, 5) { center } else { left },
      inset: 5pt,
      table.header(
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[Rank],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[Tract],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[Score],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[LST],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[NDVI],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[Age 65+],
        text(size: 8pt, weight: "bold", fill: rgb("#38bdf8"))[Prescribed Municipal Strategy]
      ),
      [1], [Tract 67], text(weight: "bold", fill: rgb("#38bdf8"))[74.2], [139.5°F], [0.152], text(weight: "bold")[35.7%], [Residential Energy Equity & AC Rebates],
      [2], [Tract 72], text(weight: "bold", fill: rgb("#38bdf8"))[70.6], text(weight: "bold")[143.6°F], [0.095], [0.0%], [Cool Pavement & Transit Shade Corridor],
      [3], [Tract 19], text(weight: "bold", fill: rgb("#38bdf8"))[67.4], [140.9°F], [0.166], [16.6%], [Integrated Cool Corridor & Pedestrian Shade],
      [4], [Tract 41], text(weight: "bold", fill: rgb("#38bdf8"))[65.9], [140.4°F], [0.157], [17.5%], [Right-of-Way Shade & Urban Forestry],
      [5], [Tract 40], text(weight: "bold", fill: rgb("#38bdf8"))[64.7], [140.0°F], [0.157], [16.1%], [Integrated Cool Corridor & Street Canopy]
    )
  ]

  #colbreak()

  // ==================== COLUMN 3 ====================
  #card(title: "Botanical Microclimate Engineering", badge: "AMWUA Palette", badge-color: rgb("#064e3b"), badge-text-color: rgb("#a7f3d0"), stroke-color: rgb("#10b981"))[
    *The Desert Microclimate Paradox:* Dense, non-native trees trap daytime ground heat at night. Native Sonoran species provide _dappled daytime shade_ while enabling *nocturnal radiative heat release* into the night sky (Middel et al. 2021). Zero supplemental turf irrigation protects Groundwater (Goal 4.16).

    *Soil Phytoremediation (Haque et al. 2008, Lucero et al. 2011):* Native groundcovers like Centennial Desert Broom extract heavy metals from urban fill; Australian Saltbush boosts rhizosphere endophyte diversity to degrade excess nitrates/ammonia in stormwater runoff.

    #v(4pt)
    #grid(
      columns: (1fr, 1fr, 1fr, 1fr),
      gutter: 6pt,
      [
        #image("images/Desert-Museum-palos-verdes.jpg", width: 100%, height: 50pt, fit: "cover")
        #align(center)[#text(size: 7pt, weight: "bold", fill: rgb("#94a3b8"))[Palo Verde]]
      ],
      [
        #image("images/Velvet_mesquite.jpg", width: 100%, height: 50pt, fit: "cover")
        #align(center)[#text(size: 7pt, weight: "bold", fill: rgb("#94a3b8"))[Velvet Mesquite]]
      ],
      [
        #image("images/centennial_desert_broom.jpg", width: 100%, height: 50pt, fit: "cover")
        #align(center)[#text(size: 7pt, weight: "bold", fill: rgb("#94a3b8"))[Desert Broom]]
      ],
      [
        #image("images/australian_saltbrush.jpg", width: 100%, height: 50pt, fit: "cover")
        #align(center)[#text(size: 7pt, weight: "bold", fill: rgb("#94a3b8"))[Saltbush]]
      ]
    )
  ]

  #v(10pt)

  #card(title: "Deployment & Municipal Operations", badge: "IAF Domain VI", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    - *Targeted Operations:* Directs weatherization grants to senior-concentrated tracts (Tract 67), cool pavement coatings to asphalt corridors (Tract 72), and alley groundcover plantings (Goal 1.33) to dusty rights-of-way.
    - *Turnkey GIS Deliverables:* Published ranked planning dataset (`tempe_priority_tracts.csv`) and GIS vector layers (`.geojson`) ready for City of Tempe enterprise GIS.
    - *Human-in-the-Loop Safeguard:* Algorithmic scores flag priority tracts; municipal arborists and community residents co-design local planting plans.
  ]

  #v(10pt)

  #card(title: "Solution Life Cycle & AI Leadership", badge: "IAF Domain VII", badge-color: rgb("#312e81"), badge-text-color: rgb("#c7d2fe"))[
    *RAMP AI Leadership Framework (ramplcs.com):* Moving past passive dashboards to verified operational competency. AI diagnoses spatial vulnerabilities; human leaders drive community adoption.

    - *Life Cycle Monitoring:* Annual re-ingestion of summer Landsat scenes to monitor multi-year cooling gains and sapling survival rates.
    - *Proposed Next Step (The Missing Link):* Community listening sessions in top priority tracts (67, 72, 19) to secure public buy-in and neighborhood co-design.
    - *Retirement Triggers:* Decennial Census boundary redistricting or high-density sensor network installation triggers recalibration.
  ]

  #v(10pt)

  #card(title: "Key Take-Aways & Projected Impact", badge: "Impact · 10 Pts", badge-color: rgb("#78350f"), badge-text-color: rgb("#fde68a"), stroke-color: rgb("#f59e0b"))[
    - *Demonstrated Result:* Disproved the naive assumption that city street trees explain all cooling; proven that satellite canopy is the primary driver of thermal relief.
    - *Projected Community Benefit:* Targeted shading and cool coatings can lower surface temperatures by up to 15°F in pedestrian transit zones, cutting summer energy burdens for low-income seniors.
    - *Recognized Limitation:* Landsat satellite passes capture daytime thermal radiometry; ongoing ground-level microclimate sensing is needed to measure humidity and human comfort.
  ]

  #v(10pt)

  #card(title: "Team Learning & Professional Development", badge: "Team Growth · 10 Pts", badge-color: rgb("#831843"), badge-text-color: rgb("#fbcfe8"), stroke-color: rgb("#f43f5e"))[
    #grid(
      columns: (1fr, 1fr),
      gutter: 8pt,
      block(fill: rgb("#0f172a"), stroke: 0.5pt + rgb("#334155"), radius: 6pt, inset: 8pt)[
        #text(size: 9pt, weight: "bold", fill: rgb("#f43f5e"))[Filsan Musa] \
        #text(size: 8pt, weight: "medium", fill: rgb("#cbd5e1"))[Remote Sensing & STAC APIs] \
        #text(size: 7.5pt, fill: rgb("#94a3b8"))[Mastered Landsat 9 C2 L2 radiometric calibration, thermal conversion, and STAC querying.]
      ],
      block(fill: rgb("#0f172a"), stroke: 0.5pt + rgb("#334155"), radius: 6pt, inset: 8pt)[
        #text(size: 9pt, weight: "bold", fill: rgb("#f43f5e"))[Joseph 'Joop' Stark] \
        #text(size: 8pt, weight: "medium", fill: rgb("#cbd5e1"))[Geospatial Engineering & Auditing] \
        #text(size: 7.5pt, fill: rgb("#94a3b8"))[Caught & resolved the 0-nodata spatial join artifact; engineered reproducible GIS pipeline.]
      ],
      block(fill: rgb("#0f172a"), stroke: 0.5pt + rgb("#334155"), radius: 6pt, inset: 8pt)[
        #text(size: 9pt, weight: "bold", fill: rgb("#f43f5e"))[Quynh Nguyen] \
        #text(size: 8pt, weight: "medium", fill: rgb("#cbd5e1"))[Econometrics & MCDA Modeling] \
        #text(size: 7.5pt, fill: rgb("#94a3b8"))[Constructed multi-criteria equity weighting, OLS diagnostics, and demographic synthesis.]
      ],
      block(fill: rgb("#0f172a"), stroke: 0.5pt + rgb("#334155"), radius: 6pt, inset: 8pt)[
        #text(size: 9pt, weight: "bold", fill: rgb("#f43f5e"))[Vaishnavi Anish Kanse] \
        #text(size: 8pt, weight: "medium", fill: rgb("#cbd5e1"))[AI Leadership & Policy Translation] \
        #text(size: 7.5pt, fill: rgb("#94a3b8"))[Integrated RAMP AI Leadership framework, municipal stakeholder alignment, and botanical ecology.]
      ]
    )
  ]

]

#v(8pt)
#align(center)[
  #text(size: 8pt, fill: rgb("#64748b"))[Data4Good 2026 Initiative · Built with Quarto, Python, Rasterio & GeoPandas · Open Source & Licensed for Municipal Reuse under MIT License]
]

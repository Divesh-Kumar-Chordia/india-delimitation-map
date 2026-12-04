<p align="center">
  <img src="docs/art/banner.svg" alt="543 → 824 Lok Sabha seats, drawn as a mosaic of all 824 projected seats" width="100%">
</p>

<h1 align="center">India Seat Atlas · Delimitation 2026</h1>

<p align="center">
  <b>What could India's 824 Lok Sabha seats and 6,216 Assembly seats look like after the 2026 delimitation?</b><br>
  Every seat on this map was carved from Census 2011 villages: equal in population, all in one piece, and clickable.
</p>

<p align="center">
  <a href="https://divesh-kumar-chordia.github.io/india-delimitation-map/"><b>▶ Open the live map</b></a> ·
  <a href="#-a-tour-of-the-site">Tour</a> ·
  <a href="#-how-the-seats-are-carved">Method</a> ·
  <a href="#-the-rules-it-follows">Rules</a> ·
  <a href="#-rebuild-it-yourself">Rebuild</a> ·
  <a href="#-credits-and-licence">Credits</a>
</p>

<p align="center">
  <img alt="824 MP seats" src="https://img.shields.io/badge/MP_seats-543_→_824-ff6a43?style=flat-square">
  <img alt="6216 MLA seats" src="https://img.shields.io/badge/MLA_seats-4,123_→_6,216-ff6a43?style=flat-square">
  <img alt="Census 2011" src="https://img.shields.io/badge/data-Census_2011-4e79a7?style=flat-square">
  <img alt="No build step" src="https://img.shields.io/badge/build-none,_static_HTML-59a14f?style=flat-square">
  <img alt="Dark mode" src="https://img.shields.io/badge/dark_mode-yes-454545?style=flat-square">
</p>

> [!IMPORTANT]
> **This is a projection, not an official map.** Parliament passed the delimitation Bills on 1 and 3 December 2026. They still need ratification by the states, and no Delimitation Commission has drawn real boundaries yet. Seat names and the specific seats reserved for women are illustrative.

---

## Contents

1. [The idea in one picture](#-the-idea-in-one-picture)
2. [A tour of the site](#-a-tour-of-the-site)
   - [Seat map](#1--the-seat-map) · [Reserved seats](#2--sc-st-and-womens-seats) · [Click a seat](#3--click-any-seat) · [Colour by anything](#4--colour-by-anything) · [States table](#5--the-states-table) · [Region shift](#6--region-shift) · [Region map](#7--the-region-map) · [Light mode](#8--light-mode-too)
3. [The rules it follows](#-the-rules-it-follows)
4. [How the seats are carved](#-how-the-seats-are-carved)
5. [Numbers worth knowing](#-numbers-worth-knowing)
6. [What this is not](#-what-this-is-not)
7. [Repository layout](#-repository-layout)
8. [Rebuild it yourself](#-rebuild-it-yourself)
9. [Credits and licence](#-credits-and-licence)

---

## 🧭 The idea in one picture

The 2026 Bills grow every state's Lok Sabha seats by half and freeze the shares between states. **So no state gains or loses against another.** What changes is *inside* each state: the old seats were drawn on Census 2001, and populations have moved since. Redrawn on 2011 figures, fast-growing cities and districts take a bigger slice of their state's seats. Slower-growing hills and rural belts take a smaller one.

<p align="center">
  <img src="docs/art/telangana_morph.svg" alt="Animated: Telangana's 17 seats from 2008 fade into the 26 projected seats" width="640">
  <br><sub>Telangana, animated: 17 seats from 2008 fade into 26 projected ones. The Hyderabad metro's slice grows from 19.5% to 26.4%.</sub>
</p>

<p align="center">
  <img src="docs/art/seats_by_state.svg" alt="Bar chart of Lok Sabha seats per state, now and after the Bill" width="100%">
</p>

---

## 🗺 A tour of the site

The site is one page with four sections: **Seat map**, **States**, **Region shift** and **Region map**. All of it works for a single state or for **All India**, in light and dark mode.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/screens/light-hero.png">
    <img src="docs/screens/dark-hero.png" alt="Opening view of the site with headline numbers" width="100%">
  </picture>
  <br><sub>The opening view. The screenshot follows your GitHub theme: dark or light.</sub>
</p>

### 1 · The seat map

Switch between **Before (2008)** and **After (projected)**, and between **MP seats** and **MLA seats**. Pick a state or All India, zoom in, and search for any seat by name. Neighbouring seats always get different colours, so every seat stands out, even the tiny ones around Delhi, Kolkata and Mumbai.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/screens/light-india-mp-seats.png">
    <img src="docs/screens/dark-india-mp-seats.png" alt="All-India map of the 824 projected MP seats" width="100%">
  </picture>
  <br><sub>All 824 projected Lok Sabha seats.</sub>
</p>

### 2 · SC, ST and women's seats

Colour the map by reservation. SC and ST seats go where those communities are the largest share of the people, as the Constitution requires. Switch to **Before + SC/ST** to compare with the seats reserved in 2008.

<table>
<tr>
<td width="50%"><img src="docs/screens/dark-india-mp-scst.png" alt="Projected SC and ST MP seats across India"><br><sub><b>After:</b> 137 SC and 80 ST MP seats.</sub></td>
<td width="50%"><img src="docs/screens/dark-india-mp-2008-scst.png" alt="2008 SC and ST MP seats across India"><br><sub><b>Before:</b> the 84 SC and 47 ST seats of 2008.</sub></td>
</tr>
</table>

The **women's seats** view applies the 106th Amendment: one-third of seats, including one-third of SC and ST seats. The real choice will rotate from election to election, so the map spreads one illustrative set evenly through each state.

<p align="center">
  <img src="docs/art/reservation_waffle.svg" alt="Waffle chart: 824 squares, coloured by general, SC and ST, with one-third of each reserved for women" width="100%">
</p>

<table>
<tr>
<td width="50%"><img src="docs/screens/dark-india-mp-women.png" alt="Women-reserved MP seats across India"><br><sub>Women's MP seats, by category.</sub></td>
<td width="50%"><img src="docs/screens/dark-india-mla-women.png" alt="Women-reserved MLA seats across India"><br><sub>And all 6,216 MLA seats the same way.</sub></td>
</tr>
</table>

### 3 · Click any seat

Every seat opens a panel with its Census 2011 profile: population, SC and ST share, literacy, sex ratio, how urban it is, and estimated religion shares. It also shows **where the seat came from**: which old seats its people lived in, and in what share.

<table>
<tr>
<td width="50%"><img src="docs/screens/dark-up-mla-panel.png" alt="Uttar Pradesh MLA map with a seat's detail panel open"><br><sub>Uttar Pradesh: one of 600 projected MLA seats, with its old-seat history.</sub></td>
<td width="50%"><img src="docs/screens/dark-ka-mla-panel.png" alt="Karnataka MLA map with a seat's detail panel open"><br><sub>Karnataka: Bengaluru's crowded seats up close.</sub></td>
</tr>
</table>

MLA seats always sit wholly inside one MP seat. Here is one real example from the data, drawn to scale:

<p align="center">
  <img src="docs/art/nesting.svg" alt="The projected Kunda MP seat in Uttar Pradesh and its five MLA seats" width="100%">
</p>

### 4 · Colour by anything

The **Colour** menu turns the seat map into a choropleth: SC share, ST share, Muslim share, literacy, urban share, or **size against the state average**. The last one shows how close each seat comes to equal population.

<table>
<tr>
<td width="50%"><img src="docs/screens/dark-bihar-mp-muslim.png" alt="Bihar MP seats coloured by Muslim share"><br><sub>Bihar by Muslim share: Seemanchal stands out in the north-east.</sub></td>
<td width="50%"><img src="docs/screens/dark-tn-mp-literacy.png" alt="Tamil Nadu MP seats coloured by literacy"><br><sub>Tamil Nadu by literacy.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screens/dark-up-mla-scst.png" alt="Uttar Pradesh MLA seats with SC and ST reservation"><br><sub>UP's projected SC/ST MLA seats.</sub></td>
<td width="50%"><img src="docs/screens/dark-india-mla-size.png" alt="All-India MLA seats coloured by size against state average"><br><sub>Every MLA seat against its state's average. Mostly grey means mostly within ±2%.</sub></td>
</tr>
</table>

### 5 · The states table

Seats now and after, people per seat, the range of seat sizes, MLA seats per MP seat, and SC/ST seats, for all 36 states and union territories.

<p align="center"><img src="docs/screens/dark-states-table.png" alt="Table of states with seat counts and seat sizes" width="100%"></p>

### 6 · Region shift

Each large state is split into its familiar regions: Purvanchal, Vidarbha, Seemanchal, Old Mysore and so on. The bars show how each region's share of the state's MP and MLA seats moves.

<p align="center"><img src="docs/screens/dark-region-shift-telangana.png" alt="Bars showing each Telangana region's change in share of seats" width="100%"></p>

The biggest movers in the whole country:

<p align="center"><img src="docs/art/region_movers.svg" alt="The eight regions with the biggest gain and biggest loss in share of their state's MP seats" width="100%"></p>

### 7 · The region map

The same story as blocks on a map. Each region is labelled **MP before → after** and **MLA before → after**, shaded by how its share changed. Turn on seat outlines to see the exact seats, click a region to list them, and click a seat in the list to light it up on the map.

<p align="center"><img src="docs/screens/dark-region-map-up.png" alt="Uttar Pradesh regions with seat counts before and after" width="100%"></p>

<table>
<tr>
<td width="50%"><img src="docs/screens/dark-region-map-karnataka.png" alt="Karnataka regions on the map"><br><sub>Karnataka: Bengaluru and Old Mysore gain; Malnad, the coast and Kittur Karnataka lose.</sub></td>
<td width="50%"><img src="docs/screens/dark-region-map-india.png" alt="Every region in India shaded by change in share"><br><sub>All India: every region of every state at once.</sub></td>
</tr>
</table>

### 8 · Light mode too

The site follows your system theme. Every border, label halo and colour scale was checked in both.

<table>
<tr>
<td width="50%"><img src="docs/screens/light-mh-mla-panel.png" alt="Maharashtra MLA seats in light mode"><br><sub>Maharashtra MLA seats, light mode.</sub></td>
<td width="50%"><img src="docs/screens/light-region-map-maharashtra.png" alt="Maharashtra regions in light mode"><br><sub>Maharashtra regions, light mode.</sub></td>
</tr>
</table>

---

## ⚖️ The rules it follows

| # | Rule | Where it comes from |
|:-:|---|---|
| 1 | Each state's MP seats = current × 1.5. Shares between states frozen: **543 → 824** | Constitution (132nd Amendment) Bill 2026; PRS India seat table |
| 2 | Equal population per seat within a state, on **Census 2011** | Art. 81 and 170; the Bill |
| 3 | Every MLA seat lies wholly inside one MP seat; MLA total is a whole multiple of MP seats | Delimitation (Second) Bill 2026 |
| 4 | SC and ST seats in proportion to their 2011 shares, placed where those shares are highest | Art. 330 and 332; Delimitation Act practice |
| 5 | One-third of seats for women, including one-third of SC and ST seats, rotated | 106th Amendment (in force from 16 April 2026); Delimitation (Second) Bill 2026 |
| 6 | Seats stay in one piece | Standard delimitation practice |

The Bills don't say how to round 1.5 × today's Assembly size to a whole multiple of a state's MP seats. So each state uses the nearest one: for example, UP gets 5 MLA seats per MP seat, 600 in total.

---

## 🔧 How the seats are carved

<p align="center"><img src="docs/art/pipeline.svg" alt="Eight-step pipeline from Census villages to the web map" width="100%"></p>

**1 · Building blocks.** About **5.9 lakh** villages and towns from the Census 2011 Primary Census Abstract (population, SC, ST, literacy, sex ratio), joined to village boundaries from SHRUG 2.2. Every state's total matches the official census.

**2 · Splitting cities.** The census counts a city like Bengaluru as one block of 84 lakh people, far bigger than one seat. So each big city is first cut along its 2008 MLA seats, which were drawn with equal population, then into a grid of smaller pieces.

**3 · Carving with spanning trees.** Each state is split in two, again and again, until it has the right number of seats.

<p align="center"><img src="docs/art/carving.svg" alt="Four panels: villages as a graph, a random spanning tree, one cut into two halves, then four parts" width="100%"></p>

- Treat villages as dots and join neighbours with lines.
- Draw a **random spanning tree** through all of them.
- Cutting any one edge of a tree leaves exactly two pieces, and **both are always connected**. Pick the edge that splits the population closest to the target.
- Try this 60 times per split and keep the most balanced cut with the shortest border. Then move border villages one at a time until both halves are within 0.4%.

MP seats come first; then each MP seat is carved into its MLA seats the same way, which guarantees rule 3.

**4 · Smoothing.** A final pass hands each border village to the seat that surrounds it most, as long as both seats stay within limits (±2% for MP seats, ±3.5% for MLA seats). This removes jagged spikes.

**5 · Reservation and names.** ST seats are picked first, from the highest ST share down; then SC seats. Each seat takes the name of its largest town.

**6 · Links to old seats.** Every village is matched to its 2008 MLA seat and 2019 MP seat. Each new seat then lists the share of its people that came from each old one.

**Result:** MP seats within about **±4%** of their state's average (most large states within ±2%), and most MLA seats within **±5%**.

---

## 📊 Numbers worth knowing

| | |
|---|---|
| Largest projected MP seats | Merta City and Sawai Madhopur, Rajasthan: about **18.4 lakh** people each (2011) |
| Most people per MP seat | Rajasthan (18.0 lakh), Bihar (17.3 lakh), Haryana (16.9 lakh) |
| Smallest MP seats | Lakshadweep's two seats: about **32,000** people each |
| MLA seats per MP seat | From **5** in UP to **45** in Nagaland (2 MP seats, 90 MLA seats); Bihar 6, Rajasthan 8, Haryana 9 |
| SC / ST MP seats | 84 / 47 → **137 / 80** |
| Women's MP seats (illustrative) | **275** of 824 |
| Biggest regional gain | Uttarakhand plains and Hyderabad metro, each **+6.9 points** of their state's seats |
| Biggest regional loss | Uttarakhand hills, **−6.9 points** |

---

## 🚧 What this is not

- **Not official.** A real Commission would also follow district and tehsil lines, rivers and hills, and public hearings. This map follows population and connectivity only.
- **Names are placeholders.** Each seat is named after its largest town.
- **Women's seats are one example.** The real set will rotate.
- **Religion is estimated.** The census gives religion only by district, so seat shares are spread from district figures.
- **City figures are approximate.** Inside big cities, population is shared by area within each old MLA seat.
- **Assam and J&K.** Their "before" maps are from 2023 and 2022, the latest delimitations there.

---

## 📁 Repository layout

```
index.html            the whole site: one page, no build step
d3.min.js             D3 v7.9.0, bundled so the site works offline
data/
  pc_new.json         824 projected MP seats (GeoJSON + 2011 profile + old-seat links)
  pc_old.json         543 MP seats as of 2008
  ac_india_*.json     every MLA seat in India, before and after (simplified)
  st/<state>.json     full-detail MLA seats for one state
  states.json         per-state seat totals and sizes
  regions*.json       region shares, seat lists and outlines
pipeline/
  prep.py             village table from SHRUG PCA 2011
  build.py            carves MP and MLA seats (spanning trees)
  export.py           shapes, profiles, reservation, old-seat links
  regions.py          region shares and outlines
  postfix.py          name clean-up and shape repair
docs/
  screens/            screenshots used in this README
  art/                the SVG graphics in this README
  make_art.py         draws those SVGs from data/
```

---

## 🛠 Rebuild it yourself

**See the site locally.** Any static server works:

```bash
git clone https://github.com/Divesh-Kumar-Chordia/india-delimitation-map
cd india-delimitation-map
python3 -m http.server 8000      # open http://localhost:8000
```

**Redraw every seat from raw data.**

1. From [SHRUG 2.2](https://www.devdatalab.org/shrug), download PCA 2011, the constituency keys and the population census keys.
2. Download village polygons (`shrug-village-pc11.parquet`) from the `yashveeeeeeer/india-geodata` releases.
3. From [DataMeet](https://github.com/datameet/maps), download `assembly-constituencies`, `parliamentary-constituencies` and `Districts/Census_2011`, plus the district census CSV.
4. Install `geopandas shapely pyarrow scipy`, then run:

```bash
cd pipeline
python3 prep.py
TRIES=60 REP=1500 python3 build.py   # carving; the slow step
python3 export.py
python3 regions.py
python3 postfix.py
python3 ../docs/make_art.py          # optional: redraw README graphics
```

Random spanning trees mean each run draws slightly different seats. Every run follows the same rules.

---

## 🙏 Credits and licence

- **Census of India 2011.** Office of the Registrar General & Census Commissioner.
- **SHRUG 2.2.** Development Data Lab, CC BY-NC-SA 4.0.
- **DataMeet** maps, CC BY 4.0.
- **PRS Legislative Research** for state seat totals.
- **D3.js** for the maps.

The derived data in `data/` is shared under **CC BY-NC-SA 4.0**, following SHRUG. The code is **MIT**-licensed (see `LICENSE`).

<p align="center"><sub>Made by Divesh Kumar Chordia, with Claude. Built from village dots up.</sub></p>

# India Seat Atlas · Delimitation 2026

An interactive map of what India's Lok Sabha (MP) and Assembly (MLA) seats could look like after the 2026 delimitation, carved from Census 2011 village data.

**Live site:** https://divesh-kumar-chordia.github.io/india-delimitation-map/

> This is a projection, not an official map. Parliament passed the delimitation Bills on 1 and 3 December 2026. They still need ratification by the states, and no Delimitation Commission has drawn real boundaries yet. Seat names and the specific women's seats are illustrative.

## What's on the site

- **Seat map.** Before (2008 seats) and after (projected) maps for both MP and MLA seats, for all of India or one state. You can colour seats individually, by SC/ST reservation, by women's reservation, by size against the state average, or by SC, ST, Muslim, literacy or urban share. Click a seat for its 2011 profile and the old seats it was carved from.
- **States.** Seats now and after the Bill, people per seat, the range of seat sizes, MLA seats per MP seat, and SC/ST seats.
- **Region shift.** For each state, each region's share of MP and MLA seats before and after, with the biggest gainers and losers.
- **Region map.** Regions drawn as blocks, labelled with their MP and MLA seats before → after. Each region lists its exact seats.

## Rules followed

| Rule | Source |
|---|---|
| Each state's MP seats = current × 1.5; shares between states frozen (543 → 824) | Constitution (132nd Amendment) Bill 2026, PRS India |
| Equal population per seat within a state, on Census 2011 | Art. 81/170; Bill |
| Every MLA seat lies wholly inside one MP seat; MLA total is a whole multiple of MP seats | Delimitation (Second) Bill 2026 |
| SC/ST seats in proportion to 2011 SC/ST shares, placed where those shares are highest | Art. 330/332; Delimitation Act practice |
| About one-third of seats reserved for women, including one-third of SC/ST seats, allotted by rotation | 106th Amendment (2023); Delimitation (Second) Bill 2026 |

The Bills don't say how to round 1.5× today's Assembly size to a whole multiple of a state's MP seats, so each state uses the nearest one (UP: 5 MLA seats per MP seat, 600 in total).

## Method

1. **Building blocks.** About 5.9 lakh 2011 villages and towns, with Census 2011 Primary Census Abstract figures (population, SC, ST, literacy, sex ratio), joined to village boundaries (SHRUG 2.2). Every state's total matches the official census. The census counts each big city as one block, so each city is first split along its 2008 MLA seats, which were drawn with equal population, then cut into smaller pieces with population shared by area.
2. **Carving.** Each state is split in two again and again until it has its seat count. Each split cuts a random spanning tree of neighbouring villages, which keeps both halves in one piece. Out of 60 tries per split, the most balanced, shortest-border cut wins; border villages are then swapped until both halves are within 0.4% of target. MP seats are carved first, then each MP seat is split into its MLA seats. A smoothing pass hands border villages to the seat that surrounds them most, within population limits. Result: MP seats within about ±4% of the state average, most MLA seats within ±5%.
3. **Old-seat links.** Each village is matched to its 2008 MLA seat (DataMeet boundaries) and its 2019 MP seat, so every new seat lists the share of its people that came from each old seat.
4. **Regions.** Standard groupings of 2011 districts for 21 large states; smaller states and UTs are shown by district.

**Limits.** A real Commission would also follow district and tehsil lines, terrain and public hearings. Religion shares are estimated from district tables. Population figures inside big cities are approximate. Assam (2023) and J&K (2022) "before" seats are the earlier ones.

## Repository

```
index.html           the site (no build step; served as is)
d3.min.js            D3 v7.9.0
data/                seat, region and state data (GeoJSON / JSON)
pipeline/            Python scripts that produced data/
  prep.py            village-level base table from SHRUG PCA 2011
  build.py           carves MP and MLA seats per state
  export.py          seat shapes, demographics, reservation, old-seat links
  regions.py         region-wise seat shares and outlines
  postfix.py         name clean-up and collapsed-shape repair
```

To rebuild, download SHRUG 2.2 (PCA 2011, constituency keys and population census keys) from devdatalab.org/shrug and the village polygons (`shrug-village-pc11.parquet`) from the yashveeeeeeer/india-geodata releases. Also download DataMeet's `assembly-constituencies`, `parliamentary-constituencies` and `Districts/Census_2011`, and the district census CSV. Then run `prep.py`, `build.py`, `export.py`, `regions.py` and `postfix.py` in that order. The scripts need geopandas, shapely, pyarrow and scipy.

## Credits and licence

- Census of India 2011, Office of the Registrar General & Census Commissioner.
- SHRUG 2.2, Development Data Lab — CC BY-NC-SA 4.0.
- DataMeet maps — CC BY 4.0.
- Seat totals: PRS Legislative Research.

The derived data in `data/` is shared under **CC BY-NC-SA 4.0**, following its SHRUG source. The code is MIT-licensed.

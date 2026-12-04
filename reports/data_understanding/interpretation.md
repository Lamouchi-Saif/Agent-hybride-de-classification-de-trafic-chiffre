# CESNET dataset understanding and interpretation

**Status:** Initial audit; this is an interpretation of the generated reports and a direct schema spot-check. It is not a data-preparation approval.

## Evidence and scope

I reviewed both `SUMMARY.txt` files, all CSV reports, and all 18 generated plots. I also opened each HDF5 file with the dedicated `.venv-cesnet` Python 3.12 environment and inspected the first non-empty daily table, including its column types, enum mappings, and a sample PPI record. The exact full-dataset counts below come from the generated CSVs, whose totals reconcile to 10,000,000 rows per dataset.

The `sampled_flow_features.csv` files contain 150 randomly selected rows per daily table (53,550 TLS and 54,000 QUIC). The plot script uses seed 42. Those behavioral summaries are useful for exploration, not evidence of model performance or full-population distributions. The PPI values were checked for shape and observed examples; an exhaustive chunked scan of every value, duplicate-ID audit, and validation of PPI semantics against CESNET's dataset documentation remain open. Do not treat this report as completing Milestone 4, Dataset Validation.

The repository already had local modifications and untracked data/report/script files when this audit began. This report is the only file added for the audit.

## 1. Dataset overview

| Dataset | Rows | Daily tables | Date range in table names | Transport observed in full-count report | PPI shape in HDF5 |
|---|---:|---:|---|---|---|
| CESNET-TLS-Year22-XS | 10,000,000 | 357 | 2022-01-01 to 2022-12-28 | protocol 6 (TCP) | signed int32, 4 × 30 |
| CESNET-QUICEXT-25-XS | 10,000,000 | 360 | 2024-06-01 to 2025-05-31 | protocol 17 (UDP) | signed int32, 3 × 30 |

The first inspected TLS table includes identifiers, source/destination IP and destination port, ASN, protocol, TLS SNI and JA3, timestamps and duration, directional byte/packet totals, PPI fields, histograms, APP/CATEGORY labels, TCP flags, and flow end-reason flags. The first inspected QUIC table includes an ID, destination and network metadata, protocol, timestamps/duration, directional totals, QUIC version/connection metadata, SNI and user-agent fields, QUIC packet sequence, PPI fields, histograms, APP/CATEGORY labels, and end-reason flags. Field types are mixed: numeric scalars, fixed-width strings, booleans, and fixed-shape integer arrays. APP and CATEGORY are int16 enums. `PPI_LEN` is uint16.

The daily counts sum to 10 million in each dataset. TLS daily row counts range from 5,288 to 54,556 (median 26,021); QUIC ranges from 768 to 64,104 (median 24,293). The visible daily plots have pronounced variation and recurring rises and falls. This makes temporal representativeness and time-based splitting important.

The datasets are separate collections, with different years, protocols, feature schemas, label taxonomies, and PPI channel counts. Keep their original dataset identity and begin with separate protocol-specific experiments. The HDF5 `PROTOCOL` field is constant in the generated full-count reports, so it adds no within-dataset discrimination; it may be useful only as routing/context if a deliberately combined model is later designed.

## 2. Label analysis

Exact full-dataset class frequencies and enum names are in [TLS APP counts](TLS-Year22/app_distribution.csv), [TLS CATEGORY counts](TLS-Year22/category_distribution.csv), [QUIC APP counts](QUICEXT-25/app_distribution.csv), and [QUIC CATEGORY counts](QUICEXT-25/category_distribution.csv). These CSVs preserve the class ID, label, and count for every observed class. The direct HDF5 enum spot-check confirmed that label IDs are dataset-specific; matching integers do not imply matching meanings.

| Dataset / label | Observed classes | Largest class | Smallest observed class | Largest/smallest count ratio |
|---|---:|---|---|---:|
| TLS APP | 180 | google-ads: 465,226 (4.65%) | adobe-search: 287 | 1,621× |
| TLS CATEGORY | 23 | Advertising: 1,181,808 (11.82%) | Virtual assistant: 12,441 | 95× |
| QUIC APP | 53 | default-background: 1,927,343 (19.27%) | chrome-remotedesktop: 617 | 3,124× |
| QUIC CATEGORY | 9 | default: 3,502,646 (35.03%) | Analytics & Telemetry: 19,708 | 178× |

TLS has 201 APP enum names and 24 CATEGORY enum names, while 180 APP and 23 CATEGORY IDs have nonzero counts in the generated reports. Therefore, enum membership must not be confused with an observed training class; determine the absent IDs and their zero counts during the full validation pass. The TLS enum includes `default` (CATEGORY); the generated frequency file does not show it among observed classes. QUIC includes `default-background` (APP, 1,927,343 flows) and `default` (CATEGORY, 3,502,646 flows). Preserve these labels and decide explicitly what they mean for an experiment; they are not automatically the project's UNKNOWN label.

QUIC is particularly concentrated: its top five APP classes account for 55.43% of flows, and its top five categories account for 97.12%. For TLS those top-five shares are 16.70% for APP and 45.25% for CATEGORY. Rare classes remain present and should not be silently dropped. The exact complete frequency lists are in the linked CSVs rather than duplicated here.

## 3. PPI analysis and first-N feature recommendation

### What is directly present

- TLS PPI is a fixed 4 × 30 signed-int32 array; QUIC is 3 × 30 signed-int32. The `PPI_LEN` scalar indicates how many prefix entries are valid, according to the dataset guide and report-generation code.
- The inspected examples and project guide interpret channel 0 as IPT in milliseconds, channel 1 as direction (+1/-1), and channel 2 as payload size in bytes. TLS channel 3 is a TCP PUSH indicator. QUIC has no fourth PPI channel.
- The inspected examples have zero-filled suffixes after the indicated prefix. Use only `PPI[:, :min(PPI_LEN, N)]`; never interpret padded entries as packets.
- The first IPT is represented as zero in the inspected examples. It is the sequence origin, not a measured inter-packet interval. Exclude it from the mean IPT.

The channel interpretations above match the implementation guide and inspected examples. Their measurement details, packet inclusion rules, retransmission treatment, and ordering differences have not yet been checked against the official CESNET dataset documentation. Keep that as a validation item before treating TLS/QUIC measurements as directly comparable.

### Valid-prefix coverage

PPI length counts are exact in the generated reports. Percentages below mean the share of all rows with at least N valid entries (not classification accuracy).

| Minimum valid packets | TLS flows | TLS share | QUIC flows | QUIC share |
|---:|---:|---:|---:|---:|
| 5 | 9,530,581 | 95.31% | 9,258,925 | 92.59% |
| 10 | 6,482,540 | 64.83% | 8,920,064 | 89.20% |
| 15 | 3,299,278 | 32.99% | 8,348,841 | 83.49% |
| 20 | 2,125,541 | 21.26% | 7,347,840 | 73.48% |
| 30 | 1,460,510 | 14.61% | 5,061,132 | 50.61% |

There are no zero-length rows in the report counts. Fewer than five observations occur in 469,419 TLS flows (4.69%) and 741,075 QUIC flows (7.41%). A fixed N therefore changes eligible-flow coverage substantially, especially for TLS beyond N=10. Report coverage alongside every accuracy/F1-at-N result. At inference, continue observing or defer a prediction if the chosen minimum has not arrived; do not silently remove short flows from the evaluation.

### Candidate common tabular contract

For an experiment at a chosen N, let `k = min(PPI_LEN, N)` and use only the first `k` valid entries:

| Feature | Candidate calculation | Notes |
|---|---|---|
| `packet_count` | `k` | Report eligible coverage for the configured N. |
| `mean_payload_size` | mean of channel 2 over entries `[0:k]` | Behavioral feature; confirm whether the dataset's “payload” definition is identical across protocols. |
| `std_payload_size` | population standard deviation of channel 2 over `[0:k]` | Use one fixed convention (`ddof=0`) at training and inference. |
| `mean_interarrival_time_ms` | mean of channel 0 over `[1:k]` | Undefined for `k < 2`; preserve as missing or defer under an agreed policy, never silently replace with zero. |
| `prefix_observed_duration_ms` | sum of channel 0 over `[1:k]` | For one packet, the observed span is 0; this is not completed-flow duration. |
| `forward_packet_ratio` | count(channel 1 == +1) / `k` | Direction convention must be confirmed for each dataset. |
| `backward_packet_ratio` | count(channel 1 == -1) / `k` | Redundant with forward ratio if all entries are ±1; keep both only if there is a reason. |
| `transport_protocol` | verified protocol value / categorical feature | Constant (TCP or UDP) in each present dataset; no value within a separate dataset-only model. |

TLS-only optional candidate: `push_flag_ratio`, calculated as the mean of channel 3 over `[0:k]` after verifying its encoding. Do not add a made-up PUSH channel to QUIC. Keep this out of a shared cross-protocol schema unless a deliberate missing-feature design is reviewed. Keep CNN sequence inputs separate from the Random Forest aggregate table; for a CNN preserve packet order, valid length, and an explicit mask.

Do not include APP/CATEGORY, SNI, JA3, user-agent, IP/subnet, ASN, or service-map fields as behavioral baseline features. They can directly reveal label identity or collection context. Do not use full-flow `DURATION`, `BYTES`, `PACKETS`, reverse totals, or other end-of-flow aggregates for an early prediction. SNI and other metadata can be studied in a separately identified metadata experiment if approved.

Recommended first-N comparisons are N=5, 10, 15, 20, and 30, since the generated reports already provide coverage at those cutoffs. Treat these as candidate evaluation points, not a final choice. `PPI_LEN` coverage in the dataset is not necessarily the same as packets arriving online, especially until the two datasets' PPI construction rules are verified.

## 4. Plot-by-plot interpretation

The class and PPI-length plots are based on exact full-dataset counts. The remaining behavioral plots use the deterministic daily sample and describe that sample only.

| Plot | TLS-Year22 observation and limit | QUICEXT-25 observation and limit |
|---|---|---|
| `01_class_distributions.png` | APP and CATEGORY counts span large ranges; the displayed bars are log-scaled and show at most the top 30 APP and top 40 CATEGORY entries. Exact all-class values are in CSV. | Default-background is the largest APP label and default is the largest category. Same top-K/log-scale limitation. |
| `02_ppi_length_distribution.png` | Full count peaks at length 30 (1,460,510); many flows cluster around lengths 6–11. | Full count peaks at length 30 (5,061,132), with another visible group at length 2 (656,189). |
| `03_packet_size_distribution.png` | Sampled payload sizes are broad and show substantial mass near the upper packet-size region; log x-axis suppresses detail in the low tail. | Sample has a strong high-size peak around the observed QUIC packet-size ceiling and a broad smaller-size distribution. This differs visibly from TLS; inspect semantics before interpreting it as protocol behavior. |
| `04_inter_packet_time_distribution.png` | Sample IPT is strongly right-skewed with a long tail; plotted on a log x-axis. | Also right-skewed but visually concentrated at shorter intervals, with a long tail. The CSV sample median is 5.86 ms versus 22.50 ms for TLS; these are sample statistics, not full-dataset estimates. |
| `05_direction_balance.png` | Sample forward fractions concentrate around roughly 0.4–0.6, with broader tails. | Sample fractions concentrate strongly around 0.5, with some asymmetric flows. Direction ratio alone does not identify class. |
| `06_behavior_by_category.png` | Category medians for size appear fairly close and distributions overlap; IPT distributions vary more, with a very broad tail for some selected categories. Only top 10 sampled categories are drawn; outliers are hidden. | Size distributions overlap substantially; IPT medians and spreads differ somewhat for selected categories but also overlap. Only top 10 sampled categories are drawn; outliers are hidden. |
| `07_size_vs_timing_by_category.png` | Most sampled points occupy overlapping regions, with sparse high-IPT outliers. No visible boundary proves separability. | Heavy overlap at ordinary sizes/timings, with a small number of high-IPT points. No visible boundary proves separability. |
| `08_packet_position_profiles.png` | Mean size and IPT change over position. Later positions use only flows long enough to reach them, so the curves are affected by a changing subset of flows. | Mean size falls over early positions then levels; mean IPT grows at later positions. This may reflect survivor composition as well as packet behavior. |
| `09_daily_flow_counts.png` | Daily row counts vary substantially and show recurring patterns across 357 days. | Counts vary substantially across 360 days, with sharp low-count periods and recurring patterns. Calendar/capture structure can become a shortcut if train/test rows are randomly mixed. |

The behavioral plots can suggest candidate features and anomalies to investigate. They cannot establish category classification quality: the points are sampled, the plotted features are aggregates, class distributions are imbalanced, and no leakage-safe model evaluation has been run.

Sampled feature CSV percentiles offer additional context: mean payload size has a sample median of 567.60 bytes (TLS) and 501.92 bytes (QUIC); mean IPT has a sample median of 22.50 ms (TLS) and 5.86 ms (QUIC). These reflect the saved per-flow sample table and the current extractor's definitions, not dataset-wide inferential estimates.

## 5. Data-quality risks and open checks

**Observed directly:** both PPI arrays have the expected dataset-specific dimensions in the first inspected tables; observed PPI_LEN values fit within 30; APP/CATEGORY fields are int16 enums; protocol values in the exact report are 6 for TLS and 17 for QUIC; label-count totals and PPI-length-count totals reconcile to 10 million per dataset. The report summaries state zero invalid PPI lengths in the detailed samples.

**Not yet established:** schemas are not exhaustively compared across all 717 daily tables; missing/non-finite values and invalid timestamps/durations were not scanned in all rows; direction encodings, negative sizes/IPTs, zero padding consistency, and PPI_LEN-to-packet-count consistency were not exhaustively checked; duplicate IDs and related-flow overlap were not checked; the official PPI packet population/retransmission/order semantics remain unverified. Do not infer absence of these issues from the sampled plots or first-table inspection.

The source script samples PPI arrays and computes statistics only over `:PPI_LEN`; it excludes the first IPT for the mean. Its plots are deterministic for the checked-in reports. The class CSVs cover only observed IDs, while enum definitions may include unused labels, so validation must explicitly report enum IDs with zero rows and any observed IDs absent from enum mappings. The QUIC dataset exposes additional metadata (including SNI and user-agent) that can leak labels. Related flows, repeated capture conditions, and daily collection effects can also inflate random-row split results.

## 6. Preparation recommendations and decisions for review

1. **Target:** start with protocol-specific CATEGORY experiments, retaining each dataset's native labels and explicit default labels. Do not merge taxonomies or map defaults to UNKNOWN without a written experiment decision.
2. **First-N:** evaluate the candidate N values 5, 10, 15, 20, and 30; report eligible-flow coverage and defer behavior at each N. Review whether online capture and the dataset PPI construction actually represent the same first-N population.
3. **Features:** use the shared channel 0–2 behavioral schema above, plus validated protocol context. Keep TLS PUSH separate and optional. Approve units, direction orientation, standard-deviation convention, and `k < 2` missing-value handling before coding.
4. **Short flows:** retain them in data accounting. Decide whether to defer, classify with a smaller variable prefix, or report a separate short-flow path; never silently discard them.
5. **Splitting:** prefer date/capture/session/flow grouping that prevents related observations crossing partitions. Dataset date tables indicate temporal grouping is available, but the correct identifier and grouping granularity need validation. Fit preprocessing on training only.
6. **Next milestone:** complete a chunked HDF5 validation report covering every daily table and PPI/label/timestamp quality, then review those findings before preparing model inputs.

No model was trained, no rows were relabelled or removed, no final split was created, and no preparation pipeline was implemented.

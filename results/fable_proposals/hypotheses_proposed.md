# Proposed hypotheses (F-01 … F-10)

Generator run 2026-12-02. Data: `exploration_words.tsv` only (holdout never seen).
Scripts: `out/scripts/s01…s11_batch.py` (+ `lib.py`); every number below is printed by one of them.

**Common conventions (apply to every entry unless stated otherwise)**

- Subset: `locus_generic == paragraph` and `clean == True` (28,566 words). Words separated by `,` count as separate words.
- Line = (`page`, `line_num`). "Mid word" = neither first nor last word of its line.
- Glyph tokenisation = column `glyph` (GLYPH_V1). "First/last glyph" = first/last unit of that column. Word length = number of glyph units.
- `ned(a,b)` = Levenshtein distance on EVA strings / max(len) (rapidfuzz `normalized_distance`).
- z = (observed − null mean) / null SD. Permutation counts were 60–500 in exploration; the project should use ≥ 1,000.
- All estimates are exploratory and data-led. They are hints until re-run on the holdout.
- Overall search effort: 11 scripts, roughly 150 individual statistics. Per-entry counts are given, but a global correction over about 150 tests is the honest denominator.

**The four null models used**

| Name | What is permuted | What it preserves |
|---|---|---|
| N-line | mid words within their own line | line composition |
| N-page×len | mid words within (page, glyph length) | each line's length sequence, page vocabulary |
| N-edge | mid words within (page, first glyph, last glyph), optionally also length | all word-boundary glyph contacts |
| N-lineorder | order of whole lines within a page or within a paragraph | line content |

---

## F-01: Adjacent-word similarity (Δed) is mostly word-length autocorrelation

- **Claim:** The excess similarity of directly adjacent words largely disappears once the null preserves the sequence of word lengths. What remains is a shared ending and no shared beginning.
- **Why it matters:** Δed is a decisive metric in H-010…H-017 and R-1. If it is mostly a length effect, the exclusions rest on "neighbouring words have similar length", which is a different and weaker constraint. It affects all families: a state cipher or generator only needs a slowly varying length parameter, not copying of content.
- **Metric:** mean `ned` over adjacent mid-word pairs within a line (lines with ≥ 4 words), EVA. Secondary: Pearson correlation of glyph lengths at lag 1; share of pairs with identical last two glyphs; share with identical first glyph (identical-word pairs excluded for the last two).
- **Null:** N-page×len, compared against the project's own within-page permutation of mid words.
- **Prediction:** |z| of Δed under N-page×len < 3, and the Δed effect shrinks by ≥ 70 % relative to the length-blind null. Length correlation at lag 1 exceeds N-line by ≥ 0.05. Same-last-2-glyphs exceeds N-page×len by ≥ 0.01.
- **Falsification:** Δed under N-page×len keeps ≥ 50 % of the length-blind effect with |z| ≥ 5.
- **Exploratory estimate:**

  | Statistic | Observed | Null | z |
  |---|---|---|---|
  | lag-1 ned, length-blind page null | 0.7596 | 0.7703 | −6.8 |
  | lag-1 ned, N-page×len | 0.7596 | 0.7598 | −0.2 |
  | all in-line adjacent pairs incl. edges, page × position class | 0.7655 | 0.7775 | −9.6 |
  | same, plus length strata | 0.7655 | 0.7678 | −2.0 |
  | length correlation lag 1 (N-line) | 0.210 | 0.107 | +20 |
  | same last 2 glyphs (N-page×len) | 0.1246 | 0.1056 | +9.5 |
  | same first glyph (N-page×len) | 0.1545 | 0.1549 | −0.2 |

  By subset under N-page×len: Currier A z = −2.3, B z = +1.5, Hand 1 −2.4, Hand 2 **+3.6** (neighbours less similar than chance, first glyph avoided z = −3.6), Hand 3 −1.6.
- **Confounds checked:** share of words left in place by the stratified shuffle is 0.7 %, so the null is not degenerate. The same null still detects lag 2 at z = −15 (F-02), so it has power. Excluding identical-word pairs changes nothing.
- **Caveat:** under N-edge+len, lag-1 ned is again below null (0.7683 vs 0.7736, z = −9.6). So the picture is two opposing effects that cancel under the length null: word interiors and endings are more similar, edge glyphs are arranged to differ.
- **Open for the project:** the comparison corpora must be re-run with the same length-preserving null before any envelope conclusion.
- **Degrees of freedom:** 3 nulls × 4 statistics × 6 subsets, about 30 numbers; the length-stratified null was the second null tried.

## F-02: Words two positions apart are more similar than direct neighbours

- **Claim:** Similarity within a line peaks at distance 2, not 1, and is carried by a shared first glyph.
- **Why it matters:** A copy-and-modify generator that draws on the immediately preceding word predicts a monotonic decay from lag 1. Natural language has no known lag-2 peak in form similarity. An alternation (two interleaved streams, A-B-A-B templates, or a two-state cipher) predicts exactly this.
- **Metric:** mean `ned` between mid words at lag k = 1…5 in the same line, EVA; share of lag-k pairs with identical first glyph, identical-word pairs excluded.
- **Null:** N-page×len (primary) and N-line (secondary).
- **Prediction:** Δned(lag 2) more negative than Δned(lag 1) by ≥ 0.01, and lag-2 same-first-glyph excess ≥ 0.012 with z ≥ 5, in Currier A and B separately.
- **Falsification:** lag-2 effect not larger than lag-1 on the holdout, or absent in either Currier language (|z| < 3).
- **Exploratory estimate:**

  | Lag | ned observed | N-page×len | z |
  |---|---|---|---|
  | 1 | 0.7596 | 0.7598 | −0.2 |
  | 2 | 0.7469 | 0.7690 | −14.9 |
  | 3 | 0.7607 | 0.7704 | −5.2 |
  | 4 | 0.7597 | 0.7725 | −6.4 |
  | 5 | 0.7686 | 0.7762 | −3.1 |

  Against N-line (the strictest null) only lag 2 is significant: z = −7.8, lag 1 z = +1.3.
  Same first glyph at lag 2: 0.171 vs 0.151 (z = +8.0). By subset, lag-2 ned z: A −6.6, B −12.9, Hand 1 −5.5, Hand 2 −9.7, Hand 3 −9.9.
- **Confounds checked:** length (stratified), page, exact repeats excluded. A null that additionally preserves the last glyph of the preceding word (controls F-03) still gives same-first-glyph z = +6.3 and ned z = −11.7.
- **Degrees of freedom:** 6 lags × 2 statistics × 3 nulls; the lag-2 peak was not searched for, it appeared in the first lag scan.

## F-03: The last glyph of a word constrains the first glyph of the next word

- **Claim:** Within a line there is a strong dependency across the word boundary at glyph level.
- **Why it matters:** For natural language this is sandhi-sized or larger. For a verbose or Naibbe-type cipher with independent word draws it should be zero. It fits a system in which word breaks are not linguistic word breaks, or a generator with boundary rules.
- **Metric:** mutual information (bits, plug-in) between last glyph of word i and first glyph of word i+1, both mid words of the same line, glyph tokenisation.
- **Null:** N-line (the first-glyph sequence of the successors is permuted within the line).
- **Prediction:** MI excess over null ≥ 0.10 bit in every hand with ≥ 4,000 pairs.
- **Falsification:** excess < 0.05 bit on the holdout or in any of Hands 1–3.
- **Exploratory estimate:** MI 0.228 vs 0.048 ± 0.002 (n = 18,530 pairs, z ≈ +90).

  | Subset | MI observed | Null |
  |---|---|---|
  | Currier A | 0.208 | 0.093 |
  | Currier B | 0.280 | 0.052 |
  | Hand 1 | 0.212 | 0.100 |
  | Hand 2 | 0.296 | 0.074 |
  | Hand 3 | 0.303 | 0.070 |
  | only `.` separators | 0.194 | 0.046 |
  | without the 30 most frequent words | 0.183 | 0.071 |

  Strongest cells (observed / expected): `y→q` 2317 / 1374, `r→a` 221 / 71, `r→aiin` 140 / 40, `l→k` 226 / 109, `o→l` 121 / 26; avoided: `r→q` 144 / 425, `l→q` 287 / 531, `y→a` 45 / 229, `y→aiin` 15 / 131.
- **Confounds checked:** line composition, uncertain spaces, frequent words, hand.
- **Not checked:** some cells (`o→l`, `r→aiin`, `s→aiin`) look like split words; the project should repeat with the comma-joined tokenisation.
- **Degrees of freedom:** 1 statistic, 8 robustness variants, none discarded.

## F-04: The boundary dependency of F-03 stops at the line break

- **Claim:** The last word of a line does not constrain the first word of the next line, although both belong to the same paragraph.
- **Why it matters:** In a continuously written text (language or cipher of a continuous plaintext) line breaks are arbitrary and a boundary rule should survive them. Its absence makes the line a unit of composition, which favours a line-wise generator or a line-wise encoding.
- **Metric:** same MI as F-03, over transitions last word of line n → first word of line n+1 (same paragraph, consecutive line numbers, both lines ≥ 2 words). Secondary: lift of `y→q`.
- **Null:** first words permuted among the transitions of the same page.
- **Prediction:** MI excess at line breaks < 0.02 bit, that is less than 15 % of the in-line excess measured on an equally sized random sample of in-line pairs.
- **Falsification:** excess ≥ 0.05 bit (z ≥ 3) at line breaks.
- **Exploratory estimate:** 2,718 transitions, MI 0.0926 vs 0.0898 ± 0.0054 (z = +0.5). `y→q` rate 0.056 vs 0.060 (lift 0.93; in-line lift 1.69). For comparison, ned across the break is slightly below null (0.819 vs 0.828, z = −3.1), so some similarity crosses the break, the glyph contact rule does not.
- **Confounds checked:** the null keeps the special line-initial and line-final glyph distributions per page.
- **Not checked:** the marginal entropy at line edges is lower than in-line, which caps the attainable MI; the project should report the equal-n in-line reference.
- **Degrees of freedom:** 4 statistics on this transition set, all reported.

## F-05: Word order carries no information beyond edge glyphs and length

- **Claim:** Ordered word pairs are strongly asymmetric (a b much more frequent than b a), but this asymmetry is fully reproduced when words are replaced by other words with the same first glyph, last glyph and length.
- **Why it matters:** In natural language, word-order asymmetry is syntactic and lexical and should survive such a replacement test. If it does not, "syntax" here is boundary phonotactics. That argues against natural language and word-level codebooks, and for generators or ciphers whose unit is below the word.
- **Metric:** over mid-word bigrams with a ≠ b, group by unordered pair; for pairs with total count ≥ 4, asymmetry = Σ|c(ab) − c(ba)| / Σ(c(ab) + c(ba)). Secondary: number of bigram tokens belonging to bigram types that occur ≥ 2 times.
- **Null:** N-line (shows the raw asymmetry) and N-edge with length (the test).
- **Prediction:** asymmetry exceeds N-line by ≥ 0.10 and lies within ±2 SD of N-edge+len.
- **Falsification:** asymmetry exceeds N-edge+len with z ≥ 3. The project should run the identical test on the comparison corpora; if natural texts also fall inside their own N-edge+len null, the test has no discriminating power and is void.
- **Exploratory estimate:** asymmetry 0.469; N-line 0.305 ± 0.013 (z = +12.8); N-edge 0.445 ± 0.013 (z = +1.9); N-edge+len 0.474 ± 0.009 (z = −0.5). Repeated-bigram tokens 3,926 vs 3,782 ± 31 under N-edge+len (z = +4.6), so a small surplus of recurring word pairs remains.
- **Confounds checked:** edge-position vocabulary (mid words only), page.
- **Not checked:** the edge strata are small for rare glyph pairs, which makes the null conservative; the share of immobile words should be reported.
- **Degrees of freedom:** 2 statistics × 3 nulls; the threshold "≥ 4" was fixed before looking.

## F-06: Line breaks are not word-wrap points

- **Claim:** The length of the first word of a line is unrelated to the space left at the end of the previous line.
- **Why it matters:** When a continuous text is wrapped, the word that starts a line is the one that did not fit, so it is longer when the gap was larger. No such relation means the scribe did not fill lines from a running stream, which fits F-04 and a line-wise production.
- **Metric:** per paragraph with ≥ 4 lines, width of a line = EVA characters plus spaces; W = widest line of the paragraph except the last; gap_n = W − width_n; statistic = Pearson correlation between gap_n and EVA length of the first word of line n+1, over all transitions except into the last line. Sections Rezepte and Balneo (text not interrupted by drawings).
- **Null:** first words permuted among transitions within the page.
- **Calibration (required):** re-wrap the same word stream greedily at width W with multiplicative width noise per word. The project should also run the metric on `lat_abbr[ms-lines]`, which has real manuscript lines.
- **Prediction:** correlation < 0.08 in both sections, while the re-wrapped control with 10–20 % width noise gives ≥ 0.15.
- **Falsification:** correlation ≥ 0.15 with z ≥ 3, or the real-manuscript control also shows no correlation (then the character-count proxy is too coarse and the test is void).
- **Exploratory estimate:**

  | Text | Correlation | Null SD |
  |---|---|---|
  | Rezepte observed (n = 409) | −0.012 | 0.046 |
  | Balneo observed (n = 476) | −0.009 | 0.035 |
  | Rezepte re-wrapped, noise 0 / 0.1 / 0.2 / 0.3 | 0.20 / 0.19 / 0.17 / 0.03 | |
  | Balneo re-wrapped, noise 0 / 0.1 / 0.2 / 0.3 | 0.29 / 0.26 / 0.10 / 0.15 | |

- **Confounds and weaknesses:** EVA character count is a crude width proxy; at 30 % noise the test loses power. A first attempt with the share of "would not fit" transitions was abandoned because calibration showed it is insensitive at ≥ 10 % noise (observed 0.707 vs null 0.717).
- **Degrees of freedom:** 3 statistics × 3 sections; one statistic dropped after calibration.

## F-07: Similarity is local in two dimensions and decays over about three lines

- **Claim:** A word is more similar to the words of the line directly above than to lines further away, inside the same paragraph; the effect falls off monotonically and is gone at four lines.
- **Why it matters:** This is the specific signature of copying from text in view (self-citation). A cipher of a continuous plaintext predicts decay with word distance only, not a relation to the line above. Topic drift in natural language would be much slower than three lines.
- **Metric:** for each line (mid words, ≥ 2) and each line D = 1…4 above it in the same paragraph (target line ≥ 4 words; paragraph-first line excluded), mean over words of the minimum `ned` to any word of the target line; averaged over lines.
- **Null:** N-lineorder within the paragraph (lines 2…n of each paragraph permuted; paragraphs with ≥ 5 such lines).
- **Prediction:** best-match ned at D = 1 below null by ≥ 0.010 (z ≥ 5), monotonic in D, |z| < 3 at D = 4.
- **Falsification:** no difference at D = 1 (|z| < 3), or the effect at D = 4 is as large as at D = 1.
- **Exploratory estimate:**

  | D | Observed | Null | z | n lines |
  |---|---|---|---|---|
  | 1 | 0.4172 | 0.4345 | −8.3 | 1,406 |
  | 2 | 0.4184 | 0.4347 | −6.3 | 1,199 |
  | 3 | 0.4250 | 0.4350 | −3.9 | 999 |
  | 4 | 0.4310 | 0.4361 | −1.6 | 810 |

  With line order permuted within the whole page the effect reaches D = 6 (z = −14.5 … −2.7), so part of the page-level effect is paragraph membership.
- **Secondary, weak:** words at the same word index in the line above are slightly more similar than after permuting the upper line's word order (0.7507 vs 0.7562, z = −3.3). Small; treat as a separate, optional test.
- **Related:** type-token ratio in 20-word windows is below the within-page shuffle (0.9316 vs 0.9424, z = −9.9).
- **Confounds checked:** paragraph, page, line length (the null reuses the same lines).
- **Not checked:** the minimum over a line depends on line length; the null handles this only on average.
- **Degrees of freedom:** 2 permutation scopes × 6 distances, plus 2 alignment variants.

## F-08: Word form depends on position within the line, also away from the edges

- **Claim:** Among mid words only, the first glyph changes systematically from the left to the right part of the line.
- **Why it matters:** The known edge effects could be scribal conventions at margins. A gradient through the interior of the line cannot. It contradicts any model in which a line is an arbitrary slice of a running text, and gives a concrete target for a line-wise generator or a position-dependent cipher key.
- **Metric:** lines with ≥ 8 words; mid words assigned to terciles by index among the mid words; MI (bits) between tercile and first glyph. Secondary: share of `sh`-initial and `d`-initial words per tercile.
- **Null:** N-line.
- **Prediction:** MI excess ≥ 0.006 bit (z ≥ 5); `sh`-initial share in the left tercile at least 1.5 times the right tercile, in Currier A and B separately.
- **Falsification:** MI excess < 0.003 bit, or the `sh` ratio < 1.2 in either language.
- **Exploratory estimate:** MI 0.0134 vs 0.0027 ± 0.0004 (z = +24.6).

  | First glyph | Left | Middle | Right |
  |---|---|---|---|
  | `sh` | 0.124 | 0.085 | 0.062 |
  | `d` | 0.054 | 0.071 | 0.085 |
  | `q` | 0.182 | 0.185 | 0.151 |
  | `o` | 0.206 | 0.224 | 0.238 |
  | `ch` | 0.188 | 0.176 | 0.173 |

  By absolute position (lines ≥ 8 words, edges included): `q`-initial share is low at positions 1 and 2 (0.128, 0.138), high at 3 and 4 (0.216, 0.199), null 0.164. Word length is low at position 2 (3.93 vs 4.04, z = −3.4). MI with the last glyph is smaller (0.0065 vs 0.0033, z = +6.8).
- **Confounds checked:** line composition. Not yet split by Currier language or hand; the prediction demands it.
- **Not checked:** part of the effect at position 2 may be a consequence of F-03 acting on the special line-initial word.
- **Degrees of freedom:** 3 statistics among mid words, 16 position statistics; all listed.

## F-09: `p` and `f` mark the whole first line of a paragraph and partly stand in for `k` and `t`

- **Claim:** In the first line of a paragraph, words after the first one contain `p`/`f` about 14 times as often as elsewhere, `k`/`t` are correspondingly rarer, and replacing `p` by `k` or `t` turns most of these words into ordinary vocabulary.
- **Why it matters:** The known effect concerns the paragraph-initial word. If the whole line is affected and the glyphs are substitutes, `p`/`f` are positional variants, not letters. That lowers the effective alphabet and argues against simple substitution; a mixed or generator system needs a first-line rule.
- **Metric:** (a) share of non-initial words containing `p`, `f`, `cph` or `cfh`, per line, first lines vs middle lines of paragraphs with ≥ 3 lines. (b) same for `k`, `t`, `ckh`, `cth`. (c) for first-line non-initial tokens with exactly one `p`: share whose type, after `p→k` (or `p→t`), occurs anywhere in lines 2+ of any paragraph.
- **Null:** (a), (b): line-class labels permuted within the paragraph. (c): control replacements `p→d`, `p→l`, `p→ch`, and deletion of `p`.
- **Prediction:** (a) difference ≥ 0.10; (b) difference ≤ −0.04; (c) attestation after `p→k` and after `p→t` each at least 0.10 above every control replacement, including deletion.
- **Falsification:** any of the three parts fails. Part (c) is the critical one and the least certain.
- **Exploratory estimate:**
  - (a) 0.197 vs 0.014, difference +0.183 (z = +27).
  - (b) 0.408 vs 0.487, difference −0.079 (z = −9.6).
  - (c) n = 623 tokens with `p`: unchanged form attested in 36.9 %; after `p→k` 64.8 %; `p→t` 63.7 %; deletion 57.6 %; `p→l` 49.3 %; `p→d` 29.1 %; `p→ch` 11.9 %. For `f` (n = 199): `f→k` 59.3 %, `f→t` 55.3 %, deletion 53.3 %.
  - Reference in ordinary text: `k→t` 79.5 %, `t→k` 84.4 %, `k→d` 55.4 %, deletion of `k` 70.8 %.
  - Also: non-initial words of first lines are longer by 0.41 glyphs (z = +12.5).
- **Honest reading:** the `k`/`t` deficit (0.08) is less than half the `p`/`f` surplus (0.18), and deletion works almost as well as replacement by `k`. So at most part of the `p`/`f` are substitutes; the rest look inserted. The margin of `p→k` over deletion is 0.07, below the 0.10 I propose, so (c) may well fail.
- **Confounds checked:** paragraph. Not controlled: target frequency (words with `k` are common, which favours any replacement into `k`).
- **Degrees of freedom:** 4 line-class features, 12 replacement rules.

## F-10: Vocabulary drifts from the top to the bottom of a page

- **Claim:** Within a page, lower lines have shorter words, fewer `q`-initial words and, in Currier B, fewer words ending in `edy`.
- **Why it matters:** A text with content has no reason to change word length monotonically down every page. A generator whose state decays or resets per page, a scribe tiring or compressing, or a page-wise key would do this. It also means page position is a confound for every sequential statistic.
- **Metric:** per line, over mid words, excluding the first line of each paragraph: mean glyph length, share `q`-initial, share ending in EVA `edy`. Per page with ≥ 8 such lines: Spearman correlation between line rank and the line value; statistic = mean of these correlations over pages, separately for Currier A and B.
- **Null:** line ranks permuted within the page.
- **Prediction:** mean correlation ≤ −0.06 for word length in A and in B, and for `q`-initial in A and in B; ≤ −0.08 for `edy` in B; each with z ≤ −2.5.
- **Falsification:** fewer than four of the five correlations meet both conditions on the holdout.
- **Exploratory estimate:**

  | Feature | Currier A (71 pages) | Currier B (64 pages) |
  |---|---|---|
  | word length | −0.086 (z = −2.4) | −0.104 (z = −3.2) |
  | `q`-initial | −0.171 (z = −4.7) | −0.105 (z = −3.2) |
  | ends in `edy` | not applicable (rare) | −0.135 (z = −4.5) |

  Thirds of the page, top to bottom: length A 3.69 / 3.64 / 3.52, B 4.17 / 4.08 / 4.00; `q` A 0.110 / 0.101 / 0.095, B 0.216 / 0.193 / 0.180; `edy` B 0.220 / 0.202 / 0.179.
- **Confounds checked:** paragraph-first lines and line-edge words removed.
- **Not controlled:** line length, and position within the paragraph; with one paragraph per page (Herbal) page position and paragraph position coincide. The project should add line rank within paragraph as a covariate.
- **Degrees of freedom:** 8 features × 2 languages = 16 correlations; 5 are proposed (`sh`, `ch`, `o`, `ol` showed nothing, final `y` was weak: A z = −1.6, B z = −2.6). The A word-length value (z = −2.4) narrowly misses my own threshold already.

---

## Looked for, not found

- **Systematic A→B substitution.** A-typical (207) and B-typical (231) word types (count ≥ 3, relative frequency ratio ≥ 4) are rarely one glyph edit apart: 129 cross pairs, density 0.27 %, against 2.25 % within A and within B. No single operation dominates (top: insert `d` 11, `o→e` 7, delete `o` 6). No one-rule mapping between the two vocabularies.
- **Line-final `m` as a margin filler.** Share of lines ending in `m` does not depend on the space left to the margin (correlation −0.040 vs null −0.031, z = −0.6).
- **Paragraph-initial word echoed in its paragraph.** Stripping the gallows from the first word and matching the remainder against the next 10 words: own paragraph vs other paragraphs on the page, difference −0.014, p = 0.07, sign split 46 % / 45 %.
- **Line as a closed similarity unit.** At equal word distance, pairs inside one line are not more similar than pairs straddling a line break; at distance 5–6 they are less similar (+0.014, +0.028 ned). Probably a consequence of F-08.
- **Repetition beyond the line.** Exact repeats at lags 1–6 exceed the page null (z = +2 … +6) but not N-line (|z| < 2): repeats cluster in lines, with no lag structure of their own.
- **Page-level novelty curve.** Type-token ratio of the first half of a page equals the within-page shuffle (z = −0.8).
- **Paragraph-final line.** Present but weak and confounded with short lines: last word ends in `m` less often (9.3 % vs 16.7 %, z = −5.4), is longer (+0.47 glyphs, z = +5.8), fewer `q`-initial words (z = −7.7). Not proposed because line length is not controlled.
- **Not attempted:** periodicity or spectral analysis, recipe-paragraph structure beyond the first/last-line profile, long-range dependencies beyond 6 words, labels and circular text.

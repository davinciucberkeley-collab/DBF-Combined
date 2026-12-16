# Signs of AI-written text and slides, and what editors suggest instead: options (scout, read-only, 2026-12-16)

Format note: knowledge/TEMPLATE-approaches.md does not exist in this repo (same note as knowledge/hangar-ui-benchmark-2026-12-16.md), so this file uses the question as headings. Nothing is picked. Task T-228. Purpose: edit the on-screen wording of a short engineering highlight reel so it reads as written by students. Search queries were generic (no project, team, person or aircraft words). Date checked for every source: 2026-12-16. Quotes are short phrases only. Unknown = "not found".

Source limits: the fetch tool returns a summary of page text. Wikipedia's page is 254,370 characters; I read it in three slices (0-100k, 100k-200k, 200k-254k) through the summariser, so its answers may miss items. Two pages did not open (Search Engine Land: HTTP 403; Rolling Stone: HTTP 402). They are NOT cited. Search-result snippets are not cited either.

## Sources opened (S1 to S9)
- S1 Wikipedia, "Signs of AI writing": https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- S2 Kobak et al., excess-vocabulary study (arXiv abstract): https://arxiv.org/abs/2406.07016
- S3 Pangram, "9 Signs of AI Writing, Backed by Data": https://www.pangram.com/signs-of-ai-writing (vendor of a detector; has a commercial interest)
- S4 Plus AI, AI-slide tells: https://plusai.com/blog/how-to-make-ai-slides-that-dont-look-like-ai-slop (vendor blog)
- S5 Presentations.ai, common AI deck mistakes: https://www.presentations.ai/blog/7-common-ai-presentation-mistakes-and-how-to-fix-them (vendor blog)
- S6 Optimizely, "In defense of the em dash": https://www.optimizely.com/field-notes/articles/in-defense-of-the-em-dash-and-everything-else-on-this-ai-tell-trial (company essay)
- S7 Stanford CS personal page, "The Em Dash Is Only an AI Fingerprint If You Didn't Already Use It": https://cs.stanford.edu/people/brando9/2026/05/04/em-dash-not-an-ai-fingerprint.html (one author's opinion)
- S8 Google developer documentation style guide, highlights: https://developers.google.com/style/highlights
- S9 digital.gov, plain language guide landing page: https://digital.gov/guides/plain-language (only the index; the writing page /guides/plain-language/writing was not opened)

## 1. Word-level tells
Option 1a. Overused vocabulary list. S1 names: "delve", "tapestry", "underscore", "pivotal", "crucial", "showcase", "testament", "landscape". S1 says the list shifts by model era and one or two words mean little; many in one passage is the signal.
- Evidence: S3 puts "AI words and phrases" at 12 times the human rate (3 vs 30 per 10k words), but says the lists vary by model family.
- Evidence: S2 (abstract only) shows an abrupt rise in certain style words in 15 million PubMed abstracts, 2010 to 2024, and estimates at least 13.5 % of 2024 abstracts were LLM-processed. The abstract page names no words (word list: not found in what I opened).
- Cost to us: a banned-word pass is cheap (minutes). It does not fix the rhythm.

Option 1b. Plain "is/are" verbs instead of fancy ones. S1 lists "serves as", "features", "boasts" as ways of avoiding "is/are". Puffery phrases: "marking a pivotal moment", "underscores its importance".
- Cost: small edit per caption.

Option 1c. Cut vague links and attributions. S1: "associated with", "connected to", "experts argue", "observers have cited".
- Cost: needs a real fact to replace each one (the students have these).

## 2. Sentence-pattern tells
| Tell | What the sources say | Source |
|---|---|---|
| Negative parallelism ("not just X, but Y") | Listed as a sign. 3 times human rate, but small counts (1 vs 3 per 10k). | S1, S3 |
| Rule of three | 4 times human rate (5 vs 19 per 10k). Caveat: an old human habit. | S1, S3 |
| Participle tack-ons ("highlighting...", "reflecting...") | Listed as a sign. | S1 |
| Closing summary line ("In summary", "Overall") | Older models ended sections this way. Still seen after 2024, much less often. | S1 |
| Colon that sets up a neat list; one-line punch ending; "picture this" opener | Named as tells, and also called ordinary human devices. | S6 |
| Em dash overuse | 10 times human rate (2 vs 17 per 10k) in S3. S1 lists it as a historical sign (2022 to September 2026). Disputed, see section 5. | S1, S3 |
| Title-case headings | Listed as AI style; sentence case is the implied norm. Google's guide says sentence case for headings. | S1, S8 |
| Bold lead-in labels (inline-header lists), heavy bold | Listed. S3: bold alone reaches 43 times human rate; markdown overall 12 times. | S1, S3 |
| "X and Y" headers ("Awards and recognition") | Listed. | S1 |
| Rhetorical questions | Not mentioned in S1 or S3. Not found as a documented tell in what I opened. | not found |
| Curly quotes and odd Unicode | S1 lists curly quotes; S3 gives unusual Unicode 3 times (28 vs 71 per 10k). Not visible to viewers on screen, and probably not relevant to a web page. | S1, S3 |

Cost to us: rewriting patterns is the main work. Each caption needs a human read; no tool does this.

## 3. Structure and presentation tells
- Uniform shape. S4: flat hierarchy (similar sizes, weights, spacing); same visual treatment on every slide. S4 names visual tells: italic serif flourish on titles, coloured accent bars and eyebrow labels, dashboard-style stat tiles, cream background with default accents.
- Label titles. S5: titles like "Market Overview" hide the point. Fix: write titles as takeaways. Check by reading titles alone.
- Text overload and obvious bullets. S5: slides read like reports; bullets state what the audience could guess. Test: if you would read every bullet aloud, move it to notes.
- Bullets and markdown. S3: bullet lists at 9 times the human rate (3 vs 28 per 10k); a structural habit, often where prose reads better.
- Emoji. S1: emoji at the start of section titles or list entries. S3: emoji only 2 times human rate overall (0.1 vs 0.2 per 10k); UI-style glyphs far higher.
- Generic claims. S5: vague lines like "improves productivity and collaboration"; replace with a concrete benefit. S6: ask if the sentence could run in any publication under any byline.
- Unchecked numbers. S5: treat every AI-generated number as a placeholder and check it against a primary source.
- "Key takeaways" slides, headline-plus-tagline pairs, marketing voice: not named as such in what I opened (not found). The nearest items are the closing-summary tell (S1) and the generic-claim tell (S5, S6).
- Headline plus tagline is a design choice we could test; no source measures it.

Cost to us: changing slide shape means layout work in the web viewer (EST: hours, not minutes). Wording-only fixes are cheaper.

## 4. What sources say human technical writing does differently
- Specific detail only one real life could produce, and a position you could disagree with (S6).
- Compare against the author's own earlier writing; look for a committed claim, a real counterargument, or real stakes (S7).
- One idea per slide; detail moved to notes; titles that state the point; chart headlines that state the insight (S5).
- One type treatment and one or two accents instead of decoration (S4).
- Plain direct style: active voice, conversational but not frivolous tone, sentence-case headings, no announcing content ahead of time (S8). Note S8 recommends "you", not "we", which is for documentation; a student reel may use "we" (S8 is not about reels).
- Sources did not say, in what I opened: uneven sentence rhythm, first person, admitting limits. These are common advice but I have no opened source for them here (not found). S9's writing page might cover plain words; not opened.

## 5. Caveats and limits of detection
- No single tell proves AI use. S3 says so for all nine of its signs, and says its own detector does not rely on them.
- S1: detectors have real error rates and can be fooled by paraphrasing; humans do about as well as chance at spotting AI text; many signs also appear in human writing and LLMs are shaping human writing; signs are descriptive, not rules. Fix the underlying problem, not just the surface sign.
- Em dash: S1 files it as a historical sign. S3 says it is legitimate punctuation and that Gemini 3 Pro uses fewer than humans. S7: the mark is not the giveaway, the baseline is. S6: swapping dashes for parentheses or hyphens does not fix the problem; policing words makes writing more anxious.
- Rule of three: S3 notes it is an old human pattern.
- Vendor bias: S3, S4 and S5 come from companies selling detection or slide tools. S6 and S7 are opinion pieces. No controlled study on slide tells found. S2 is a real study but its abstract gives no word list.
- Lists age: wording tells move with each model release (S1, S3).

## Options for the reel (evidence only, not a pick)
| Option | Evidence | Cost (EST) |
|---|---|---|
| A. Word and phrase swap only | S1, S3 | 1 pass, minutes |
| B. A plus rewrite of patterns (parallelism, triads, closers, colons) | S1, S3, S6 | 1 read per slide, about an hour |
| C. B plus replace generic lines with project numbers and details from our own records | S5, S6, S7 | needs a fact check per claim; the most work |
| D. C plus change slide shape (vary layout, drop eyebrows and tiles) | S4, S5 | layout work in the viewer |

## One-page checklist
| Tell | How to spot it | What to write instead |
|---|---|---|
| Showy words (delve, pivotal, testament, showcase, landscape, underscore) | Search the text for the S1 list; several in one slide is the signal | Plain verbs and nouns: "is", "has", "uses" |
| "Serves as", "features", "boasts" | Find them in captions | "is" or "has" |
| "Not just X, but Y" | Look for "not just", "not only", "rather than" | State Y directly |
| Triads ("fast, light, and strong") | Three-item lists in every caption | Use the count the facts give (one, two, or four items) |
| "-ing" tack-on ("highlighting...", "reflecting...") | Sentence ends in a participle clause | Stop the sentence; or add a number |
| Closing line ("In summary", "Overall", a tidy punch line) | Last sentence restates the point | Cut it, or end on the last fact |
| Colon reveal | "The result: ..." patterns | A plain sentence with the result |
| Em dashes | Count them per slide (a weak tell, S3 vs S7) | Use a period or comma where it reads better; do not hunt for it |
| Title-case headings | Every Word Capitalised | Sentence case (S8) |
| Bold lead-in labels | Bold word then colon in each bullet | Plain sentence, or no bullet |
| Label titles ("Overview", "Key Features") | Title names a topic, not a point | Title that states the finding (S5) |
| Every slide same shape | Same heading, tagline, three bullets | Vary length; some slides one line, some a number and a photo |
| Uniform bullet length | All bullets about the same words | Let length follow the content |
| Emoji or icon glyphs in headings | Visible on the slide | Remove |
| Vague superlatives and marketing voice | "cutting-edge", "seamless", "robust" (not in sources; my examples) | A measured figure with unit, or cut |
| Generic claim, no specifics | Sentence could describe any aircraft (S6 test) | Use a real number, part, test result or date from our records |
| Unchecked numbers | Any figure not in a repo file | Check against the source; mark estimates as estimates (CLAUDE.md rule) |
| Vague attribution ("experts say") | No named source | Name the source or drop the claim |
| Over-claiming | Every line positive | State a limit or a known miss where one exists (advice common in editing; no opened source) |

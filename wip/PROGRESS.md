# brazil-para-law (gitlaw-scraper-dell, 2026-10-30)

Private. Source: Banco de Leis da Assembleia Legislativa do Estado do Pará (bancodeleis.alepa.pa.gov.br), PDFs of the
Assessoria Técnica (Word, text layer). Listing: index.php?tipo=4 (Leis Complementares, 21 pages, 208 acts); the site
also offers a JSON API (api/leis.php, "Dados Abertos"). Constituição: arquivos/especificas/c_estaduallei__84635.pdf.
Gate (re-checked 17:28 UTC): robots.txt 404 on www.alepa.pa.gov.br and bancodeleis.alepa.pa.gov.br (no rules, no
Crawl-delay); no challenge; Lei 9.610/1998 art. 8 IV.

- Colour rule (the publisher's mark): text in force black (one passage dark grey 0x333333); alteration notes blue
  (0xff, 0x70c0, 0x2f5496); earlier wordings red after "* A redação anterior continha o seguinte teor:"; "xxxx" runs
  separate successive earlier wordings. Lines starting "*" and the letterhead are left out too. Inline coloured
  fragments inside a black line ("(Redação dada pela LC 149, de 2022)") are left out span by span.
- 10-constituicao: 397 units (341 arts + 8 lettered, ADT 47), text in force dated 2025-09-10 (latest alteration cited,
  EC 98 DOE 10/09/2025), credited to the publisher.
- LCs (parse.py --list / --part n): as enacted (DOE date) when the PDF has no alteration notes, no later LC cites it
  next to alteration/repeal words, and it takes effect on publication; altered = text in force dated by the latest
  note date, only if every later citing LC is named in its notes. Out: revoked, touched-but-unnoted, other in-force
  day, DOE date inconsistent with title date (LC 120: DOE printed 2018 for a 2019 act).
- Checks: check_letters.py (pdftotext -raw, second reader): the PDF's letters and digits must be exactly the record
  interleaved with the set-aside lines; verify_parts_local.py clean before each PUBLISH.
- fetch.py: one process, >= 3 s apart (server answers in ~5 s, so ~7 s per PDF). PID in my-pids.txt.

State 2026-10-31: all fetched (Constituição + 208 LC PDFs; nothing missing). 142 LCs in, in 20-lc-01..15 (10 each, 15th
has 2); LC 90/2014 left out (table cells read in another order by pdftotext). Every part letters-checked (143
versions, 0 failing) and verify_parts_local clean. 10-constituicao + 20-lc-01..08 published (main a8836fa); all parts on main 3560a01;
20-lc-09..15 PUBLISHed 2026-10-31. Claim deleted. Next: Emendas Constitucionais (tipo=11), Leis Ordinárias (tipo=3).

## 2026-11-05 20:05 UTC: assembly-runner (gitlaw-scraper-hp-omen, lexifina-75 runner wave; Alan 11-05)
- Owned by scripts/world-law/assembly-runner (claim, REASSIGNED, gpt-workers/hold-repos). One unattended runner for MG/SP/GO/PA,
  one request in flight per host through gitlaw_common/fetch_scheduler; supervisor entry "brazil-assembly" (runners.json).
- Collector: parse.py --only <series> writes the completed parts (new series only; published parts never rewritten) and the
  runner marks each <part>.PUBLISH.pending; review.py (separate process) runs check_letters.py, a slug/law-key collision check,
  a shadow build of the new parts + check.py + audit_push, then writes the hash-bound .PUBLISH. autopush publishes.
- Series: MG lei/ldl/del/dec (30-lei, 32-ldl, 34-del, 40-dec; list = the 10-30 sitemap, kept fixed); SP dl/decreto (35-dl,
  40-decreto; records added to .cache/index-more.jsonl); GO lei/ld/dec (30-lei, 32-ld, 40-decreto; .cache/<series>-index.json);
  PA lei (30-lei; .cache/lei-index.json, a Lei is judged only once every later Lei is retrieved).
- Status: scripts/world-law/assembly-runner/status.json, log runner.log; stop: create assembly-runner/STOP.

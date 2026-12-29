# Broadcaster Transcript and Clip Rule — DRAFT FOR OWNER APPROVAL

**Status:** DRAFT FOR OWNER APPROVAL (docs only; no collector or scoring code implemented).
**Date:** 29 December 2026 (Africa/Johannesburg).
**Change:** CHG-MW-039 (project-manager recommendation, 29 Dec 2026). This draft takes effect only with the owner's explicit GO naming it.
**Scope:** Broadcasters' news sites and broadcast clips: **eNCA** (`enca`), **SABC News** (`sabc_news`), and **Newzroom Afrika** (`newzroom_afrika`).

---

## 1. Purpose

South African broadcast news outlets publish both written web articles and video/audio clips (news bulletins, interviews, studio panels, and official YouTube or site-hosted clips). Written articles follow the existing text coding rules in `docs/METHODOLOGY.md`. Broadcast clips and transcripts need an explicit rule before automated collection or scoring begins.

---

## 2. Draft rules for broadcast clips and transcripts (proposed)

1. **Primary source and URL:**
   - Every broadcast finding must link to an **official, publicly accessible** URL published by the broadcaster itself (the broadcaster's news site article/clip page, or the broadcaster's verified official YouTube channel clip URL).
   - Third-party re-uploads, screen recordings, and unverified social clips are not used as primary sources.
2. **Quote fidelity and timestamps:**
   - Every finding quotes the exact spoken line verbatim, with the clip's **timestamp range** (for example `01:42–02:05`) and speaker attribution (anchor, reporter, or named public-figure guest).
   - Where the broadcaster publishes an official transcript or closed captions, quote from that text and verify against the audio; where no official transcript exists, transcribe verbatim and mark the transcript as coder-transcribed in `evidence_notes`.
   - For non-English broadcasts (including Afrikaans, isiZulu, isiXhosa, Sesotho, and other official South African languages), quote the original spoken words verbatim alongside an English translation.
3. **Attribution (broadcaster vs guest):**
   - A guest's opinion or allegation is **not** automatically a bias finding against the broadcaster. A finding against the broadcaster requires a driver in the broadcaster's own framing: anchor/reporter loaded label, one-sided panel or sourcing without balance, missing right of reply on an adverse claim, misleading chyron/lower-third or headline vs clip gap, or an uncorrected factual error.
   - Lower-thirds, on-screen captions, and video titles are the broadcaster's own words (`quote_attribution: outlet`).
4. **Evidence gates and fact labels:**
   - All five evidence gates in `docs/METHODOLOGY.md` §5 apply (exact quote, canonical URL, UTC + SAST datetime, byline/anchor/channel, steelman for and against, and only the five closed fact labels: Proven, Established, Alleged, Disputed, Not established).
   - Same primary meter (FOR/AGAINST named actors only; never left/right) and same minimum sample sizes (*n* ≥ 10 full, 5–9 provisional, under 5 findings only).
5. **Hard access limits:**
   - Publicly accessible pages and feeds only. No login, no paywall bypass, no user-agent spoofing, and TLS verification must stay on.
   - POPIA rules apply identically: private citizens in vox pops or street interviews remain unnamed unless the shared watch-site privacy rules permit naming.

---

## 3. Known issue: SABC News TLS certificate verification failure

- **First observed:** 3 December 2026 (recorded in `data/source_register.json`, RFC-CHG-MW-019).
- **Re-checked:** 29 December 2026 with standard TLS verification ON and the project collector User-Agent (`MediaWatch-SA-collector/0.1`):
  - `https://www.sabcnews.com/` — **FAILED** (`URLError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate`).
  - `https://www.sabcnews.com/robots.txt` — **FAILED** (same `CERTIFICATE_VERIFY_FAILED`).
  - `https://www.sabcnews.com/sabcnews/feed/` — **FAILED** (same `CERTIFICATE_VERIFY_FAILED`).
  - `https://www.sabcnews.com/sitemap.xml` — **FAILED** (same `CERTIFICATE_VERIFY_FAILED`).
- **Policy:** TLS verification is **never** disabled or weakened. `sabc_news` remains uncollected (`status: blocked` in `data/source_register.json` and logged in `data/collectors.json` `tls_watch`) until its server certificate chain verifies under standard system roots. Re-check at each periodic review.

---

## 4. Open questions for owner approval

1. Confirm whether official broadcaster YouTube channels are accepted as primary clip URLs alongside broadcaster websites.
2. Confirm whether studio panel/interview shows are sampled separately from straight news bulletins (separate `sample_frame`).
3. Confirm priority order for onboarding once approved (eNCA and Newzroom Afrika first; SABC News only after TLS verifies).

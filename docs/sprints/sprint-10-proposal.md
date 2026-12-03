# Sprint 9 review and proposed Sprint 10

December 3, 2026 · Reviewed published main `f54158d` · Approved for Sprint 10

The review covered the November issue, both archive listings, the four-page PDF and the four sharing cards. The three proposed commitments address the next publication, readers arriving from a shared story, and readers scrolling past the research video. The stakeholder approved all five proposed items. Delivery is recorded in [Sprint 10](sprint-10.md).

## Recommended commitment

| Proposed item | Observation and reader or publisher impact | Acceptance check | Estimated effort |
| --- | --- | --- | --- |
| **NQ23 · Publish a fourth issue through the normal archive workflow** | The archive test requires three named months, exactly one download and no link to December. A legitimate December release would fail those checks. Both archive indexes are maintained separately, and the quality workflow names November's export and manifest. | Rehearse with a disposable fourth issue using the existing builder. While it is a draft, both public indexes exclude it. Once marked published, both list it first, link its own topics and PDF, and retain November's working PDF. The quality workflow verifies the selected issue. Keep November's editorial and research regression checks. | 3–6 hours |
| **NQ24 · Help readers continue from a shared model digest** | The promoted destination has no visible issue year or route back to contents. At 375 px the archive action was about 6,200 CSS pixels above the landing. Its five source links expose two names to assistive technology, with three labeled “OpenAI announcement” and two “Anthropic announcement.” Each target measured about 21 px high. | Open the shared link directly. Show the issue month and year and an “In this issue” link that places keyboard focus on contents. Give each source a model-specific accessible name and a 44 px target. Verify the route at 320 px, wide desktop and 200% zoom. Preserve the five complete records and their source destinations. | 1–2 hours |
| **NQ25 · Load the research video when a reader presses Play** | Fresh published-page Chrome sessions at 375×812 and 1920×1080 went from zero player-related requests at the cover to 17 each across eight hosts within 4.5 seconds of scrolling to the video. Neither session activated playback. Sprint 9's first-party performance sample excluded embedded media. | Scroll the issue through the video on phone and wide desktop. Verify zero player-related requests until activation, keyboard and pointer playback, and stable dimensions on activation. Keep a working direct watch link with scripting disabled and in the PDF. | 2–4 hours |

Evidence for the commitments appears in the [archive assertions](../../scripts/reader_tasks.py#L53-L73), [release workflow](../../.github/workflows/newsletter-quality.yml#L49-L66), [publishing instructions](../publishing.md#L146-L154), [published digest](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#model-releases) and [published research feature](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/#terminal-bench-science).

## If capacity remains

| Proposed item | Observation | Acceptance check | Estimated effort |
| --- | --- | --- | --- |
| **NQ26 · Enlarge the model names on the sharing card** | The 1200 px design reduces to 6 px model names and 4.25 px provider/date text in the distributed 300 px thumbnail. The panel has room for larger type. | Proof the native 300 px PNG before accepting the 1200 px original. Fit all five names, providers and dates without truncation. | ½–1 hour |
| **NQ27 · Enlarge the PDF digest text** | Page four uses 9 pt for practical changes and access details, and 8.5 pt for sources and providers. The page has room below the digest. | Try 10–10.5 pt core text and about 9.5 pt supporting text. Inspect the actual PDF at print size and verify all five records, source links, artwork and the four-page composition. | ½–1 hour |

Proofs for these findings are the [distributed 300 px card](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/assets/november-share-models-thumbnail.png), [sharing template](../../templates/share.html#L25-L28), [current PDF, page four](https://www.aaronschneider.org/common-devops-reports/reports/2026-11/common-devops-november-2026-current.pdf#page=4) and [print type rules](../../assets/newsletter-print.css#L86-L90).

## Wide desktop and zoom

Fresh checks on the published issue measured a centered 1,216 CSS pixel content column at 1440, 1920 and 2560 px. The left and right margins matched at 112, 352 and 672 px respectively. At Chrome's native 200% zoom, a 1920 px window had a 960 CSS pixel viewport and a 928 px content column. The page had no horizontal overflow in any of these four checks. The opening and artwork retained their proportions in the reviewed wide views.

## Review perspectives and limits

| Simulated perspectives | Review focus |
| --- | --- |
| Interaction Designer, UX Researcher, Landing Page Designer, Funnel Designer, Growth Designer, Digital Merchandiser, E-commerce Designer, Exhibition Designer, Environmental Graphic Designer | Enter through a topic link, locate a source, understand issue context and continue reading. |
| Presentation Designer, Brand Identity Designer, Packaging Designer, Visual Designer, Paid Media Designer, Ad Creative Designer | Review the actual PDF pages, thumbnail legibility, artwork and publication identity. |
| Design Systems Designer, Frontend Developer, UI Engineer, Design Engineer | Check shared patterns, release behavior, keyboard access, reflow and live third-party requests. |

The core commitment is estimated at 6–12 person-hours. Reader impact is a priority judgment. The viewport measurements and request counts are browser observations. The December finding follows from the current assertions. Actual-device usability, reader comprehension, engagement and time savings remain unmeasured.

For a formative check, ask three readers to find the Microsoft outage from the archive, distinguish two models' access conditions, and return to another feature from a shared digest link. Record unaided completion, wrong turns and time to find each answer. Allow an estimated 1–2 hours for preparation, observation and synthesis, plus recruitment.
